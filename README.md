<p align="center">
  <img src="docs/banner.jpg" alt="ReportX-Ai Banner" width="100%" />
</p>

<h1 align="center">ReportX-Ai (Insight Guardian)</h1>

<p align="center">
  <strong>Fully Offline AI-Powered Security Audit Report Generator</strong><br/>
  Ingests scan ZIP archives, filters High &amp; Critical vulnerabilities, whitens sensitive infrastructure/PII data, runs local LLM analysis via Ollama, and exports structured Markdown audit reports.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Mode-100%25%20Offline%20%2F%20Air--Gapped-10b981?style=for-the-badge&logo=shield&logoColor=white" alt="Offline Mode" />
  <img src="https://img.shields.io/badge/License-MIT-eab308?style=for-the-badge" alt="MIT License" />
  <img src="https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/TypeScript-5.8-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Vite-5.4-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-3.4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-000000?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama" />
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white" alt="Pydantic v2" />
</p>

---

## ✨ Key Features

- **🔒 Air-Gapped & Offline-First:** Zero cloud API calls; all parsing, sanitization, and LLM inference run locally.
- **📦 Multi-Format Scan Ingestion:** Extracts and normalizes findings from `.json`, `.xml`, and `.csv` scan outputs inside uploaded `.zip` archives.
- **🛡️ Automated Data Whitening:** Redacts IPv4/IPv6 addresses, hostnames/FQDNs, URLs, emails, MAC addresses, UUIDs, and client/tenant identifiers before any LLM prompt is constructed.
- **🎯 High & Critical Filtering & Deduplication:** Normalizes scanner severity aliases (e.g., `4` → `high`, `5`/`severe` → `critical`), deduplicates by `(vulnerability_id, affected_asset)`, and sorts by severity.
- **🤖 Dual-Model Local LLM Routing (Ollama):**
  - `gemma2:2b` — Executive Summary (business-friendly risk overview)
  - `llama3:8b` — Technical Risk Analysis & Detailed Per-Finding Remediation
- **📊 Interactive Security Dashboard:** 8-page React + Shadcn/ui + Recharts interface covering Dashboard, Data Ingestion, Parsing & ETL, Data Whitening, AI Analysis, Validation, Reports, and Alerts.
- **📄 Deterministic Markdown & JSON Exports:** Saves timestamped `.md` audit reports and `_normalized.json` payloads to `output/`.

---

## 📸 Application Screenshots

| Security Audit Dashboard | Data Ingestion |
| :---: | :---: |
| <img src="ReportX_images/image_06.png" alt="Security Audit Dashboard" width="100%" /> | <img src="ReportX_images/image_07.png" alt="Data Ingestion" width="100%" /> |

| Parsing &amp; ETL Pipeline | Data Whitening &amp; Sanitization |
| :---: | :---: |
| <img src="ReportX_images/image_04.png" alt="Parsing and ETL Pipeline" width="100%" /> | <img src="ReportX_images/image_01.png" alt="Data Whitening and Sanitization" width="100%" /> |

| AI Analysis Engine (LLaMA 3 &amp; Gemma 2) | Validation &amp; Accuracy |
| :---: | :---: |
| <img src="ReportX_images/image_05.png" alt="AI Analysis Engine" width="100%" /> | <img src="ReportX_images/image_09.png" alt="Validation and Accuracy" width="100%" /> |

