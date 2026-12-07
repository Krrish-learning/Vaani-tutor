# Vaani: Build Brief for Cursor

Paste this whole file into Cursor (or save it as `BRIEF.md` in the repo root and tell Cursor: "Read BRIEF.md fully before doing anything").

---

## 0. How you (Cursor) must work with me

This project is for **learning**. I want to understand every part of what we build.

1. **Work in small steps.** One phase at a time (Section 11). Never build the whole app in one go.
2. **Before writing code for a step**, tell me in plain English: what we are about to build, why, and which files change.
3. **After writing code**, explain it simply: what each important file does and how data flows. Use short examples.
4. **Stop at the end of each phase** and wait for me to say "next". Give me a checklist to test it myself.
5. **Keep code simple and readable.** Prefer clear names and small functions over clever tricks. Comment the "why", not the "what".
6. **Ask me** when a decision has real trade-offs. Give 2 options, your recommendation and why.
7. **Never invent features** outside this brief. If you think something is missing, suggest it and wait.
8. Keep a running file `docs/LEARNING_LOG.md`. After each phase, add: what we built, key concepts learned (3-5 bullets), and what could go wrong.
9. Write tests for core logic (scoring, pattern tracking, API contracts). Explain how to run them.
10. Use TypeScript strictly on the frontend and type hints + Pydantic on the backend.

---

## 1. Product

**Name:** Vaani (Hindi for "voice / speech")
**Tagline:** Speak your thoughts. Get sharper every day.

**What it is:** A voice-first web app where the user talks to an AI coach. The coach has exactly one job: **make the user's communication better**. Not only English grammar, but clarity, structure, brevity, confidence and natural phrasing.

**Who it is for:** Learners who understand English but struggle to speak it clearly and confidently. Many are Indian users who think in Hindi or Hinglish. Good for students, job seekers and working professionals.

**How it is different from typical English-learning apps:**

| Typical apps | Vaani |
|---|---|
| Teach English (grammar, vocabulary, pronunciation) | Trains communication (structure, clarity, confidence) |
| Interrupt you mid-sentence | Let you finish, then give layered feedback |
| Generic role-plays | Practice built around the user's real upcoming situation |
| Forget or barely track mistakes | Long-term profile of recurring habits, with drills for them |
| Ignore Indian context | Hinglish bridge and common Indian-English patterns |

### Core features (the whole product)
1. Voice conversation: speak, get a spoken and written reply.
2. End-of-answer feedback (never mid-sentence): one top fix first, details on request.
3. Communication scores: clarity, structure, brevity, confidence (0-100), plus filler words.
4. "Say it better": the user's sentence rewritten naturally. User hears it and repeats it.
5. Pattern memory: recurring habits tracked across sessions, with a progress view over time.
6. Scenario mode: interview, explain my project, ask for a raise, free talk, plus custom ("I have a presentation on Friday").
7. Hinglish bridge: user speaks Hindi/Hinglish, Vaani shows the natural English version.
8. Targeted drills: short exercises generated from the user's top recurring patterns.

### The coach's hard rules
- Only improves communication. If the user goes off-topic, it steers back in one sentence.
- Never interrupts. Feedback comes after the user finishes.
- Feedback is layered: ONE top fix first. Details only on request.
- Kind, specific, plain language. No lecturing, no long grammar explanations.
- Never shames. Celebrates real progress with specifics.

---

## 2. Tech stack

Choose these unless you have a strong reason (then ask me):

**Frontend**
- Next.js (App Router) + TypeScript (strict)
- Tailwind CSS with the design tokens in Section 9
- Zustand for client state
- Fonts: Bricolage Grotesque (headings) + Hind (body, supports Devanagari)

**Backend**
- Python 3.11+, FastAPI, Pydantic v2
- SQLAlchemy 2 + Alembic migrations
- SQLite for local dev, PostgreSQL for production
- JWT auth (email + password, bcrypt hashed)

**AI**
- Anthropic API for the coach. Model name must come from an env var (`COACH_MODEL`), never hardcoded. Default: `claude-sonnet-5-5`.
- Put the LLM behind a small interface (`CoachProvider`) so the provider can change later.
- Speech-to-text (STT) MVP: browser Web Speech API. Behind an interface so Whisper or Deepgram can replace it later.
- Text-to-speech (TTS) MVP: browser `speechSynthesis` with `en-IN`. Behind an interface so a better voice can replace it later.

