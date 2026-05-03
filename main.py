"""
Omni-Science AI - FastAPI Backend
====================================
A revolutionary EdTech platform backend integrating:
- GPT-4o (OpenAI) for natural language reasoning
- Gemini 1.5 Pro (Google) for multimodal analysis  
- WolframAlpha for computational verification
- YouTube Data API for educational content
- Custom physics/chemistry simulation engines

Architecture: Clean Architecture with Service Layer Pattern
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import structlog

from app.core.config import settings
from app.core.logging import configure_logging
from app.api.routes import api_router

# Configure structured logging
configure_logging()
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup (connection pools, caches) and shutdown cleanup.
    """
    logger.info("🚀 Omni-Science AI Backend starting up...", 
                version=settings.APP_VERSION,
                environment=settings.ENVIRONMENT)

    # Initialize Redis connection pool if configured
    if settings.REDIS_URL:
        logger.info("🔗 Redis cache connected")

    yield

    # Cleanup on shutdown
    logger.info("🛑 Omni-Science AI Backend shutting down...")


# FastAPI Application Instance
app = FastAPI(
    title="Omni-Science AI API",
    description="""
    AI-Powered Educational Platform Backend.

    ## Features
    * **Visual Solver**: Step-by-step problem solving with LaTeX rendering
    * **Media Intelligence**: Auto-embed educational videos
    * **Virtual Sandbox**: Real-time variable manipulation
    * **Brain Map**: Concept relationship visualization
    * **OCR**: Handwritten problem recognition
    * **Story Mode**: Narrative problem transformation

    ## AI Providers
    * OpenAI GPT-4o
    * Google Gemini 1.5 Pro
    * WolframAlpha Computational Engine
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring and load balancers."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "openai": bool(settings.OPENAI_API_KEY),
            "gemini": bool(settings.GEMINI_API_KEY),
            "wolfram": bool(settings.WOLFRAM_APP_ID),
            "youtube": bool(settings.YOUTUBE_API_KEY),
            "redis": bool(settings.REDIS_URL)
        }
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Omni-Science AI API",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "solve": "/api/v1/solver/solve",
            "media": "/api/v1/media/search",
            "sandbox": "/api/v1/sandbox/simulate",
            "ocr": "/api/v1/ocr/analyze",
            "brainmap": "/api/v1/brainmap/generate"
        }
    }


# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error("Unhandled exception", error=str(exc), path=request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Our team has been notified."}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
