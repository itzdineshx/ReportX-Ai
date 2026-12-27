import { describe, it, expect } from "vitest";
import { parseCsv } from "@/data/parseCsv";
import { parseNmapVulnScan } from "@/data/parseEvidence";

describe("CSV & Evidence Parsers", () => {
  it("parses quoted CSV rows correctly", () => {
    const raw = '"address","os_name"\n"10.0.0.1","Linux"\n"10.0.0.2","Windows"';
    const rows = parseCsv<{ address: string; os_name: string }>(raw);
    expect(rows).toHaveLength(2);
    expect(rows[0]).toEqual({ address: "10.0.0.1", os_name: "Linux" });
  });

  it("returns empty array for empty or header-only CSV", () => {
    expect(parseCsv("")).toEqual([]);
    expect(parseCsv('"address","os_name"')).toEqual([]);
  });

  it("detects SQL injection from Nmap vuln output", () => {
    const raw = "[*] Nmap: | http-sql-injection:\n[*] Nmap: |   Possible sqli for queries:\n[*] Nmap: |     http://10.0.0.5/login.aspx?id=1";
    const vulns = parseNmapVulnScan(raw, "10.0.0.5", 80, "evidence/scan.txt");
    expect(vulns.length).toBeGreaterThanOrEqual(1);
    expect(vulns[0].severity).toBe("Critical");
    expect(vulns[0].name).toContain("SQL Injection");
  });
});
