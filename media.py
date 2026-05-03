"""
Media API
==========
Educational video search and recommendation endpoints.

GET /api/v1/media/search?query=...&subject=...
- Searches YouTube and Khan Academy
- Returns ranked video results
"""

from fastapi import APIRouter, Query, HTTPException
from typing import Optional
import structlog

from app.models.schemas import Subject, MediaSearchRequest, MediaSearchResponse
from app.services.media_search import media_service

logger = structlog.get_logger()
router = APIRouter()


@router.get("/search", response_model=MediaSearchResponse)
async def search_media(
    query: str = Query(..., min_length=1, description="Search query"),
    subject: Subject = Query(..., description="Scientific discipline"),
    max_results: int = Query(5, ge=1, le=10, description="Maximum results"),
    source: Optional[str] = Query(None, description="Filter by source")
):
    """
    Search for educational videos related to a topic.

    Searches YouTube Data API and returns ranked results based on:
    - Title/description relevance
    - Educational channel priority
    - View count (quality signal)
    - Duration appropriateness

    Returns videos from channels like Khan Academy, 3Blue1Brown, etc.
    """
    try:
        request = MediaSearchRequest(
            query=query,
            subject=subject,
            max_results=max_results,
            source_filter=source
        )

        result = await media_service.search_videos(
            query=request.query,
            subject=request.subject,
            max_results=request.max_results,
            source_filter=request.source_filter
        )

        return result

    except Exception as e:
        logger.error("Media search error", error=str(e))
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/trending")
async def get_trending(subject: Subject):
    """Get trending educational videos for a subject."""
    trending_queries = {
        Subject.MATH: "calculus derivatives tutorial",
        Subject.PHYSICS: "quantum mechanics explained",
        Subject.CHEMISTRY: "organic chemistry reactions"
    }

    query = trending_queries.get(subject, "science tutorial")
    return await media_service.search_videos(query, subject, max_results=3)
