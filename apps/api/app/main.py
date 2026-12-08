"""FastAPI entrypoint for Vaani."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.db import init_db
from app.routers import auth, drills, me, progress, sessions

logging.basicConfig(level=logging.INFO)
# Avoid logging user speech content anywhere.
logging.getLogger("vaani.coach").setLevel(logging.INFO)

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.9.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# Comma-separated origins, e.g. Netlify URL + localhost for learning.
cors_origins = [origin.strip() for origin in settings.web_origin.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins or ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(me.router)
app.include_router(sessions.router)
app.include_router(sessions.demo_router)
app.include_router(progress.router)
app.include_router(drills.router)


@app.get("/api/health")
def health() -> dict[str, str | bool]:
    from app.services.coach.routing import has_litellm_credentials

    using_litellm = has_litellm_credentials(settings)
    return {
        "status": "ok",
        "service": "vaani-api",
        "coach_model_configured": bool(settings.coach_primary_model or settings.coach_model),
        "litellm_configured": using_litellm,
        "anthropic_configured": bool(settings.anthropic_api_key.strip()),
        "using_mock_coach": not using_litellm,
    }
