# Unisphere

A full-stack social media platform built as my final year project that has communities, threaded posts, voting and real-time DMs.

## Tech stack

**Backend:** FastAPI, SQLAlchemy (async), Alembic, PostgreSQL, WebSockets, JWT auth

**Frontend:** React 18, TypeScript, Tailwind CSS, Zustand, React Router v6, Axios

**Deployment:** Vercel (frontend) · AWS Lightsail + Caddy + PostgreSQL (backend)

## Features

- Register / login with JWT authentication
- Create and join communities
- Create posts, upvote/downvote
- Threaded nested comments with replies
- Real-time direct messaging via WebSockets
- User profiles with post and comment history
- Search posts and communities

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL running locally

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

API runs at `http://localhost:8000`  
Swagger docs at `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

App runs at `http://localhost:5173`

## Environment variables

### Backend `.env`

| Variable                      | Description                                          |
| ----------------------------- | ---------------------------------------------------- |
| `DATABASE_URL`                | PostgreSQL connection string (use `+asyncpg` driver) |
| `SECRET_KEY`                  | Random secret for JWT signing                        |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime (default: 30)                  |
| `REFRESH_TOKEN_EXPIRE_DAYS`   | Refresh token lifetime (default: 7)                  |
| `ALLOWED_ORIGINS`             | Comma-separated list of CORS origins                 |

### Frontend `.env`

| Variable       | Description                                  |
| -------------- | -------------------------------------------- |
| `VITE_API_URL` | Backend base URL                             |
| `VITE_WS_URL`  | WebSocket base URL (use `ws://` or `wss://`) |

## Production deployment

### Frontend — Vercel

- Root directory: `frontend`, framework preset: **Vite**.
- `frontend/vercel.json` adds an SPA rewrite so `BrowserRouter` deep links
  (e.g. `/c/name`, `/post/:id`) don't return 404 on refresh.
- Environment variables in Vercel:
  - `VITE_API_URL=https://18.130.243.240.sslip.io`
  - `VITE_WS_URL=wss://18.130.243.240.sslip.io` (WebSocket — not enabled yet)

### Backend — AWS Lightsail (Ubuntu 22.04)

- PostgreSQL 16 runs on the same instance and is reachable only via `localhost`.
- FastAPI runs under `systemd` (`unisphere.service`) with uvicorn on
  `127.0.0.1:8000` (auto-restart on failure).
- Caddy terminates HTTPS and reverse-proxies to `127.0.0.1:8000`:

  ```
  18.130.243.240.sslip.io {
      reverse_proxy 127.0.0.1:8000
  }
  ```

  TLS is issued automatically via Let's Encrypt (HTTP-01).
- Firewall (Lightsail console): allow `22`, `80`, `443`; keep `5432` closed.
- Production `.env` lives on the server only (not committed) and sets real
  `DATABASE_URL`, `SECRET_KEY` and `ALLOWED_ORIGINS` (must include the Vercel origin).

#### Deploy steps (summary)

```bash
cd backend
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env    # fill in real values
alembic upgrade head
python seed.py          # optional demo data
sudo systemctl enable --now unisphere.service
```

### WebSocket (deferred)

Real-time DMs use WebSockets but are not enabled in production yet. When ready,
set `VITE_WS_URL` to `wss://18.130.243.240.sslip.io`; Caddy already forwards
WebSocket upgrades without extra config.

## Project structure

```
unisphere/
├── backend/
│   ├── app/
│   │   ├── core/        # config, security, deps
│   │   ├── db/          # session, base
│   │   ├── models/      # SQLAlchemy models
│   │   ├── routers/     # all API routes
│   │   ├── schemas/     # Pydantic schemas
│   │   └── main.py
│   ├── alembic/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── pages/
│   │   ├── store/
│   │   └── types/
│   ├── package.json
│   └── .env.example
└── README.md
```

67
