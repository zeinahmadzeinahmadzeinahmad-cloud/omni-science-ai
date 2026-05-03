"""
API Routes
==========
Main API router aggregating all endpoint modules.
"""

from fastapi import APIRouter
from app.api import solver, media, sandbox, ocr, brainmap

api_router = APIRouter()

# Include all sub-routers
api_router.include_router(solver.router, prefix="/solver", tags=["Solver"])
api_router.include_router(media.router, prefix="/media", tags=["Media"])
api_router.include_router(sandbox.router, prefix="/sandbox", tags=["Sandbox"])
api_router.include_router(ocr.router, prefix="/ocr", tags=["OCR"])
api_router.include_router(brainmap.router, prefix="/brainmap", tags=["Brain Map"])