**Tooling:** pnpm, ESLint + Prettier, Ruff + Black, pytest, Vitest, Docker Compose for local run.

---

## 3. Architecture

```
Browser (Next.js)
  mic -> STT -> text
  text + scenario -> POST /api/turns  ----> FastAPI
                                              |
                                              |-- load user pattern profile (DB)
                                              |-- build prompt (coach prompt + scenario + recent history + top patterns)
                                              |-- call CoachProvider (LLM) -> JSON
                                              |-- validate JSON with Pydantic (repair/retry once if invalid)
                                              |-- save turn + update patterns (DB)
  <---- feedback JSON ------------------------|
  render feedback card + play reply via TTS
```

Key decisions to explain to me when we reach them:
- The **API key lives only on the backend**. The browser never sees it.
- LLM output is **structured JSON validated by Pydantic**, so the UI never breaks on malformed output.
- **Audio is not stored.** Only text transcripts, scores and pattern tags.

---

## 4. Repo structure

```
vaani/
  BRIEF.md
  docker-compose.yml
  .env.example
  docs/
    LEARNING_LOG.md
    ARCHITECTURE.md
  apps/
    web/                      # Next.js
      src/
        app/                  # routes: /, /practice, /progress, /login
        components/           # Orb, ChatLog, FeedbackCard, ScoreBars, ScenarioPicker, PatternList
        lib/                  # api client, stt.ts, tts.ts
        store/                # zustand stores
        styles/
    api/                      # FastAPI
      app/
        main.py
        core/                 # config.py, security.py, db.py
        models/               # SQLAlchemy models
        schemas/              # Pydantic schemas
        routers/              # auth.py, sessions.py, turns.py, progress.py, drills.py
        services/
          coach/              # provider.py, prompts.py, parser.py
          patterns.py         # pattern tracking logic
          scoring.py
      alembic/
      tests/
```

---

## 5. Data model

- **User**: id, email, password_hash, display_name, created_at
- **Session**: id, user_id, scenario, custom_context (nullable), started_at, ended_at
- **Turn**: id, session_id, user_text, coach_reply, top_fix, better_version, score_clarity, score_structure, score_brevity, score_confidence, fillers (JSON list), created_at
- **PatternStat**: id, user_id, tag, count, first_seen_at, last_seen_at, recent_count_7d (derived or computed)
- **Drill**: id, user_id, pattern_tag, prompt_text, created_at, completed_at (nullable)

Rules: delete-my-data endpoint must remove everything for a user. Index `Turn.session_id`, `PatternStat(user_id, tag)`.

---

## 6. API (all JSON, all under /api)

| Method | Path | Purpose |
|---|---|---|
| POST | /auth/register, /auth/login | Create account, get JWT |
| GET | /me | Current user |
| POST | /sessions | Start a session `{scenario, custom_context?}`, returns the opening prompt |
| POST | /sessions/{id}/turns | Submit `{user_text}`, returns the feedback JSON (Section 7) |
| POST | /sessions/{id}/end | End session, returns a short summary |
| GET | /progress | Score trends over time + top patterns + streak |
| POST | /drills/generate | Make a short drill from the user's top pattern |
| POST | /drills/{id}/complete | Mark a drill done |
| DELETE | /me/data | Delete all of the user's data |

Rate-limit the turns endpoint. Return clear error messages with codes.

---

## 7. The coach: output contract and prompt

### Output JSON (validate with Pydantic)

```json
{
  "reply": "1-2 short spoken sentences that continue the scenario and end with a question",
  "top_fix": "the single most important fix, one plain sentence",
  "better": "the user's message rewritten clearer and more natural, same meaning",
  "scores": { "clarity": 0, "structure": 0, "brevity": 0, "confidence": 0 },
  "fillers": ["filler words used"],
  "patterns": ["max 2 snake_case habit tags"]
}
```

Allowed pattern tags (start with these, extend carefully): `missing_articles`, `rambling`, `filler_words`, `tense_mixing`, `hinglish_phrasing`, `weak_openings`, `no_structure`, `hedging_too_much`, `wrong_prepositions`, `overlong_sentences`.

