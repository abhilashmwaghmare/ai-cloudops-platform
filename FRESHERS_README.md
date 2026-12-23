# CloudBlitz AI CloudOps – Complete Beginner (Fresher) Step-by-Step Guide

> **Never used DevOps, Docker, FastAPI, React, or AWS before?** No problem!  
> This guide explains **every concept in plain English** and gives you **copy-paste commands** to run the entire project on your laptop from scratch — for **FREE** (zero AWS bill).

**Organization:** CloudBlitz | Powered By Greamio Technologies Pvt. Ltd.

---

## 1. What Is This Project? (In Simple Words)

Imagine a company rents 10 virtual computers (servers) on AWS cloud.
- Some servers are **almost idle** (using only 5% CPU) — the company is **wasting money**.
- Some servers are **overloaded** (using 88% CPU) — the website might **crash or slow down**.

**AI CloudOps** is a web dashboard that:
1. **Watches** all servers (CPU, RAM, Disk usage).
2. **Estimates** how much money they cost every month.
3. **Warns** you with Alerts when a server is overloaded.
4. **Suggests** how to save money using AI (or smart rules if you don't have an AI model installed).
5. **Exports** reports as CSV files for managers.

---

## 2. Basic Terms You Should Know (2-Minute Glossary)

| Word | Simple Meaning |
|---|---|
| **Frontend** | What you see in the browser (buttons, charts, tables). Built with **React**. |
| **Backend** | The brain behind the scenes that handles data and logic. Built with **Python FastAPI**. |
| **Microservices** | Instead of one giant backend file, we split it into **6 small independent apps** (Auth, Resources, Costs, AI, Monitoring, Reports). |
| **API Gateway** | A single front door (`port 8000`) that forwards browser requests to the right microservice. |
| **Database** | Where all users, servers, metrics, alerts, and reports are saved permanently (**PostgreSQL** in Docker, or **SQLite** without Docker). |
| **Docker / Docker Compose** | A tool that packs every app + database into "containers" so you can start **everything with one single command**. |
| **Prometheus & Grafana** | Tools that track how fast/healthy your apps are (**Prometheus**) and draw live graphs (**Grafana**). |
| **CI/CD (GitHub Actions)** | Automatic robot that tests your code every time you push it to GitHub. |
| **Terraform** | Writing code instead of clicking buttons to create servers on AWS. |

---

## 2A. Visual Architecture Diagram (How Everything Connects)

```mermaid
flowchart TB
    Browser["Your Web Browser (http://localhost:5173 or :3000)"]
    Browser -->|"Click button / view chart"| FE["React Frontend (UI)"]
    FE -->|"REST API + JWT Token"| GW["API Gateway (Port 8000)\nSingle Front Door"]

    GW --> S1["1. Auth Service (8001)\nLogin, Register, Roles"]
    GW --> S2["2. Resource Collector (8002)\nServers, CPU/RAM/Disk"]
    GW --> S3["3. Cost Analysis (8003)\nMonthly Spend & Savings"]
    GW --> S4["4. AI Intelligence (8004)\nOllama LLM + Rules Fallback"]
    GW --> S5["5. Monitoring & Alerts (8005)\nThresholds & Incidents"]
    GW --> S6["6. Reporting Service (8006)\nReports & CSV Export"]

    S1 & S2 & S3 & S4 & S5 & S6 --> DB[("Database\nPostgreSQL (Docker) or SQLite (No Docker)")]

    S4 -.->|"Optional Local AI"| Ollama["Ollama (llama3.2:3b)"]
    S2 -.->|"Optional Read-Only"| AWS["AWS EC2 (Mode B Only)"]

    Prom["Prometheus (9090)\nCollects /metrics"] --> GW & S1 & S2 & S3 & S4 & S5 & S6
    Graf["Grafana (3001)\nLive Graphs"] --> Prom
```

### What Happens When You Click "Run AI Analysis"? (Step-by-Step)
1. **You** click the orange **Run AI Analysis** button in the browser.
2. **React** sends `POST /api/v1/ai/analyze` with your login token (`JWT`).
3. **API Gateway (`:8000`)** sees `/ai/...` and forwards it to **AI Intelligence Service (`:8004`)**.
4. **AI Service (`:8004`)** reads servers, CPU/RAM metrics, and costs from the **Database**.
5. It checks if **Ollama** is running. If yes → uses Ollama. If no → uses its built-in **rule-based engine**.
6. It saves the new recommendations into the **Database** and returns them to your screen.

---

## 2B. Project Folder Structure (What Each Folder Does)

```text
ai-cloudops-platform/
├── frontend/               # React + Vite + Tailwind CSS website (11 pages)
│   └── src/
│       ├── components/     # Shared sidebar, header, theme toggle (Layout.jsx)
│       ├── hooks/          # Login state & token handling (useAuth.jsx)
│       ├── pages/          # All 11 screens (Dashboard, Costs, AI, Alerts...)
│       └── services/       # Axios API connection to API Gateway (api.js)
├── backend/
│   ├── api-gateway/        # Port 8000: Front door routing requests to services
│   ├── auth-service/       # Port 8001: Users, login, JWT, RBAC, audit logs
│   ├── resource-collector/ # Port 8002: Servers, CPU/RAM/disk metrics
│   ├── cost-analysis/      # Port 8003: Cost math, idle servers, savings
│   ├── ai-intelligence/    # Port 8004: Ollama + rule-based AI assistant
│   ├── monitoring-alerts/  # Port 8005: Threshold alerts & incidents
│   ├── reporting-service/  # Port 8006: Reports & CSV download
│   └── common/             # Shared DB models, security, pricing, metrics
├── database/
│   ├── schema.sql          # Full PostgreSQL table definitions (10 tables)
│   ├── migrations/         # Alembic migration scripts
│   └── seed/seed_data.py   # Creates demo users, 10 servers, alerts & costs
├── monitoring/             # Prometheus config + Grafana dashboard JSON
├── terraform/              # AWS Infrastructure as Code (optional Mode B)
├── scripts/                # Helper scripts (no-Docker runner, Trivy scan)
├── tests/                  # Automated pytest suite
├── docs/                   # Syllabus, API reference, AWS & Interview Q&A
├── .github/workflows/      # GitHub Actions CI/CD pipeline
├── docker-compose.yml      # Starts ALL services together with 1 command
├── .env.example            # Template for configuration values
└── FRESHERS_README.md      # You are reading this!
```

---

## 2C. WHEN Should You Use What?

| Situation | What To Use | Why |
|---|---|---|
| First time running / Docker not installed | **Option A (No Docker)** | Fast, uses SQLite (`local_dev.db`), zero setup headaches |
| Practicing real DevOps / Demoing to trainer | **Option B (Docker Compose)** | Runs real PostgreSQL + Prometheus + Grafana + Nginx |
| Testing changes after editing code | **`pytest tests/ -v`** | Checks all core flows automatically in seconds |
| Building frontend for production | **`npm run build`** | Compiles React into optimized static files (`dist/`) |
| Want real AI answers instead of fallback | **Ollama (`llama3.2:3b`)** | Free local LLM — no paid OpenAI API key needed |
| Ready for AWS cloud deployment | **Terraform (Mode B)** | Creates VPC, SG, IAM, EC2 safely (remember `terraform destroy`!) |
| Checking code for security issues | **Trivy (`scripts/trivy_scan.sh`)** | Scans code and Docker images for CVEs |

---

## 3. What Software You Need to Install First

Choose **Option A** (easiest — NO Docker needed) or **Option B** (recommended for learning DevOps — uses Docker).

### Required for Option A (Without Docker)
1. **Python 3.11+**: Download from https://www.python.org/downloads/  
   ⚠️ *Important on Windows:* Check the box **"Add python.exe to PATH"** during installation!
2. **Node.js (LTS)**: Download from https://nodejs.org/
3. **VS Code** (optional, for reading code): https://code.visualstudio.com/

### Required for Option B (With Docker)
1. **Docker Desktop**: Download from https://www.docker.com/products/docker-desktop/  
   Open Docker Desktop and wait until the bottom-left says **"Engine running"**.

### Verify Installations (Open Windows CMD or PowerShell)
Run these commands one by one:
```cmd
python --version
node --version
git --version
docker --version
```
If each prints a version number (like `Python 3.12.x`), you are ready!

---

## 4. Option A: Run the Project Locally WITHOUT Docker (Fastest for Beginners)

This uses a lightweight built-in database file (`local_dev.db`) — **no PostgreSQL or Docker needed**.

### Step 1: Go to the project folder
```cmd
cd ai-cloudops-platform
```

### Step 2: Create a Python virtual environment (`.venv`)
A virtual environment keeps this project's Python libraries separate from your laptop.
```cmd
python -m venv .venv
```

### Step 3: Install Python backend libraries
```cmd
.\.venv\Scripts\pip.exe install fastapi uvicorn httpx sqlalchemy pydantic "pydantic[email]" PyJWT bcrypt prometheus-client python-dotenv pytest psycopg2-binary
```
*(Ubuntu/Linux: `./.venv/bin/pip install ...`)*

### Step 4: Start the API Gateway + All 6 Backend Microservices
```cmd
.\.venv\Scripts\python.exe scripts\run_local_no_docker.py
```
Keep this terminal window **open**! You will see:
- `auth-service` on port `8001`
- `resource-collector` on port `8002`
- `cost-analysis` on port `8003`
- `ai-intelligence` on port `8004`
- `monitoring-alerts` on port `8005`
- `reporting-service` on port `8006`
- `api-gateway` on port `8000`

### Step 5: Open a SECOND terminal window and start the Frontend
```cmd
cd ai-cloudops-platform\frontend
npm.cmd install
npm.cmd run dev
```
*(On Ubuntu/Linux or macOS, use `npm` instead of `npm.cmd`.)*

### Step 6: Open the App in Your Browser
- **Dashboard (Frontend):** http://localhost:5173
- **API Docs (Swagger):** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

### How to Stop
Press **`Ctrl + C`** in both terminal windows.

---

## 5. Option B: Run Everything WITH Docker Compose (Real DevOps Way)

This starts **PostgreSQL + Seed Data + 6 Microservices + API Gateway + React Frontend + Prometheus + Grafana** all at once.

### Step 1: Make sure Docker Desktop is OPEN and running.

### Step 2: Open CMD inside `ai-cloudops-platform`
```cmd
cd ai-cloudops-platform
```

### Step 3: Create your `.env` configuration file
- **Windows CMD:**
  ```cmd
  copy .env.example .env
  ```
- **Ubuntu / Linux / Mac:**
  ```bash
  cp .env.example .env
  ```

### Step 4: Build & Start Everything
```cmd
docker compose up --build
```
*(First run takes 3–6 minutes to download images. Next runs start in seconds.)*

### Step 5: Open the Services in Your Browser
| Tool | URL | Login |
|---|---|---|
| **React Dashboard** | http://localhost:3000 | See Demo Accounts below |
| **API Gateway Docs** | http://localhost:8000/docs | — |
| **Health Check** | http://localhost:8000/health | — |
| **Prometheus** | http://localhost:9090 | — |
| **Grafana Graphs** | http://localhost:3001 | `admin` / `cloudops_admin` |

### Step 6: Stop Safely (Your Data Is Saved!)
```cmd
docker compose down
```

---

## 6. Demo Login Accounts (Use Any of These)

| Role | Email | Password | What You Can Do |
|---|---|---|---|
| **Admin** | `admin@cloudblitz.io` | `Admin@123` | Everything (add/delete, manage users, AI, reports) |
| **Engineer** | `engineer@cloudblitz.io` | `Engineer@123` | Add/delete resources, run AI, resolve alerts, reports |
| **Viewer (Student)** | `student@cloudblitz.io` | `Student@123` | View dashboards & export CSV only (read-only) |

---

## 7. Step-by-Step Walkthrough Inside the App (First Demo)

1. **Login Page** → Click **Sign In** as Admin.
2. **Dashboard** → See total resources (`10`), estimated monthly cost, potential savings, CPU/RAM bar chart, and 6-month cost trend chart.
3. **Resources** → Click **Collect Metrics** to generate new live CPU/RAM/disk readings and save them to the database. Try filtering by `prod` or `EC2`.
4. **Monitoring** → Pick a server from the dropdown to see its CPU, Memory, and Disk graph over time.
5. **Cost Analysis** → See idle/underutilized servers and try logging a simulated cost optimization.
6. **AI Recommendations** → Click **Run AI Analysis**. Review the suggestions and click **Accept** or **Dismiss**.
7. **AI Assistant** → Click one of the quick question buttons (like *"Which resources are idle or underutilized?"*).
8. **Alerts & Incidents** → Click **Evaluate Thresholds**, then acknowledge or resolve an alert.
9. **Reports** → Click **Generate Report**, then click **Export CSV** to download an Excel-ready file.
10. **User Management** → View all users, roles, and the audit log of actions you just took.
11. **Settings** → Check the health badge of all 6 microservices.

---

## 8. (Optional) Enable Real Local AI with Ollama (Free!)

By default, the app uses a smart **rule-based fallback** so it works on any laptop. To use a real local AI model:
1. Download and install Ollama from https://ollama.com
2. Run in terminal:
   ```cmd
   ollama pull llama3.2:3b
   ollama serve
   ```
3. Refresh http://localhost:8000/health — `ai-intelligence` will automatically switch from `rule_based_fallback` to `ollama`!

---

## 9. How to Run the Automated Tests

```cmd
cd ai-cloudops-platform
set DATABASE_URL=sqlite:///./test_cloudops.db
set PYTHONPATH=backend
.\.venv\Scripts\pytest.exe tests/ -v
```
You should see: **`3 passed`**!

---

## 10. How to Push This Project to Your GitHub (Portfolio Ready!)

1. Create a new empty repository on https://github.com named `ai-cloudops-platform`.
2. Run inside `ai-cloudops-platform`:
   ```cmd
   git init
   git add .
   git commit -m "CloudBlitz AI CloudOps Platform"
   git branch -M main
   git remote add origin https://github.com/<YOUR-USERNAME>/ai-cloudops-platform.git
   git push -u origin main
   ```
3. Open the **Actions** tab on GitHub — the CI/CD pipeline (`.github/workflows/ci-cd.yml`) will automatically run tests, build the frontend, build Docker images, and scan for vulnerabilities with **Trivy**!

---

## 11. (Optional) Deploy to AWS Cloud with Terraform

> ⚠️ **Cost Warning:** Only do this if you understand AWS billing and have set up a **$5 Billing Budget Alert** in AWS Console! Never leave servers running overnight if your account is not Free Tier eligible.

See [docs/AWS_FREE_TIER_AND_TERRAFORM.md](docs/AWS_FREE_TIER_AND_TERRAFORM.md) for the full `terraform init`, `terraform plan`, `terraform apply`, and `terraform destroy` guide.

---

## 12. Common Beginner Errors & Easy Fixes

| Error | Why It Happened | Easy Fix |
|---|---|---|
| `failed to connect to the docker API` | Docker Desktop is not open | Open Docker Desktop and wait until it says **Engine running**, or use **Option A (No Docker)** above. |
| `npm.ps1 cannot be loaded` (Windows PowerShell) | PowerShell blocks `.ps1` scripts | Use `npm.cmd` instead of `npm` (e.g. `npm.cmd run dev`). |
| `422 Unprocessable Entity` on login | Invalid email domain (e.g. `.local`) | Use `@cloudblitz.io` demo emails listed in Section 6. |
| `Port 8000 / 5173 already in use` | Another program or old run is still open | Close the old terminal window or restart your terminal and try again. |
| `ollama_reachable: false` | Ollama is not installed/running | Totally normal! The app uses `rule_based_fallback` automatically. |

---

## 13. Cheat Sheet: All Important Commands (Windows CMD & Ubuntu/Linux)

| Task | Windows CMD | Ubuntu / Linux |
|---|---|---|
| Create `.env` file | `copy .env.example .env` | `cp .env.example .env` |
| Start with Docker | `docker compose up --build` | `docker compose up --build` |
| Start Docker in background | `docker compose up --build -d` | `docker compose up --build -d` |
| Check running containers | `docker compose ps` | `docker compose ps` |
| View live logs | `docker compose logs -f` | `docker compose logs -f` |
| Stop Docker safely | `docker compose down` | `docker compose down` |
| Run backend without Docker | `.\.venv\Scripts\python.exe scripts\run_local_no_docker.py` | `./.venv/bin/python scripts/run_local_no_docker.py` |
| Run frontend dev server | `cd frontend && npm.cmd run dev` | `cd frontend && npm run dev` |
| Run automated tests | `set DATABASE_URL=sqlite:///./test_cloudops.db && set PYTHONPATH=backend && .\.venv\Scripts\pytest.exe tests/ -v` | `DATABASE_URL=sqlite:///./test_cloudops.db PYTHONPATH=backend pytest tests/ -v` |
| Security scan (Trivy) | `trivy fs --severity HIGH,CRITICAL .` | `bash scripts/trivy_scan.sh` |
| Terraform preview | `cd terraform && terraform init && terraform plan` | `cd terraform && terraform init && terraform plan` |
| Terraform cleanup (AWS) | `cd terraform && terraform destroy` | `cd terraform && terraform destroy` |

---

## 14. 60-Second Interview Pitch & Resume Bullets

### How to Explain This Project in a Placement Interview
> *"I built **AI CloudOps**, a full-stack Cloud Cost Optimization and Infrastructure Monitoring platform. It uses a **React** dashboard communicating through a **FastAPI API Gateway** to **6 independent microservices** backed by **PostgreSQL**. It tracks CPU, memory, and disk utilization, estimates monthly cloud spend, detects idle resources, and uses a local **Ollama LLM with a rule-based fallback** to recommend savings. The entire stack is containerized with **Docker Compose**, monitored with **Prometheus & Grafana**, scanned with **Trivy** in a **GitHub Actions CI/CD** pipeline, and includes reusable **Terraform** modules for least-privilege AWS deployment."*

### Copy-Paste Resume Bullet Points
- Architected a **6-microservice FastAPI** platform behind an **API Gateway** with JWT/RBAC authentication, PostgreSQL (SQLAlchemy/Alembic), and a **11-page React + Recharts** dashboard.
- Integrated local **Ollama LLM** with a deterministic rule-based fallback for cost anomaly explanations, rightsizing recommendations, and natural-language CloudOps Q&A.
- Automated builds, tests, Docker image checks, and **Trivy** vulnerability scans using **GitHub Actions**; instrumented **Prometheus/Grafana** observability and modular **Terraform** IaC.

---

## 15. What to Read Next
- [docs/STUDENT_GUIDE.md](docs/STUDENT_GUIDE.md) – Full 20-topic placement syllabus + practice assignments.
- [docs/API_REFERENCE.md](docs/API_REFERENCE.md) – Every backend API endpoint listed.
- [docs/INTERVIEW_QA.md](docs/INTERVIEW_QA.md) – Top Cloud & DevOps interview questions & answers.
