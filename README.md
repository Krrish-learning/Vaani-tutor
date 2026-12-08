# Vaani

**Speak your thoughts. Get sharper every day.**

Vaani is a voice-first communication coach. It helps you speak more clearly and confidently — not by teaching grammar lectures, but by training clarity, structure, brevity, and natural phrasing. It works well if you think in Hindi or Hinglish.

This repo is built as a **learning project**: read [`BRIEF.md`](BRIEF.md), follow the phases in [`docs/LEARNING_LOG.md`](docs/LEARNING_LOG.md), and explore how a real full-stack AI product is wired.

---

## What you can do

1. Register / log in  
2. Practice a scenario (interview, project explanation, raise ask, free talk, or custom)  
3. Speak or type an answer  
4. Get **one top fix**, a better rewrite, scores, and optional voice reply  
5. Track patterns over time and run short drills on `/progress`  
6. Delete all your data anytime  

**Privacy:** audio is never stored. Only text, scores, and pattern tags are saved.

---

## Repository layout

```
Vaani-tutor/
├── BRIEF.md                 # Product brief + build phases
├── docs/
│   ├── ARCHITECTURE.md      # How the pieces connect
│   └── LEARNING_LOG.md      # What each phase taught
├── apps/
│   ├── web/                 # Next.js frontend (Netlify)
│   └── api/                 # FastAPI backend (run locally / own host)
├── docker-compose.yml
├── netlify.toml             # Netlify build for apps/web
└── .env.example             # Safe template (never commit real .env)
```

---

## Tech stack

| Layer | Choice |
|---|---|
| Web | Next.js (App Router), TypeScript, Tailwind, Zustand |
| API | FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, JWT |
| Coach | LiteLLM Router (`CoachProvider`) with primary + fallback models |
| Speech | Browser Web Speech API (STT) + `speechSynthesis` (TTS) |
| Local DB | SQLite (Postgres-ready via `DATABASE_URL`) |

If no LLM API keys are set, Vaani uses a **mock coach** so you can still practice the UI and flows.

---

## Learn by running locally

### 1. Clone and env

```bash
git clone https://origin.cursor.com/krrish-learning/Vaani-tutor.git
cd Vaani-tutor
cp .env.example .env
```

Optional in `.env`:

- `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` — real coach + fallbacks  
- `COACH_PRIMARY_MODEL` / `COACH_FALLBACK_MODELS` — LiteLLM model ids  
- Leave keys empty to use the mock coach  

### 2. Start the API

```bash
cd apps/api
py -3 -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- Health: http://localhost:8000/api/health  
- Docs: http://localhost:8000/api/docs  

### 3. Start the web app

```bash
cd apps/web
pnpm install
pnpm dev
```

Open **http://localhost:3000** (use localhost for the mic — not a LAN IP).

### 4. Docker (optional)

```bash
cp .env.example .env
docker compose up --build
```

---

## Tests

```bash
# API
cd apps/api
.\.venv\Scripts\Activate.ps1
pytest

# Web
cd apps/web
pnpm test
pnpm lint
pnpm build
```

---

## Deployment notes (learning)

### Git

Remote: `https://origin.cursor.com/krrish-learning/Vaani-tutor.git`  
Default branch: `main`

### Netlify (frontend) + Render (API)

**Live frontend:** https://animated-stroopwafel-d111ef.netlify.app  

| Piece | Host |
|---|---|
| Web (`apps/web`) | Netlify |
| API (`apps/api`) | **Render** (see `render.yaml` + [`docs/RENDER_DEPLOY.md`](docs/RENDER_DEPLOY.md)) |
| Database | Render Postgres |

Quick path:

1. Deploy API on Render with the Blueprint / steps in [`docs/RENDER_DEPLOY.md`](docs/RENDER_DEPLOY.md)  
2. Set Netlify `NEXT_PUBLIC_API_URL` to `https://YOUR-API.onrender.com`  
3. Redeploy Netlify  
4. Register and practice on the live site  

Admin (Netlify): https://app.netlify.com/projects/animated-stroopwafel-d111ef

### Secrets

- Never commit `.env`  
- Use `.env.example` as the template  
- Put provider keys only in local env or host dashboards  

---

## Key concepts to explore

| Topic | Where to look |
|---|---|
| Coach JSON contract | `apps/api/app/schemas/coach.py` |
| LiteLLM routing / fallbacks | `apps/api/app/services/coach/routing.py` |
| Prompt rules | `apps/api/app/services/coach/prompts.py` |
| Practice state machine | `apps/web/src/store/practiceStore.ts` |
| Mic / STT | `apps/web/src/lib/stt.ts` |
| Pattern memory | `apps/api/app/services/patterns.py` |
| Design tokens | `apps/web/src/styles/globals.css` |

More detail: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and [`docs/LEARNING_LOG.md`](docs/LEARNING_LOG.md).

---

## Env reference

| Variable | Purpose |
|---|---|
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` / … | Provider keys (empty → mock coach) |
| `COACH_PRIMARY_MODEL` | LiteLLM primary model id |
| `COACH_FALLBACK_MODELS` | Comma-separated fallback model ids |
| `COACH_NUM_RETRIES` / `COACH_TIMEOUT_SECONDS` / `COACH_COOLDOWN_SECONDS` | Router reliability |
| `COACH_MODEL` | Legacy primary id (used if primary unset) |
| `DATABASE_URL` | SQLAlchemy URL |
| `JWT_SECRET` | Sign JWTs (change in production) |
| `WEB_ORIGIN` | Allowed CORS origin (must match the web URL) |
| `DAILY_TURN_LIMIT` | Per-user daily answer cap |
| `NEXT_PUBLIC_API_URL` | Browser → API base URL |

---

## License / purpose

Built for hands-on learning of full-stack AI product engineering. Follow the brief, keep steps small, and update the learning log when you change behavior.
