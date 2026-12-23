# CloudBlitz AI CloudOps – Complete In-Depth Project Playbook (Student & Trainer Edition)

**CloudBlitz | Powered By Greamio Technologies Pvt. Ltd.**  
**Project Title:** AI CloudOps – Intelligent Cloud Cost Optimization & Infrastructure Monitoring Platform

> **Who is this document for?**  
> Complete beginners, placement-batch students, and trainers who need to **understand, explain, teach, and perform** this entire project from **absolute scratch** — with **every specification, every technology + WHY we use it, and every single basic command**.

---

## 1. Project Overview & Specifications (What Is This Project?)

### The Real-World Problem
Companies run hundreds of virtual servers on AWS/cloud. Typically **20%–35% of the monthly cloud bill is wasted** because:
- Servers sit **idle** (low CPU/RAM) yet keep charging 24/7.
- Development/staging machines stay ON overnight and on weekends.
- Unattached storage volumes (EBS) keep billing quietly.
- Overloaded servers hit high CPU/RAM and cause **outages or slow websites**.

### Our Solution
**AI CloudOps** is a full-stack enterprise web platform that:
1. Monitors cloud resources (**CPU, RAM, Disk, Network**).
2. Calculates **estimated monthly expenditure** from a configurable pricing catalog (clearly labeled — never fakes live AWS billing).
3. Detects **idle/underutilized** resources and estimates **potential savings**.
4. Generates **AI-powered recommendations** and answers natural-language questions using local **Ollama** (with an automatic **rule-based fallback** so it works without paid API keys).
5. Fires **threshold alerts** (CPU ≥ 80%, RAM ≥ 85%, Disk ≥ 85%) and tracks incident resolution.
6. Produces **daily/monthly reports** and downloadable **CSV exports**.
7. Secures everything with **JWT Authentication & Role-Based Access Control (RBAC)** (`admin`, `engineer`, `viewer`) + full **audit logs**.

### Full Project Specifications

| Component | Port | Responsibility |
|---|---|---|
| React Frontend | `5173` (dev) / `3000` (Docker) | 11-page orange-themed enterprise UI (Light & Dark mode) |
| API Gateway | `8000` | Single entry point routing requests to all 6 microservices |
| Service 1: `auth-service` | `8001` | Register, login, logout, JWT, RBAC, profile, audit logs |
| Service 2: `resource-collector` | `8002` | Simulated + optional read-only AWS EC2 inventory & metrics |
| Service 3: `cost-analysis` | `8003` | Estimated costs, idle detection, rightsizing, optimization history |
| Service 4: `ai-intelligence` | `8004` | Ollama LLM + rule-based fallback, assistant Q&A |
| Service 5: `monitoring-alerts` | `8005` | Threshold alerts, incident lifecycle, Prometheus `/metrics` |
| Service 6: `reporting-service` | `8006` | Daily/monthly reports & CSV export |
| PostgreSQL 16 (Docker) | `5432` | Primary relational database (10 tables) |
| SQLite (No-Docker mode) | `local_dev.db` | Lightweight local fallback database |
| Prometheus | `9090` | Scrapes `/metrics` from all 7 FastAPI apps every 15s |
| Grafana | `3001` | Live provisioned monitoring dashboards |

---

## 2. Technology Stack & WHY We Use Each Technology

A great student doesn't just say *"I used FastAPI"* — they explain **WHY**:

| Layer | Technology | Why We Use It (In Interview-Ready Language) |
|---|---|---|
| **Frontend UI** | **React.js + Vite** | Component-based, fast hot-reload (`Vite` is much faster than old Create React App), industry standard. |
| **Styling** | **Tailwind CSS** | Rapid responsive design + effortless Dark/Light mode without writing huge CSS files. |
| **Charts** | **Recharts** | Clean React-native charts (`AreaChart`, `BarChart`, `LineChart`, `PieChart`) for CPU/RAM & cost trends. |
| **HTTP Client** | **Axios** | Supports interceptors — automatically attaches the `JWT` token to every request and handles `401` redirects in one file. |
| **Routing** | **React Router** | Multi-page dashboard navigation without full browser reloads + protected routes. |
| **Backend API** | **Python FastAPI** | Async, super fast, automatic Swagger UI (`/docs`), built-in Pydantic validation, and widely used in AI/ML + DevOps. |
| **Data Validation** | **Pydantic** | Validates incoming JSON automatically (e.g., rejects invalid emails, negative costs, bad status values with HTTP `422`). |
| **ORM & Migrations** | **SQLAlchemy + Alembic** | Lets us query the database safely in Python (prevents SQL injection) and manage schema changes safely without losing data. |
| **Database** | **PostgreSQL 16** | Industry-standard, free, open-source relational database supporting strong foreign keys, indexes, and production workloads. |
| **Auth & Security** | **JWT + bcrypt** | Stateless authentication (great for microservices!) + strong one-way password hashing (never stores plain passwords). |
| **AI Engine** | **Ollama + Rule-Based Fallback** | Runs open-source LLMs (`llama3.2:3b`) locally for **free** with zero data leak; rule-based fallback guarantees reliability without a GPU. |
| **Containerization** | **Docker + Docker Compose** | Eliminates *"it works on my laptop"* — starts Frontend, Gateway, 6 microservices, PostgreSQL, Prometheus & Grafana with 1 command. |
| **CI/CD** | **GitHub Actions** | Automates pytest, Vite build, Docker builds, and Trivy scans on every push/PR to catch bugs early. |
| **Security Scan** | **Trivy** | Free, fast scanner that finds vulnerable OS/Python packages and Dockerfile misconfigurations. |
| **Monitoring** | **Prometheus + Grafana** | Standard Cloud-Native observability stack: Prometheus collects time-series metrics; Grafana visualizes latency, request rate, and service health. |
| **IaC & Cloud** | **Terraform + AWS** | Reproducible cloud infra (`VPC`, `Subnet`, `SG`, least-privilege `IAM`, `EC2`) written as code — easy to audit and destroy (`terraform destroy`). |

