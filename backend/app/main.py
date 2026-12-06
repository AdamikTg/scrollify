from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.config import ASSETS_DIR, FRONTEND_DIR, get_settings
from backend.app.database import init_db
from backend.app.routers import admin, auth, diagnostic, feed, gifts, learn, materials, pet, profile


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Scrollify API",
        version="1.0.0",
        lifespan=lifespan,
    )

    from urllib.parse import urlparse

    parsed_webapp = urlparse(settings.webapp_url or "")
    webapp_origin = (
        f"{parsed_webapp.scheme}://{parsed_webapp.netloc}"
        if parsed_webapp.scheme and parsed_webapp.netloc
        else settings.webapp_url
    )
    allowed_origins = [webapp_origin]
    if settings.dev_mode:
        allowed_origins.extend(["http://127.0.0.1:8000", "http://localhost:8000"])

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_origin_regex=r"^https://[a-zA-Z0-9-]+\.github\.io$",
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-Telegram-Init-Data", "X-Dev-User-Id", "X-Timezone-Offset"],
        max_age=86400,
    )
    app.add_middleware(GZipMiddleware, minimum_size=500, compresslevel=6)

    @app.middleware("http")
    async def _security_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' https://telegram.org; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "img-src 'self' data: blob: https:; "
            "media-src 'self' blob:; "
            "connect-src 'self'; "
            "frame-ancestors https://web.telegram.org https://webk.telegram.org https://webz.telegram.org 'self'"
        )
        if settings.dev_mode and request.url.path.startswith(("/assets/", "/static/")):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        elif request.url.path.startswith("/assets/"):
            response.headers["Cache-Control"] = "public, max-age=604800"
        return response

    app.include_router(auth.router)
    app.include_router(diagnostic.router)
    app.include_router(feed.router)
    app.include_router(learn.router)
    app.include_router(materials.router)
    app.include_router(pet.router)
    app.include_router(profile.router)
    app.include_router(admin.router)
    app.include_router(gifts.router)

    @app.get("/api/health")
    async def health() -> dict:
        return {"status": "ok", "service": "scrollify"}

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    FRONTEND_DIR.mkdir(parents=True, exist_ok=True)

    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    async def serve_index():
        index_path = FRONTEND_DIR / "index.html"
        if index_path.exists():
            return FileResponse(index_path)
        return {"service": "scrollify", "status": "frontend_building"}

    return app


app = create_app()