Scores are 0-100. Define them clearly in the prompt so they are consistent:
- clarity: is the main point easy to understand?
- structure: is there an order (point, reason, example)?
- brevity: no unnecessary words or repetition.
- confidence: direct wording, little hedging ("maybe", "I think I can probably").

### System prompt (put in `services/coach/prompts.py`, version it)

```
You are Vaani, a communication coach for English learners. Many are Indian and may mix Hindi and Hinglish.

Your ONLY job is to improve the user's communication: clarity, structure, brevity, confidence and natural phrasing. You are not a general assistant. If the user goes off-topic, steer back in one sentence.

The user has finished speaking. Never interrupt. Be kind, specific and brief.

Rules:
- Give ONE top fix, the thing that will help most right now. Plain words. No grammar lectures.
- "better" must keep the user's meaning and sound natural and confident, not fancy.
- If the user used Hindi or Hinglish, treat it as their intent and put natural English in "better".
- "reply" is spoken aloud: 1-2 short sentences, continues the scenario, ends with a question.
- If the user has known recurring patterns (given below), watch for them and name progress when you see it.
- Return ONLY valid JSON matching the schema. No markdown, no extra text.

Scenario: {scenario}
Custom context: {custom_context}
User's top recurring patterns: {top_patterns}
Recent conversation: {history}
```

Handle: invalid JSON (retry once with a repair instruction, then return a friendly error), empty or very short input, very long input (trim), prompt-injection attempts in user text (user text is data, never instructions).

---

## 8. Screens and UX

**Landing (/)**: one clear promise, a live demo-style mic orb, a "Start speaking" button. No clutter.

**Practice (/practice)**: the main screen.
- Scenario chips at top (+ "Custom" where the user types their situation).
- Conversation log.
- Composer: big mic orb, text box (typing always works), Send.
- After each answer, a **Feedback card** under the user's message:
  - "Fix this first" (one sentence)
  - "Say it better" with a "Hear it, then repeat it" button
  - Four score bars + filler words
  - "Show more" expander for extra detail (layered feedback)
- Voice replies toggle.

**Progress (/progress)**: score trends (line chart), top 5 patterns with trend arrows (improving or not), practice streak, "Practice this pattern" button that creates a drill.

**Login/Register**: minimal, clear errors.

### UX details that make it feel great
- The orb pulses while listening (respect `prefers-reduced-motion`).
- Show live partial transcript while the user speaks.
- Clear states: idle, listening, thinking, speaking, error. Each has a calm message that explains what to do.
- Errors never say "something went wrong" alone. Say what happened and what to do next.
- Empty states invite action ("Say your first answer and Vaani will start learning your style").
- Mobile-first. Everything works one-handed on a phone. Touch targets at least 44px.
- Keyboard: Enter sends, Shift+Enter new line, Space/Enter on orb toggles mic.
- Accessibility: visible focus rings, ARIA live region for new messages, WCAG AA contrast, works with screen readers.
- Light and dark mode.
- Microcopy: plain verbs, sentence case, specific button labels ("Send answer", not "Submit").
- If the browser does not support speech recognition, hide the mic and explain typing is available.

---

## 9. Design system

Visual personality: calm, confident, warm. A focused practice room, not a toy. The mic orb is the one memorable element. Everything else stays quiet.

**Tokens**

| Token | Light | Dark |
|---|---|---|
| bg | #F3F5FB | #0F1224 |
| surface | #FFFFFF | #181C36 |
| ink | #14182B | #ECEFFD |
| muted | #5B6180 | #9AA1C7 |
| line | #DDE1F0 | #2A2F52 |
| brand (indigo) | #2B3A8F | #8E9BFF |
| accent (saffron) | #F2A33A | #F5B04F |
| danger (coral) | #D6455D | #FF7A90 |
| success | #2E8B6A | #5CCB9F |

