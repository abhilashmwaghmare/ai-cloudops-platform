# CloudBlitz – AI CloudOps Platform

> **New to DevOps / Docker?** Start with the beginner-friendly guide: **[FRESHERS_README.md](FRESHERS_README.md)** (step-by-step plain-English instructions, with and without Docker).

**Intelligent Cloud Cost Optimization & Infrastructure Monitoring Platform**  
**CloudBlitz | Powered By Greamio Technologies Pvt. Ltd.**

A placement-ready, industry-oriented full-stack **Cloud & DevOps** project built with:
- **Frontend:** React.js, Vite, Tailwind CSS, Recharts, Axios, React Router (11 pages, orange-themed enterprise UI, Light & Dark mode)
- **API Gateway:** FastAPI (`:8000`) — separate component routing traffic to all 6 microservices
- **6 Independent Backend Microservices (FastAPI):**
  1. `auth-service` (`:8001`) – Registration, Login, Logout, JWT, RBAC, Profile & Audit Logs
  2. `resource-collector` (`:8002`) – Simulated & optional read-only AWS EC2 inventory + CPU/RAM/disk metrics
  3. `cost-analysis` (`:8003`) – Estimated monthly spend, idle detection, rightsizing, optimization history
  4. `ai-intelligence` (`:8004`) – Local **Ollama** LLM + automatic **rule-based fallback** (no paid API keys)
  5. `monitoring-alerts` (`:8005`) – Threshold alerts, incident workflow, Prometheus `/metrics`
  6. `reporting-service` (`:8006`) – Daily/monthly report snapshots + CSV export
- **Database:** PostgreSQL 16 with SQLAlchemy ORM, Alembic migrations, `schema.sql`, and idempotent seed script
- **DevOps & Cloud:** Docker, Docker Compose, GitHub Actions CI/CD, Trivy security scanning, Prometheus, Grafana, Terraform (Free-Tier friendly, least-privilege IAM)

---

## System Architecture

![CloudBlitz AI CloudOps System Architecture](docs/images/architecture_diagram.svg)

---

## Dashboard UI Preview

![CloudBlitz AI CloudOps Dashboard UI Preview](docs/images/dashboard_ui_preview.svg)

### All 11 Included Frontend Pages
1. **Login & Registration** (`/login`) – Orange-branded split screen with demo accounts & JWT auth
2. **Main Dashboard** (`/`) – 6 KPI cards, CPU vs Memory bar chart, 6-month cost trend area chart, alerts & AI cards
3. **Cloud Resource Inventory** (`/resources`) – Search, environment & type filters, Add/Delete, Simulated Collect & AWS Sync
4. **Infrastructure Monitoring** (`/monitoring`) – Resource time-series line charts & health matrix
5. **Cloud Cost Analysis** (`/costs`) – Estimated spend breakdown, environment pie chart, idle table & Log Optimization form
6. **AI Recommendations** (`/recommendations`) – Run AI Analysis, Accept/Dismiss workflow, engine badge
7. **AI Cloud Assistant** (`/assistant`) – Natural-language Q&A with quick FinOps prompts
8. **Alerts & Incident History** (`/alerts`) – Threshold evaluation, Acknowledge & Resolve workflow
9. **Reports & Analytics** (`/reports`) – Daily/monthly report generation & CSV export
10. **User Management** (`/users`) – RBAC role assignment & audit trail
11. **Settings & System Health** (`/settings`) – Profile update, active mode & live microservice health grid

---

## UI Design System & Brand Color Palette

![CloudBlitz AI CloudOps Color Palette](docs/images/color_palette.svg)

| Token | Hex | Usage |
|---|---|---|
| `brand-50` | `#fff7ed` | Active nav background, light orange callouts |
| `brand-100` | `#ffedd5` | Mode badges, soft highlights |
| `brand-500` | `#f97316` | CPU chart bars, focus rings, icons |
| `brand-600` | `#ea580c` | Primary buttons, area chart line, brand logo |
| `brand-700` | `#c2410c` | Button hover, active nav text |
| `slate-900` | `#0f172a` | Primary text (light mode) / card surfaces (dark mode) |
| `emerald-500` | `#10b981` | Savings, healthy status |
| `blue-500` | `#3b82f6` | Memory utilization, info badges |
| `violet-500` | `#8b5cf6` | AI engine badges |
| `red-600` | `#dc2626` | Critical alerts |

Typography: **Inter** (system sans-serif fallback) with full **Light & Dark Mode** toggle stored in `localStorage`.

---

## Quick Start (Mode A – Local Student Mode, Zero Cloud Cost)

### Prerequisites
- Docker Desktop (with Docker Compose v2)
- Optional: [Ollama](https://ollama.com) installed locally with `ollama pull llama3.2:3b`

### Windows CMD
```cmd
cd ai-cloudops-platform
copy .env.example .env
docker compose up --build
```

### Ubuntu / Linux
```bash
cd ai-cloudops-platform
cp .env.example .env
docker compose up --build
```

### Safe Shutdown (Preserves PostgreSQL Data)
```cmd
docker compose down
```

### Access URLs
| Service | URL |
|---|---|
| React Frontend Dashboard | http://localhost:3000 |
| API Gateway (Swagger Docs) | http://localhost:8000/docs |
| Gateway Aggregated Health | http://localhost:8000/health |
| Prometheus | http://localhost:9090 |
| Grafana (`admin` / `cloudops_admin`) | http://localhost:3001 |

### Demo Accounts (Local Student Mode Only)
| Role | Email | Password |
|---|---|---|
| Admin | `admin@cloudblitz.io` | `Admin@123` |
| Engineer | `engineer@cloudblitz.io` | `Engineer@123` |
| Viewer (Student) | `student@cloudblitz.io` | `Student@123` |

---

## Important Disclaimers
- **Estimated Costs Only:** Costs in Local Student Mode are calculated from `backend/common/pricing.py` (configurable on-demand catalog) and are **NOT live AWS billing data**.
- **Advisory AI:** AI recommendations **never execute cloud infrastructure changes automatically**.
- **No Paid AI Keys Required:** When Ollama is not reachable, the AI engine automatically falls back to a transparent rule-based analysis engine.
- **AWS Free Tier Safety:** Always verify your own AWS account's Free Tier eligibility before running `terraform apply`. See [docs/AWS_FREE_TIER_AND_TERRAFORM.md](docs/AWS_FREE_TIER_AND_TERRAFORM.md).

---

## Documentation Index
- [Student Placement Training Guide (All 20 Topics + Assignments)](docs/STUDENT_GUIDE.md)
- [API Gateway & Microservices Reference](docs/API_REFERENCE.md)
- [AWS Free Tier & Terraform Deployment Guide](docs/AWS_FREE_TIER_AND_TERRAFORM.md)
- [Technical Interview Questions & Answers](docs/INTERVIEW_QA.md)

## Running Tests Locally
```cmd
cd ai-cloudops-platform
pip install pytest fastapi httpx sqlalchemy pydantic pydantic[email] PyJWT bcrypt prometheus-client python-dotenv
set DATABASE_URL=sqlite:///./test_cloudops.db
set PYTHONPATH=backend
pytest tests/ -v
```
