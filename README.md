## Terraform AI Infrastructure Analyzer

Terraform AI Infrastructure Analyzer is a research-grade web application that performs deep analysis of Terraform infrastructure using a hybrid pipeline:

- **Static infrastructure validation** (terraform validate, tflint, tfsec, checkov)
- **Policy enforcement** with Open Policy Agent (OPA)
- **Dependency graph analysis** with NetworkX
- **AI reasoning** using the Groq API
- **Cost optimization analysis** powered by AI

### Project Structure

- **backend**: FastAPI service implementing the analysis pipeline
  - `api`: upload/scan/results endpoints and in-memory result store
  - `parser`: Terraform HCL parsing with `python-hcl2`
  - `scanners`: integrations with terraform validate, tflint, tfsec, and checkov
  - `graph_engine`: infrastructure dependency graph via NetworkX
  - `policy_engine`: OPA-based policy evaluation
  - `ai_engine`: Groq-powered architecture and cost reasoning
  - `utils`: file system helpers and sandboxed upload directories
- **frontend**: Next.js (TypeScript) + Tailwind + shadcn-style components
  - Terraform upload and code paste panels
  - Scan trigger and results view with severity badges
- **policies**: Rego policies (e.g., S3 public access, encryption, tagging)
- **uploads**: Per-scan isolated working directories (created at runtime)

### Running Locally (without Docker)

1. **Backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export GROQ_API_KEY=your_key_here  # Windows: set GROQ_API_KEY=...
uvicorn main:app --reload --port 8000
```

You will also need the CLI tools (`terraform`, `tflint`, `tfsec`, `checkov`, `opa`) on your PATH for full functionality, otherwise their results will simply be omitted.

2. **Frontend**

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:3000` and configure `NEXT_PUBLIC_API_BASE` if the backend URL differs.

### Running with Docker Compose

```bash
cd terraform-ai-analyzer
export GROQ_API_KEY=your_key_here  # Windows PowerShell: $env:GROQ_API_KEY="..."
docker compose up --build
```

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`

### API Overview

- `POST /api/upload` — upload one or more `.tf` files, returns `scan_id`
- `POST /api/scan` — run full pipeline from inline Terraform code and/or an existing `scan_id`
- `GET /api/results/{scan_id}` — retrieve normalized results including:
  - `static_issues`
  - `policy_issues`
  - `ai_architecture_issues.issues`
  - `ai_cost_issues.issues`

### Security Notes

- Uploaded Terraform is written into per-scan directories under `uploads/`.
- CLI scanners are executed with those directories as the working directory to reduce blast radius.
- File uploads are size-limited and filenames are sanitized to avoid path traversal.

This MVP is structured for research and extension (GitHub PR scanning, automated fixes, architecture visualization, CI/CD integration). Extend modules in `backend` and UI components in `frontend` to evolve the analyzer.+