| Reports &amp; Findings | Alerts &amp; Recommendations |
| :---: | :---: |
| <img src="ReportX_images/image_12.png" alt="Reports and Findings" width="100%" /> | <img src="ReportX_images/image_11.png" alt="Alerts and Recommendations" width="100%" /> |

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    subgraph Client["React Frontend (Vite + TypeScript)"]
        UI["8 Interactive Pages\n(Dashboard, Ingestion, ETL,\nWhitening, AI, Validation,\nReports, Alerts)"]
        CTX["BackendContext\n(/api/* Client & Polling)"]
        UI <--> CTX
    end

    subgraph Server["FastAPI Backend (Python)"]
        API["REST API + Static SPA\n(/health, /reports, /pipeline/*, /models)"]
        SVC["ReportService\n(6-Stage Pipeline Orchestrator)"]
        STATE["In-Memory State +\nDisk Persistence (output/)"]
        API <--> SVC
        SVC <--> STATE
    end

    subgraph LocalAI["Local Inference (Ollama)"]
        GEMMA["gemma2:2b\n(Executive Summary)"]
        LLAMA["llama3:8b\n(Technical & Detailed Findings)"]
    end

    CTX <-->|"Dev: Vite Proxy :5173 -> :8000\nProd: Same-Origin :8000"| API
    SVC <-->|"HTTP POST /api/generate\n(localhost:11434)"| LocalAI
```

---

## 🔄 6-Stage Processing Workflow

```mermaid
flowchart TD
    A["1. Data Ingestion\nUpload scan .zip (JSON / XML / CSV)"] --> B["2. Parsing & ETL\nExtract raw findings & source metadata"]
    B --> C["3. Data Whitening\nRedact IPs, hosts, URLs, emails, MACs, UUIDs, IDs"]
    C --> D["3b. Normalize & Filter\nKeep High + Critical only, deduplicate & sort"]
    D --> E["4. AI Analysis (Ollama)\nGemma 2 (Exec Summary) + LLaMA 3 (Tech & Details)"]
    E --> F["5. Cross-Validation\n8 automated evidence, severity & anti-hallucination checks"]
    F --> G["6. Report Generation\nSave reportx_TIMESTAMP.md & _normalized.json"]
```

| Stage | Module | Responsibility |
|---|---|---|
| **1. Ingestion** | [`backend/ingestion/zip_handler.py`](backend/ingestion/zip_handler.py) | Validates `.zip` (max 100 MB) and dispatches `.json`, `.xml`, `.csv` files |
| **2. Parsing & ETL** | [`backend/ingestion/parsers.py`](backend/ingestion/parsers.py) | Normalizes heterogeneous scanner schemas into unified finding dicts |
| **3. Data Whitening** | [`backend/whitening/sanitizer.py`](backend/whitening/sanitizer.py) | Applies regex redaction and sensitive-key masking |
| **3b. Normalization** | [`backend/analysis/normalizer.py`](backend/analysis/normalizer.py) | Filters High/Critical findings, deduplicates, and sorts |
| **4. AI Analysis** | [`backend/llm/router.py`](backend/llm/router.py), [`ollama_client.py`](backend/llm/ollama_client.py) | Routes tasks to `gemma2:2b` / `llama3:8b` with deterministic options (`temperature=0`, `seed=42`) |
| **5. Validation** | [`backend/pipeline/state.py`](backend/pipeline/state.py) | Runs 8 automated checks (evidence, CVEs, severity, PII/external-ref guards) |
| **6. Report** | [`backend/report/markdown_builder.py`](backend/report/markdown_builder.py) | Renders final Markdown report with summary stats and risk table |

---

## 📁 Project Structure

```text
ReportX-Ai/
├── backend/                     # FastAPI Backend & Processing Pipeline
│   ├── analysis/                # Severity filtering, normalization & deduplication
│   ├── ingestion/               # ZIP handler & JSON/XML/CSV parsers
│   ├── llm/                     # Ollama HTTP client & task-based model router
│   ├── models/                  # Pydantic v2 schemas
│   ├── pipeline/                # Pipeline step tracking, stats & validation state
│   ├── prompts/                 # Anti-hallucination prompt templates
│   ├── report/                  # Markdown report builder
│   ├── service/                 # 6-stage pipeline orchestrator
│   ├── tests/                   # Pytest API & pipeline test suite
│   ├── whitening/               # PII & infrastructure data sanitizer
│   ├── config.py                # Central configuration & env var overrides
│   ├── main.py                  # FastAPI app, /api middleware & SPA serving
│   └── requirements.txt         # Python dependencies
├── src/                         # React + TypeScript Frontend
│   ├── components/              # AppLayout, AppSidebar & Shadcn/ui primitives
│   ├── data/                    # Build-time CSV & evidence parsers + sample dataset
│   ├── hooks/                   # Custom React hooks
│   ├── pages/                   # 8 application views (Dashboard → Alerts)
│   ├── services/                # Typed API client & BackendContext provider
│   └── test/                    # Vitest unit tests
├── data/                        # Sample Metasploit CSVs & Nmap/Nikto evidence
├── docs/                        # Documentation assets (banner.jpg)
├── output/                      # Generated Markdown reports & normalized JSON (gitignored)
├── vite.config.ts               # Vite config with /api -> :8000 dev proxy
└── package.json                 # Frontend dependencies & scripts
```

---

## 🚀 Quick Start

### Prerequisites

- **Node.js** `v18+`
- **Python** `3.10+`
- **Ollama** running locally (`http://localhost:11434`)

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/itzdineshx/ReportX-Ai.git
cd ReportX-Ai

