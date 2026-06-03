"""FastAPI application factory."""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.db.database import engine
from app.db.base import Base
from app.routes import auth, novels, words, vocabulary, review  # , chapter_stats
from app.utils.exceptions import APIException

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for APK download
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app.mount("/static", StaticFiles(directory=backend_dir), name="static")


# Exception handler
@app.exception_handler(APIException)
async def api_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


# Include routers
app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(novels.router, prefix=settings.API_V1_PREFIX)
app.include_router(words.router, prefix=settings.API_V1_PREFIX)
app.include_router(vocabulary.router, prefix=settings.API_V1_PREFIX)
app.include_router(review.router, prefix=settings.API_V1_PREFIX)
# app.include_router(chapter_stats.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "app": settings.APP_NAME,
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/version.json")
async def get_version():
    """Version check endpoint for Capacitor auto-update."""
    return {
        "version": "0.1.0",
        "downloadUrl": "http://192.168.100.102:8000/static/app-debug.apk",
        "releaseNotes": "春日森林主题，修复网络错误问题"
    }
