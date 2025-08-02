"""Main FastAPI application for the Songs Inventory Management System."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes import songs
from app.config import get_api_settings, get_logging_settings
from app.database.connection import get_db_session, initialize_database, cleanup_database

# Configure logging
logging_settings = get_logging_settings()
logging.basicConfig(
    level=getattr(logging, logging_settings.level),
    format=logging_settings.format
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Songs Inventory API...")
    try:
        await initialize_database()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Songs Inventory API...")
    cleanup_database()


# Create FastAPI application
api_settings = get_api_settings()
app = FastAPI(
    title=api_settings.title,
    version=api_settings.version,
    description=api_settings.description,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "detail": str(exc) if api_settings.debug else "An unexpected error occurred"
        }
    )


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Songs Inventory API",
        "version": api_settings.version
    }


# Database health check
@app.get("/health/db", tags=["Health"])
async def database_health_check() -> dict:
    """Database health check endpoint."""
    try:
        async for session in get_db_session():
            from sqlalchemy import text
            result = await session.execute(text("SELECT 1"))
            await session.commit()
            
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed"
        )


# Include API routes
app.include_router(songs.router, prefix="/api/v1", tags=["Songs"])


# Root endpoint
@app.get("/", tags=["Root"])
async def root() -> dict:
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Songs Inventory Management API",
        "version": api_settings.version,
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=api_settings.host,
        port=api_settings.port,
        reload=api_settings.reload,
        log_level=logging_settings.level.lower()
    ) 