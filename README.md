# TeleCyber Intelligence

**AI-Powered Telecom Network Intelligence & Cybersecurity Platform**

A full-stack platform combining telecom network monitoring (4G/5G/FTTH), a
cybersecurity SOC, AI-driven anomaly detection, predictive analytics, and an
interactive geographic map — built with Next.js, FastAPI, and PostgreSQL.

> **Status:** starter / architecture scaffold. Auth, RBAC, database models, the
> simulator engine, and the Overview page are implemented end-to-end. Remaining
> pages (Telecom Monitoring, KPIs, full SOC, AI Intelligence, Analytics,
> Reports, Users & Roles) are scaffolded in the folder structure and should be
> built following the same pattern as `overview/page.tsx` and
> `api/routes/security.py`. See **Roadmap** below.

---

## 1. Architecture

```
telecyber/
├── backend/                  FastAPI service
│   ├── app/
│   │   ├── core/             config.py, security.py (JWT, hashing, password policy)
│   │   ├── database/         session.py (async SQLAlchemy)
│   │   ├── models/           User, Site, Cell, SecurityEvent, Incident, Alert, AIAnalysis, Prediction, AuditLog
│   │   ├── schemas/          Pydantic request/response models
│   │   ├── api/routes/       auth, sites, security (extend: cells, kpis, traffic, alerts, incidents, ai, predictions, reports, users)
│   │   ├── api/deps.py       get_current_user + RBAC (require_permission / require_role)
│   │   ├── services/ai/      anomaly_detection.py (IsolationForest), threat_classifier.py
│   │   ├── simulator/        engine.py — realistic telecom + attack data generator
│   │   └── main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/                 Next.js (App Router) + TypeScript + Tailwind
│   ├── app/(auth)/login/
│   ├── app/(dashboard)/overview/     ← fully wired example page
│   ├── app/(dashboard)/{telecom,soc,map,alerts,...}/  ← extend using the same pattern
│   ├── components/layout/Sidebar.tsx  role-filtered navigation
│   ├── components/dashboard/KpiCard.tsx
│   ├── lib/api.ts            typed fetch client with JWT handling
│   ├── Dockerfile
│   └── .env.example
├── docker-compose.yml        db + backend + frontend
├── .github/workflows/ci.yml
└── .gitignore
```

## 2. Design reference

A static HTML preview of the Overview dashboard's visual language (dark navy +
blue/cyan corporate SOC theme, KPI cards, live indicator, AI risk gauge, SOC
incident table, telecom map) is included in this conversation as
`telecyber_dashboard_preview.html` — open it directly in a browser. The
Next.js `overview/page.tsx` implements the same KPI row against the live API;
port the remaining chart/table/map sections from the preview into React
components under `components/dashboard/` using **Recharts** and
**react-leaflet**, exactly as listed in `package.json`.

## 3. Roles (RBAC)

| Role | Access |
|---|---|
| `ADMIN` | Full access to every module |
| `SOC_ANALYST` | Cybersecurity, Threats, Alerts, Incidents, Security analytics |
| `NETWORK_ENGINEER` | Telecom monitoring, Network KPIs, Cells, Sites, Network analytics |
| `DATA_ANALYST` | Data analytics, Reports, AI analytics, Charts |

Enforced **both** in the sidebar (`components/layout/Sidebar.tsx`, UX only)
and on every API route via `Depends(require_permission("..."))` in
`backend/app/api/deps.py` — the frontend hiding a link is never the real
security boundary.

## 4. Local installation

### Prerequisites
- Node.js 20+, Python 3.12+, Docker & Docker Compose, PostgreSQL 16 (or use the bundled container)

### Option A — Docker (recommended)
```bash
git clone https://github.com/sabirmgalles/telecyber-intelligence.git
cd telecyber-intelligence

cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
# edit backend/.env: set SECRET_KEY with `openssl rand -hex 32`

docker compose up --build
```
- Frontend: http://localhost:3000
- Backend docs (OpenAPI/Swagger): http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

### Option B — manual
```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit DATABASE_URL + SECRET_KEY
alembic upgrade head    # once migrations are generated — see Roadmap
uvicorn app.main:app --reload

# Frontend (new terminal)
cd frontend
npm install
cp .env.example .env
npm run dev
```

## 5. Environment variables

**backend/.env**
| Variable | Description |
|---|---|
| `SECRET_KEY` | JWT signing secret — generate with `openssl rand -hex 32`, never commit |
| `DATABASE_URL` | `postgresql+asyncpg://user:pass@host:5432/db` |
| `ALLOWED_ORIGINS` | JSON list of allowed frontend origins for CORS |
| `SIMULATOR_ENABLED` / `SIMULATOR_MODE` | `normal \| high_traffic \| attack \| degradation` |