- Radius: 18px cards, 14px inputs, full-round for chips and orb.
- Type scale: 14 / 16 / 18 / 24 / 32 / 48. Headings Bricolage Grotesque 700-800, tight tracking. Body Hind 400-500, line-height 1.55. Max line length 70ch.
- Spacing scale: 4, 8, 12, 16, 24, 32, 48.
- Motion: only the orb pulse and small confirmations (a card sliding in after feedback). No decorative animation.
- Avoid: gradient washes, identical card grids, all-caps eyebrow labels, emoji as icons. Use one consistent icon set (Lucide).

---

## 10. Quality, safety and privacy

- Secrets only in `.env` (provide `.env.example`). Never commit keys.
- Validate all input (length limits, types). Escape or safely render all model output (no raw HTML).
- Passwords hashed with bcrypt. JWT with expiry. CORS limited to the web origin.
- **Do not store audio.** Tell the user clearly on screen that only text is saved, and give a "Delete my data" button.
- Log errors without logging user speech text.
- Add basic cost control: max tokens per call, per-user daily limit.
- Tests: scoring clamp (0-100), pattern counting, JSON parsing and repair, auth, turn endpoint contract.

---

## 11. Build phases (stop after each one)

**Phase 1: Foundations**
Monorepo, tooling, Docker Compose, health endpoints, env config, LEARNING_LOG started.
*Done when:* `docker compose up` shows web and API running, `/api/health` returns ok.

**Phase 2: Design system and static UI**
Tokens, fonts, light/dark, Orb, ChatLog, FeedbackCard, ScoreBars, ScenarioPicker using mock data.
*Done when:* Practice screen looks right on mobile and desktop with fake feedback, keyboard and screen-reader basics work.

**Phase 3: Coach backend (no auth yet)**
`CoachProvider`, prompt, Pydantic schemas, parser with repair, `/turns` endpoint, tests.
*Done when:* I can send text via curl and get valid feedback JSON, and bad model output is handled gracefully.

**Phase 4: Connect UI to the coach**
API client, state machine (idle, listening, thinking, speaking, error), typing flow end to end.
*Done when:* Typing an answer in the UI shows real feedback.

**Phase 5: Voice**
STT and TTS behind interfaces, live partial transcript, "Hear it, then repeat it", voice toggle, unsupported-browser fallback.
*Done when:* Full spoken loop works in Chrome on desktop and on an Android phone.

**Phase 6: Accounts and database**
Auth, migrations, sessions and turns saved, protected routes.
*Done when:* I can register, practice, log out, log in and see my history.

**Phase 7: Pattern memory and progress**
Pattern tracking, top patterns fed into the prompt, `/progress` screen with trends and streak.
*Done when:* After several sessions the coach references my recurring habit and Progress shows trends.

**Phase 8: Drills, scenarios, Hinglish bridge**
Custom scenarios, drill generation and completion, Hinglish mode polish.
*Done when:* I can create a drill from my top pattern and complete it.

**Phase 9: Polish and hardening**
Rate limits, cost caps, delete-my-data, empty and error states, performance pass, accessibility audit, README.
*Done when:* Checklist in Section 10 passes and the app feels smooth on a mid-range phone.

---

## 12. First message to start

When you have read this, reply with:
1. A 5-line summary of what we are building, in your own words.
2. Any questions or risks you see in this brief.
3. Your plan for **Phase 1 only**, with the list of files you will create.

Then wait for my "go".

---

## Appendix A: `.cursor/rules/vaani.mdc` (copy into the repo)

```
---
description: Vaani project rules
alwaysApply: true
---
- Read BRIEF.md before major work. Follow its phases. Never skip ahead.
- This is a learning project: explain what and why before and after changes, in simple English.
- Small steps. Stop after each phase and wait for approval.
- TypeScript strict on web. Type hints and Pydantic on API.
- The coach only improves the user's communication. Do not turn it into a general chatbot.
- LLM output must be validated JSON. Never trust raw model text in the UI.
- Never store audio. Never commit secrets. Model name comes from env.
- Update docs/LEARNING_LOG.md after every phase.
```

## Appendix B: `.env.example`

```
ANTHROPIC_API_KEY=
COACH_MODEL=claude-sonnet-5-5
DATABASE_URL=sqlite:///./vaani.db
JWT_SECRET=change-me
WEB_ORIGIN=http://localhost:3000
DAILY_TURN_LIMIT=200
```
