from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.core.init_db import init_db
from app.api.auth import router as auth_router
from app.api.dashboard import router as dashboard_router
from app.api.projects import router as projects_router
from app.api.reports import router as reports_router
from app.api.calculator import router as calculator_router
from app.api.settings import router as settings_router
from app.api.media import router as media_router

# Rate limiter global
limiter = Limiter(key_func=get_remote_address)

# Initialisation de la base de données au démarrage
Base.metadata.create_all(bind=engine)
_init_session = SessionLocal()
try:
    init_db(_init_session)
finally:
    _init_session.close()

app = FastAPI(
    title="Éclairage Public - Safi",
    description="Application de gestion technique, dimensionnement LED et rapports de chantier pour la ville de Safi",
    version="1.0.0",
    docs_url="/api/docs" if not settings.is_production else None,
    redoc_url=None
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Route publique de santé
@app.get("/api/health", tags=["Système"])
def health_check():
    return {
        "status": "healthy",
        "service": "Eclairage Public - Safi Backend",
        "environment": settings.ENVIRONMENT
    }

# Inclusion des routeurs protégés
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(dashboard_router, prefix=settings.API_V1_STR)
app.include_router(projects_router, prefix=settings.API_V1_STR)
app.include_router(reports_router, prefix=settings.API_V1_STR)
app.include_router(calculator_router, prefix=settings.API_V1_STR)
app.include_router(settings_router, prefix=settings.API_V1_STR)
app.include_router(media_router, prefix=settings.API_V1_STR)