**frontend/.env**
| Variable | Description |
|---|---|
| `NEXT_PUBLIC_API_URL` | Backend base URL |
| `NEXT_PUBLIC_MAP_TOKEN` | Map tile provider token (Mapbox, if used instead of default Leaflet/OSM tiles) |

Never commit real `.env` files — only `.env.example` belongs in git.

## 6. Database setup

Entities: `User, Role, Site, Cell, NetworkMetric, TrafficRecord, SecurityEvent,
Incident, Alert, AIAnalysis, Prediction, AuditLog, Report`. Models are defined
with SQLAlchemy 2.0 in `backend/app/models/`. To generate the initial
migration once Alembic is initialized:
```bash
cd backend
alembic init alembic          # first time only
alembic revision --autogenerate -m "init schema"
alembic upgrade head
```

## 7. Demo credentials

Demo mode seeds an admin account so the platform is usable immediately after
install (create this via `/api/auth/register` on first boot, or add a seed
script under `backend/app/database/seed.py`):
```
Email:    admin@telecyber.demo
Password: TeleCyber#2026
Role:     ADMIN
```
Change this password immediately in any non-local environment.

## 8. GitHub deployment

```bash
git init
git remote add origin https://github.com/sabirmgalles/telecyber-intelligence.git
git add .
git commit -m "Initial commit: TeleCyber Intelligence platform"
git branch -M main
git push -u origin main
```

## 9. Vercel deployment (frontend)

1. Push the repo to GitHub (above).
2. Go to https://vercel.com/sabirmgalles-projects → **Add New Project** → import `telecyber-intelligence`.
3. Set **Root Directory** to `frontend`.
4. Add environment variables in Vercel → Project → Settings → Environment Variables:
   - `NEXT_PUBLIC_API_URL` = your deployed backend URL
   - `NEXT_PUBLIC_MAP_TOKEN` = your map token
5. Deploy. Vercel auto-detects Next.js (`output: "standalone"` is already set).

## 10. Backend deployment

FastAPI is not a Vercel-native runtime — deploy it separately on a service
that runs long-lived containers, e.g. **Render, Railway, Fly.io, or a VPS**:
1. Provision a managed PostgreSQL instance (or use the platform's add-on).
2. Set the same variables as `backend/.env.example` in the platform's dashboard.
3. Deploy using `backend/Dockerfile` (`docker build -t telecyber-backend ./backend`).
4. Point the frontend's `NEXT_PUBLIC_API_URL` at this backend's public URL.
5. Update `ALLOWED_ORIGINS` in the backend to include the Vercel frontend domain.

## 11. API documentation

FastAPI auto-generates OpenAPI docs once running:
- Swagger UI: `/docs`
- ReDoc: `/redoc`
- Raw schema: `/openapi.json`

## 12. Security checklist

- [x] Passwords hashed with bcrypt, never stored/logged in plaintext
- [x] JWT access + refresh tokens, short-lived access tokens
- [x] Password strength policy (8+ chars, upper/lower/digit/special)
- [x] Account lockout after 5 failed attempts (15 min)
- [x] Rate limiting on `/api/auth/login` (slowapi)
- [x] RBAC enforced server-side on every route
- [x] CORS restricted to configured origins
- [x] Audit log table for auth + sensitive actions
- [ ] Email verification flow (stubbed — wire up an email provider)
- [ ] MFA/TOTP verification (schema ready, verification logic TODO)
- [ ] CSRF protection if switching from Bearer tokens to cookie sessions
- [ ] Secrets rotation / vault integration for production

## 13. Roadmap

- [ ] Wire remaining API routers (`cells`, `kpis`, `traffic`, `alerts`, `incidents`, `ai`, `predictions`, `reports`, `users`) following `security.py`'s pattern
- [ ] Alembic initial migration + seed script (demo admin + 50+ sites/100+ cells)
- [ ] WebSocket/SSE channel for live KPI + alert streaming
- [ ] Build remaining dashboard pages/components (Telecom Monitoring, KPI charts, full SOC, AI Intelligence, Analytics, Reports, Users & Roles) reusing `KpiCard` and the preview HTML as the visual spec
- [ ] Telecom map with `react-leaflet`, site/cell popups, and severity-colored markers
- [ ] PDF/CSV report export
- [ ] AI assistant endpoint (RAG over live platform data, scoped by role)

---

**Project:** TeleCyber Intelligence
**Creator:** Sabir MGALLES
**GitHub:** https://github.com/sabirmgalles
**Vercel:** https://vercel.com/sabirmgalles-projects
**Contact:** mgallessabir@gmail.com
**LinkedIn:** https://www.linkedin.com/in/sabirmgalles2000

## License

MIT — see LICENSE.
