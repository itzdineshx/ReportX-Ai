"""Comprehensive tests for ReportX backend pipeline and FastAPI endpoints."""

from __future__ import annotations

import io
import json
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from fastapi.testclient import TestClient

from backend.analysis.normalizer import normalize_and_filter
from backend.main import app
from backend.whitening.sanitizer import whiten_data, whiten_text

client = TestClient(app)


def _make_scan_zip() -> bytes:
    """Create an in-memory ZIP containing JSON and CSV scan findings."""
    json_payload = json.dumps(
        [
            {
                "id": "V-001",
                "title": "SQL Injection on Login",
                "severity": "critical",
                "cve": "CVE-2024-1234",
                "cvss_score": 9.8,
                "host": "10.10.10.5",
                "description": "Unsanitized query on https://internal.corp.local/login",
                "evidence": "POST payload triggered SQL error for admin@corp.local",
                "remediation": "Use parameterized queries.",
            },
            {
                "id": "V-001",
                "title": "SQL Injection on Login",
                "severity": "critical",
                "host": "10.10.10.5",
                "description": "Duplicate finding should be collapsed.",
            },
            {
                "id": "V-002",
                "title": "Informational Banner",
                "severity": "low",
                "host": "10.10.10.5",
            },
        ]
    )
    csv_payload = (
        "plugin_id,plugin_name,severity,ip,cvss,solution\n"
        "V-003,Anonymous FTP Enabled,high,192.168.1.20,7.5,Disable anonymous FTP\n"
    )
    buf = io.BytesIO()
    with ZipFile(buf, "w") as zf:
        zf.writestr("scan.json", json_payload)
        zf.writestr("scan.csv", csv_payload)
    return buf.getvalue()


def test_whitening_masks_sensitive_values() -> None:
    raw = (
        "Host 10.20.30.40 (app.internal.local) contacted "
        "https://secret.corp.local/api with admin@corp.local "
        "MAC aa:bb:cc:dd:ee:ff client_id=ACME1234"
    )
    cleaned = whiten_text(raw)
    assert "10.20.30.40" not in cleaned
    assert "app.internal.local" not in cleaned
    assert "https://secret.corp.local/api" not in cleaned
    assert "admin@corp.local" not in cleaned
    assert "aa:bb:cc:dd:ee:ff" not in cleaned
    assert "ACME1234" not in cleaned

    nested = whiten_data({"ip": "10.0.0.1", "note": "See 10.0.0.1"})
    assert nested == {"ip": "[REDACTED]", "note": "See [REDACTED_IP]"}


def test_normalize_and_filter_dedups_and_sorts() -> None:
    findings = [
        {"vulnerability_id": "1", "affected_asset": "A", "severity": "4", "title": "High B"},
        {"vulnerability_id": "2", "affected_asset": "A", "severity": "severe", "title": "Crit A"},
        {"vulnerability_id": "2", "affected_asset": "A", "severity": "critical", "title": "Crit A"},
        {"vulnerability_id": "3", "affected_asset": "A", "severity": "medium", "title": "Med"},
    ]
    result = normalize_and_filter(findings)
    assert len(result) == 2
    assert result[0]["severity"] == "critical"
    assert result[1]["severity"] == "high"


def test_health_and_api_prefix_routes() -> None:
    with patch("backend.main.ping_ollama", return_value=False):
        r1 = client.get("/health")
        r2 = client.get("/api/health")
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json() == {"status": "ok", "offline": True, "ollama_reachable": False}
    assert r2.json() == r1.json()

    assert client.get("/models").status_code == 200
    assert client.get("/pipeline/status").status_code == 200
    assert client.get("/pipeline/ingestion").status_code == 200
    assert client.get("/pipeline/whitening").status_code == 200
    assert client.get("/pipeline/analysis").status_code == 200
    assert client.get("/pipeline/validation").status_code == 200
    assert client.get("/reports").status_code == 200


def test_generate_report_rejects_invalid_uploads() -> None:
    res = client.post(
        "/reports/generate",
        files={"scan_zip": ("notes.txt", b"hello", "text/plain")},
        data={"organization_context": "banking"},
    )
    assert res.status_code == 400

    res_bad_zip = client.post(
        "/reports/generate",
        files={"scan_zip": ("bad.zip", b"not-a-zip", "application/zip")},
        data={"organization_context": "banking"},
    )
    assert res_bad_zip.status_code == 400


def test_generate_report_end_to_end_offline(tmp_path: Path) -> None:
    zip_bytes = _make_scan_zip()
    with (
        patch("backend.service.report_service.OUTPUT_DIR", tmp_path),
        patch("backend.config.OUTPUT_DIR", tmp_path),
        patch("backend.service.report_service.call_ollama", return_value="Mocked AI analysis."),
    ):
        res = client.post(
            "/api/reports/generate",
            files={"scan_zip": ("scan.zip", zip_bytes, "application/zip")},
            data={"organization_context": "banking"},
        )

    assert res.status_code == 200
    body = res.json()
    assert body["vulnerability_count"] == 2
    assert "ReportX – AI Audit Report" in body["markdown"]
    assert "10.10.10.5" not in body["markdown"]
    assert "192.168.1.20" not in body["markdown"]
    assert Path(body["output_markdown_path"]).is_file()

    status = client.get("/pipeline/status").json()
    assert status["overall_progress"] == 100
    assert status["finding_count"] == 2

    validation = client.get("/pipeline/validation").json()
    assert len(validation["checklist"]) == 8

    saved_name = Path(body["output_markdown_path"]).name
    with patch("backend.main.OUTPUT_DIR", tmp_path):
        content_res = client.get("/reports/content", params={"filename": saved_name})
        assert content_res.status_code == 200
        assert content_res.json()["filename"] == saved_name
        assert "ReportX – AI Audit Report" in content_res.json()["markdown"]
        assert client.get("/reports/content", params={"filename": "../secret.md"}).status_code == 400
        assert client.get("/reports/content", params={"filename": "missing.md"}).status_code == 404
