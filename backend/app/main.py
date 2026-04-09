"""
FastAPI main application
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import engine, Base
from .tasks import start_scheduler, shutdown_scheduler

# Import all models to ensure they are registered
from .models import *

# Import API routers
from .api import auth, papers, topics, collections, reports, users, admin

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting up application...")

    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database tables created/verified")

    # Start scheduler
    try:
        await start_scheduler()
        logger.info("Task scheduler started")
    except Exception as e:
        logger.warning(f"Failed to start scheduler: {e}")

    yield

    # Shutdown
    logger.info("Shutting down application...")

    # Stop scheduler
    try:
        await shutdown_scheduler()
        logger.info("Task scheduler stopped")
    except Exception as e:
        logger.warning(f"Error stopping scheduler: {e}")

    await engine.dispose()


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""

    app = FastAPI(
        title="Everyday Paper",
        description="自动化论文研究助手系统 - Automated Paper Research Assistant System",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routers
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
    app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
    app.include_router(topics.router, prefix="/api/v1/topics", tags=["Topics"])
    app.include_router(papers.router, prefix="/api/v1/papers", tags=["Papers"])
    app.include_router(collections.router, prefix="/api/v1/collections", tags=["Collections"])
    app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])
    app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {"status": "healthy", "service": "everyday-paper"}

    @app.get("/api/v1/health")
    async def api_health_check():
        """API health check endpoint"""
        return {
            "status": "healthy",
            "service": "everyday-paper-api",
            "version": "1.0.0",
            "claude_cli": "configured"
        }

    return app


# Create app instance
app = create_app()

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)