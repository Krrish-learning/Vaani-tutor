# Vaani learning log

## LiteLLM multi-provider routing

**What we built**

- `LiteLLMCoachProvider` behind the existing `CoachProvider` interface
- Env-driven primary + fallback model list via LiteLLM `Router`
- Retries, timeout, cooldown, and automatic failover on provider failures
- Mock coach still used when no provider API keys are set

**Key concepts**

- Router groups (`vaani-primary` / `vaani-fallback-*`) separate logical routing from provider model ids
- Fallbacks reuse the same messages, so conversation context survives model switches
- API keys stay server-side in env vars only

**What could go wrong**

- Fallback models without matching API keys are skipped at startup
- If every provider fails, the API returns `coach_unavailable` (503)

## Phase 1 — Foundations

**What we built**

- Monorepo with `apps/web` (Next.js) and `apps/api` (FastAPI)
- Env template, gitignore, Cursor project rules, Docker Compose
- API `GET /api/health` and web shell
- First pytest for the health contract

**Key concepts**

- Monorepo: one repo, two runnable apps
- Env config: secrets stay out of source
- CORS: API trusts only the web origin
- Health checks prove the process is alive
- Strict TypeScript / Pydantic catch mistakes early

**What could go wrong**

- Web cannot reach API if uvicorn is down
- Docker Desktop missing blocks `compose up`
- Windows `python` alias confusion — use `py -3`

## Phase 2 — Design system and static UI

**What we built**

- Design tokens (light/dark), fonts (Bricolage + Hind)
- Orb, ChatLog, FeedbackCard, ScoreBars, ScenarioPicker, PatternList
- Landing, Practice, Progress, Login/Register screens

**Key concepts**

- Tokens as CSS variables keep light/dark consistent
- One memorable element (orb); everything else stays quiet
- Layered feedback: one top fix first, details on request

**What could go wrong**

- Ignoring `prefers-reduced-motion` makes the orb distracting
- Low contrast in dark mode if tokens drift from the brief

## Phase 3 — Coach backend

**What we built**

- `CoachProvider` interface with Anthropic + mock implementations
- Versioned prompt, JSON parser with one repair retry
- `/api/turns/demo` and authenticated session turns
- Pydantic `CoachFeedback` contract

**Key concepts**

- Structured JSON output keeps the UI from breaking
- API key never leaves the server
- Mock coach enables local practice without a key

**What could go wrong**

- Model returns markdown/fences → parser must strip them
- Empty/short answers need clear validation errors

## Phase 4 — Connect UI to coach

**What we built**

- Typed API client + Zustand practice store
- State machine: idle → listening → thinking → speaking → error
- Typing flow end-to-end on `/practice`

**Key concepts**

- Client state machine makes UX calm and predictable
- Errors must say what happened and what to do next

**What could go wrong**

- Expired JWT → user must log in again
- Sending while `thinking` can double-submit (button disabled)

## Phase 5 — Voice

**What we built**

- Browser STT/TTS behind interfaces (`stt.ts`, `tts.ts`)
- Live partial transcript, voice replies toggle, hear-and-repeat
- Fallback copy when recognition is unsupported

**Key concepts**

- Interfaces let Whisper/Deepgram replace Web Speech later
- Audio is processed in-browser and never uploaded

**What could go wrong**

- Chrome permissions / insecure context block the mic
- `en-IN` voice may be missing — falls back to other English voices

## Phase 6 — Accounts and database

**What we built**

- Users, sessions, turns models + Alembic migration
- Register/login JWT auth, bcrypt passwords
- Sessions and turns persisted

**Key concepts**

- JWT proves identity without storing server sessions
- Cascade deletes keep user data removable

**What could go wrong**

- Weak `JWT_SECRET` in production
- SQLite locking under heavy parallel writes (fine for local)

## Phase 7 — Pattern memory and progress

**What we built**

- PatternStat tracking fed into the coach prompt
- `/api/progress` with score trends, top patterns, streak
- Progress UI with chart + trend arrows

**Key concepts**

- Long-term habits need aggregation, not just last-turn tips
- Streaks reward consistency, not perfection

**What could go wrong**

- Sparse data makes trends look noisy early on

## Phase 8 — Drills, scenarios, Hinglish

**What we built**

- Custom scenarios, drill generate/complete APIs
- Progress “Practice this pattern” → drill → Practice screen
- Mock + prompt rules for Hinglish → natural English `better`

**Key concepts**

- Drills close the loop from insight → deliberate practice
- Hinglish is treated as intent, not failure

**What could go wrong**

- Generating a drill before any patterns exist

## Phase 9 — Polish and hardening

**What we built**

- Turn rate limit + daily turn cap
- Delete-my-data, privacy copy, empty/error states
- Tests for scoring, parser, auth/turn contract
- README updated for full local run

**Key concepts**

- Cost control protects both the user and the API bill
- Privacy: text only, deletable on request

**What could go wrong**

- Rate limits feel strict during rapid testing — raise via env if needed
