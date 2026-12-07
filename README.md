# Vaani

Speak your thoughts. Get sharper every day.

Voice-first communication coach for clarity, structure, brevity, and confidence — built for learners who may think in Hindi or Hinglish.

See [`BRIEF.md`](BRIEF.md) for product rules and phase history. All 9 phases are implemented in this repo.

## Stack

- **Web:** Next.js (App Router) + TypeScript + Tailwind + Zustand
- **API:** FastAPI + Pydantic v2 + SQLAlchemy 2 + Alembic + JWT
- **Coach:** LiteLLM Router via `CoachProvider` (multi-provider primary + fallbacks; mock coach if no provider keys)
- **Speech:** Browser Web Speech API (STT) + `speechSynthesis` (TTS), behind swappable interfaces

## Quick start (local)

```bash
cp .env.example .env
# Optional: set provider keys (ANTHROPIC_API_KEY / OPENAI_API_KEY / …) for the real coach.
# Leave empty to use the mock coach. Fallbacks are configured via COACH_FALLBACK_MODELS.
```

### API

```bash
cd apps/api
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Web (new terminal)

```bash
cd apps/web
pnpm install
pnpm dev
```

- App: http://localhost:3000  
- Health: http://localhost:8000/api/health  
- API docs: http://localhost:8000/api/docs  

## Docker Compose

Requires Docker Desktop.

```bash
cp .env.example .env
docker compose up --build
```

## Tests

```bash
# API
cd apps/api
.\.venv\Scripts\Activate.ps1
pytest

# Web (unit)
cd apps/web
pnpm test
```

## Main flows to try

1. Register at `/register`
2. Open `/practice`, pick a scenario, type or speak an answer
3. Read **Fix this first**, use **Hear it, then repeat it**
4. Open `/progress` for trends and create a drill
5. Use **Delete my data** when you want a clean slate

## Privacy

- Audio is never stored
- Only transcripts, scores, and pattern tags are saved
- `DELETE /api/me/data` removes the account and related rows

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
| `WEB_ORIGIN` | Allowed CORS origin |
| `DAILY_TURN_LIMIT` | Per-user daily answer cap |
| `NEXT_PUBLIC_API_URL` | Browser → API base URL |