---

## 3. Where to Start & Learning Order (How to Teach Students From Zero)

Follow this exact **8-Phase Teaching Order**:
1. **Day 1 – Basics & Architecture:** Explain Frontend, Backend, API, Microservices, API Gateway, Database using the restaurant analogy.
2. **Day 2 – Database Layer:** Walk through [database/schema.sql](file:///c:/Users/Greamio/OneDrive/Desktop/Cloud-Cost-2026/ai-cloudops-platform/database/schema.sql), [backend/common/models.py](file:///c:/Users/Greamio/OneDrive/Desktop/Cloud-Cost-2026/ai-cloudops-platform/backend/common/models.py), and [seed_data.py](file:///c:/Users/Greamio/OneDrive/Desktop/Cloud-Cost-2026/ai-cloudops-platform/database/seed/seed_data.py).
3. **Day 3 – Backend Microservices:** Walk through `auth-service` → `api-gateway` → `resource-collector` → `cost-analysis` → `ai-intelligence` → `monitoring-alerts` → `reporting-service`.
4. **Day 4 – Frontend Dashboard:** Show `api.js` (Axios), `useAuth.jsx` (JWT), `Layout.jsx` (sidebar/theme), and the 11 pages.
5. **Day 5 – Run Locally (Option A: No Docker) & Test:** Run `pytest` and explore all 11 pages live.
6. **Day 6 – Docker Compose + PostgreSQL + Prometheus + Grafana (Option B):** Start the full container stack and explore Grafana dashboards.
7. **Day 7 – Git, GitHub Actions CI/CD & Trivy Security Scan:** Push code, watch automated tests & security scan pass.
8. **Day 8 – Terraform & Safe AWS Deployment:** Check Free Tier, set $5 budget alert, `plan` → confirm → `apply` → deploy → verify → `destroy`.

---

## 4. Complete Step-by-Step Execution (Every Single Basic Command)

### Step 0: Check Installed Tools
**Windows CMD:**
```cmd
python --version
node --version
npm.cmd --version
git --version
docker --version
```
**Ubuntu / Linux:**
```bash
python3 --version
node --version
npm --version
git --version
docker --version
```

*(If missing: install Python 3.11+ checking "Add to PATH", Node.js LTS, Git, and Docker Desktop.)*

---

### Step 1: Enter the Project Directory
```cmd
cd ai-cloudops-platform
dir
```
*(Ubuntu/Linux: `cd ai-cloudops-platform && ls -la`)*

---

### Step 2: Create Environment Configuration File (`.env`)
**Windows CMD:**
```cmd
copy .env.example .env
```
**Ubuntu / Linux:**
```bash
cp .env.example .env
```

---

### Step 3A: Run Locally WITHOUT Docker (Easiest First Run)
**1. Create & activate Python virtual environment:**
```cmd
python -m venv .venv
.\.venv\Scripts\activate
```
*(Ubuntu/Linux: `python3 -m venv .venv && source .venv/bin/activate`)*

**2. Install Python backend dependencies:**
```cmd
pip install fastapi uvicorn httpx sqlalchemy pydantic "pydantic[email]" PyJWT bcrypt prometheus-client python-dotenv pytest psycopg2-binary
```

**3. Run automated backend tests (`pytest`):**
- **Windows CMD:**
  ```cmd
  set DATABASE_URL=sqlite:///./test_cloudops.db
  set PYTHONPATH=backend
  pytest tests/ -v
  ```
- **Ubuntu / Linux:**
  ```bash
  DATABASE_URL=sqlite:///./test_cloudops.db PYTHONPATH=backend pytest tests/ -v
  ```
- *Expected output:* `3 passed`

**4. Start API Gateway + all 6 microservices (Terminal 1):**
```cmd
python scripts/run_local_no_docker.py
```

**5. Install & start React Frontend (Terminal 2):**
- **Windows CMD / PowerShell:**
  ```cmd
  cd frontend
  npm.cmd install
  npm.cmd run dev
  ```
- **Ubuntu / Linux:**
  ```bash
  cd frontend
  npm install
  npm run dev
  ```

**6. Verify in browser:**
- Frontend Dashboard: **http://localhost:5173**
- API Gateway Swagger: **http://localhost:8000/docs**
- Health Check (all 6 services `"ok"`): **http://localhost:8000/health**

**7. Stop safely:** Press `Ctrl + C` in both terminals.

---

### Step 3B: Run WITH Docker Compose (Full Enterprise Stack)
*(Make sure Docker Desktop is open and says "Engine running".)*

```cmd
cd ai-cloudops-platform
docker compose up --build -d
```

**Verify running containers:**
```cmd
docker compose ps
```

**View live logs (if debugging):**
```cmd
docker compose logs -f api-gateway
docker compose logs -f auth-service
```

**Access URLs:**
| Service | URL | Credentials |
|---|---|---|
| React Frontend | http://localhost:3000 | Demo accounts below |
| API Gateway Docs | http://localhost:8000/docs | — |
| Health Check | http://localhost:8000/health | — |
| Prometheus | http://localhost:9090 | — |
| Grafana | http://localhost:3001 | `admin` / `cloudops_admin` |

**Stop safely (keeps PostgreSQL volume intact):**
```cmd
docker compose down
```

**Demo Login Accounts:**
| Role | Email | Password |
|---|---|---|
| Admin | `admin@cloudblitz.io` | `Admin@123` |
| Engineer | `engineer@cloudblitz.io` | `Engineer@123` |
| Viewer | `student@cloudblitz.io` | `Student@123` |

---

### Step 4: Test Production Frontend Build
```cmd
cd frontend
npm.cmd run build
```
*(Ubuntu/Linux: `npm run build` — generates optimized `frontend/dist/` bundle.)*

---

### Step 5: Optional — Enable Live Local AI (Ollama)
```cmd
ollama pull llama3.2:3b
ollama serve
```
Refresh http://localhost:8000/health → `ai-intelligence` switches automatically from `rule_based_fallback` to `ollama`.

---

### Step 6: Security Scanning With Trivy
- **Windows:** `trivy fs --severity HIGH,CRITICAL .`
- **Ubuntu / Linux:** `bash scripts/trivy_scan.sh`

---

### Step 7: Push to GitHub & Trigger CI/CD Pipeline
```bash
git init
git add .
git commit -m "CloudBlitz AI CloudOps Platform"
git branch -M main
git remote add origin https://github.com/<YOUR-USERNAME>/ai-cloudops-platform.git
git push -u origin main
```
Open your GitHub repository → **Actions** tab → watch `backend-tests`, `frontend-build`, `docker-build-and-scan`, and `deploy-dry-run` execute automatically.

---

### Step 8: Optional AWS Deployment With Terraform (Mode B)
> **Before running `apply`:** Check AWS Billing Console for your account's actual Free Tier eligibility and create a **$5 Monthly Budget Alert**.

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars: set your existing key_name and YOUR_PUBLIC_IP/32

terraform init
terraform validate
terraform plan
# Carefully inspect every resource, then confirm:
terraform apply
```

SSH into the created EC2 instance (using the output `ec2_public_ip`), clone your repo, copy `.env.example` to `.env` with strong random passwords, and run:
```bash
docker compose up --build -d
```

**Mandatory cleanup after demo to avoid AWS charges:**
```bash
cd terraform
terraform destroy
```

---

## 5. How a Student Should Present This Project in Depth (3-Minute Viva Script)

1. **Problem (20s):** *"Companies waste 20–35% of cloud spend on idle and oversized resources while risking outages from high CPU/RAM spikes."*
2. **Architecture (40s):** *"I built AI CloudOps with a React + Tailwind frontend communicating through a FastAPI API Gateway (`:8000`) to 6 independent microservices (`:8001`–`:8006`) sharing a normalized 10-table PostgreSQL database."*
3. **Why Microservices + Gateway? (30s):** *"Each domain—auth, resource collection, cost analysis, AI engine, alerts, and reporting—has its own codebase, requirements, and Dockerfile. The gateway centralizes routing, CORS, and health aggregation."*
4. **AI & Safety (30s):** *"The AI engine uses local Ollama (`llama3.2:3b`) with an automatic rule-based fallback, so no paid API keys are needed. It labels estimated costs clearly and never modifies infrastructure automatically."*
5. **DevOps & Security (40s):** *"Everything runs with one `docker compose up --build` command. Prometheus scrapes `/metrics` from every service into Grafana dashboards. GitHub Actions runs pytest, Vite build, Docker builds, and Trivy scans. Terraform provisions least-privilege AWS infrastructure with no EKS or NAT Gateway to control costs."*
6. **Live Demo (20s):** Show Login → Dashboard → Collect Metrics → Run AI Analysis → AI Assistant → Resolve Alert → Export CSV → Grafana.