# Install frontend dependencies
npm install

# Install backend dependencies
pip install -r backend/requirements.txt
```

### 2. Start Ollama & Pull Models

```bash
ollama serve
ollama pull gemma2:2b
ollama pull llama3:8b
```

### 3. Run the Application

**Development Mode (Hot Reload):**
```bash
# Terminal 1 — Start FastAPI backend on :8000
python backend/main.py

# Terminal 2 — Start Vite dev server on :5173 (proxies /api/* -> :8000)
npm run dev
```
Open `http://localhost:5173` in your browser.

**Production Mode (Single Server):**
```bash
# Build frontend into dist/
npm run build

# Serve both API and built SPA from FastAPI on :8000
python backend/main.py
```
Open `http://localhost:8000` in your browser.

---

## ⚙️ Configuration

Settings in [`backend/config.py`](backend/config.py) can be overridden via environment variables:

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local Ollama server URL |
| `OLLAMA_TIMEOUT_SECONDS` | `300` | Request timeout per LLM call |
| `OLLAMA_MAX_RETRIES` | `2` | Retry count with exponential backoff |
| `MODEL_GEMMA_EXEC` | `gemma2:2b` | Model used for Executive Summary |
| `MODEL_LLAMA_TECH` | `llama3:8b` | Model used for Technical Analysis & Detailed Findings |

---

## 📡 API Endpoints

Interactive API documentation is available when the backend is running:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **OpenAPI JSON:** `http://localhost:8000/openapi.json`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health, offline flag, and Ollama reachability |
| `POST` | `/reports/generate` | Upload `scan_zip` (`.zip`) + `organization_context` to run the full pipeline |
| `GET` | `/reports` | List generated reports (in-memory + persisted in `output/`) |
| `GET` | `/models` | Configured Ollama models and live availability |
| `GET` | `/pipeline/status` | Step-by-step progress, timings, and counts |
| `GET` | `/pipeline/ingestion` | Extracted and filtered vulnerability findings |
| `GET` | `/pipeline/whitening` | Redaction rules, match counts, and before/after examples |
| `GET` | `/pipeline/analysis` | Generated LLM sections, timeline, and token usage |
| `GET` | `/pipeline/validation` | 8-point automated validation checklist |

*(All endpoints are also reachable under `/api/*` when served directly by FastAPI in production.)*

---

## 🧪 Testing & Verification

```bash
# Backend unit & API integration tests (pytest)
python -m pytest -v backend/tests/test_api_and_pipeline.py

# Frontend unit tests (Vitest)
npm run test

# Linter (ESLint)
npm run lint

# Production build
npm run build
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m "feat: add your feature"`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

## 📝 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/itzdineshx/ReportX-Ai/issues)
- **Repository:** [https://github.com/itzdineshx/ReportX-Ai](https://github.com/itzdineshx/ReportX-Ai)
