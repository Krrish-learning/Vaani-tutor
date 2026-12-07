# Vaani architecture

## Big picture

```
Browser (Next.js :3000)
  mic -> STT (Web Speech) -> text
  text + scenario -> POST /api/sessions/{id}/turns
                              |
                              FastAPI
                              |-- JWT auth
                              |-- rate limit + daily cap
                              |-- load PatternStat
                              |-- CoachProvider (LiteLLM Router or mock)
                              |-- validate JSON (Pydantic, repair once)
                              |-- save Turn + update patterns
  <---- CoachFeedback JSON ----|
  FeedbackCard + optional TTS
```

## Why this split?

- Browser owns mic/speakers and never sees `ANTHROPIC_API_KEY`
- API owns secrets, persistence, and coach validation
- Audio is never uploaded or stored

## Key modules

| Area | Location |
|---|---|
| Coach prompt | `apps/api/app/services/coach/prompts.py` |
| Coach providers | `apps/api/app/services/coach/provider.py`, `litellm_provider.py` |
| LiteLLM routing | `apps/api/app/services/coach/routing.py` |
| JSON parse/repair | `apps/api/app/services/coach/parser.py` |
| Pattern memory | `apps/api/app/services/patterns.py` |
| STT / TTS interfaces | `apps/web/src/lib/stt.ts`, `tts.ts` |
| Practice state | `apps/web/src/store/practiceStore.ts` |
