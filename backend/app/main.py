from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.api.routes import auth, sites, security
from app.api.routes.auth import limiter

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup: verify DB connectivity, optionally auto-start simulator (demo mode).
    yield
    # On shutdown: stop simulator / close background workers.


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered Telecom Network Intelligence & Cybersecurity Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(sites.router)
app.include_router(security.router)
# Additional routers follow the same pattern:
# app.include_router(cells.router); app.include_router(kpis.router)
# app.include_router(traffic.router); app.include_router(alerts.router)
# app.include_router(incidents.router); app.include_router(ai.router)
# app.include_router(predictions.router); app.include_router(reports.router)
# app.include_router(users.router); app.include_router(simulator.router)


@app.get("/api/health", tags=["system"])
async def health():
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.ENV}


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error. Please try again later."},
    )
