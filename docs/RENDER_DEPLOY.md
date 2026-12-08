# Deploy Vaani API on Render

Netlify hosts the UI. Render hosts the FastAPI API + Postgres.

## 1. Create the API on Render

### Option A — Blueprint (preferred)

1. Open [Render Blueprints](https://dashboard.render.com/blueprints)
2. **New Blueprint Instance**
3. Connect the Git repo that contains this project (`Vaani-tutor`)
4. Render reads `render.yaml` and creates:
   - `vaani-api` (web service)
   - `vaani-db` (Postgres)
5. Add optional secrets in the dashboard if you want a real coach:
   - `ANTHROPIC_API_KEY`
   - `OPENAI_API_KEY`
6. Wait until the service is **Live**
7. Copy the service URL, e.g. `https://vaani-api.onrender.com`

### Option B — Manual web service

1. **New → Web Service**
2. Connect repo, set:
   - Root directory: `apps/api`
   - Runtime: Python 3
   - Build: `pip install -r requirements-prod.txt`
   - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Health check: `/api/health`
3. **New → Postgres** (free), copy **Internal Database URL** into `DATABASE_URL`
4. Set env vars:

| Key | Value |
|---|---|
| `WEB_ORIGIN` | `https://animated-stroopwafel-d111ef.netlify.app,http://localhost:3000` |
| `JWT_SECRET` | long random string |
| `DATABASE_URL` | from Render Postgres |
| `ANTHROPIC_API_KEY` | optional |
| `OPENAI_API_KEY` | optional |

## 2. Point Netlify at the API

1. Netlify site → **Environment variables**
2. Set:

```text
NEXT_PUBLIC_API_URL=https://YOUR-RENDER-SERVICE.onrender.com
```

3. **Trigger deploy** (so the new env is baked into the Next build)

## 3. Verify

```bash
curl https://YOUR-RENDER-SERVICE.onrender.com/api/health
```

Then open https://animated-stroopwafel-d111ef.netlify.app → Register → Practice.

## Notes

- Free Render web services **sleep** after idle time; the first request can take ~30–60s.
- Tables are created automatically on API startup (`init_db`).
- Audio is never stored; only text/scores/patterns.
- Local learning still works with `uvicorn` + `pnpm dev`.
