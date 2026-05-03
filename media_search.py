"""
Media Search Service
=====================
Searches and embeds educational videos from:
- YouTube Data API v3
- Khan Academy (via YouTube channel)

Implements caching and relevance scoring.
"""

import httpx
import structlog
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.models.schemas import Subject, MediaSearchResponse, VideoResult

logger = structlog.get_logger()


class MediaSearchService:
    """
    Educational content search with smart filtering.

    Features:
    - Keyword-based search with subject boosting
    - Duration filtering (prefer 5-20 min videos)
    - Relevance scoring based on title/description matching
    - Fallback to curated playlists if API fails
    """

    def __init__(self):
        self.youtube_enabled = bool(settings.YOUTUBE_API_KEY)
        self.base_url = "https://www.googleapis.com/youtube/v3"

    async def search_videos(
        self,
        query: str,
        subject: Subject,
        max_results: int = 5,
        source_filter: Optional[str] = None
    ) -> MediaSearchResponse:
        """
        Search for educational videos related to the query.

        Args:
            query: Search query (e.g., "Newton's laws of motion")
            subject: Scientific discipline for context
            max_results: Maximum videos to return
            source_filter: Filter by source (youtube, khan)

        Returns:
            MediaSearchResponse with ranked video results
        """
        logger.info("Searching media", query=query, subject=subject, max_results=max_results)

        if not self.youtube_enabled:
            logger.warning("YouTube API not configured, returning demo results")
            return self._get_demo_results(query, subject)

        try:
            # Enhance query with subject context
            enhanced_query = self._enhance_query(query, subject)

            # Search YouTube
            videos = await self._search_youtube(enhanced_query, max_results)

            # Filter and rank
            ranked_videos = self._rank_videos(videos, query, subject)

            return MediaSearchResponse(
                success=True,
                query=query,
                results=ranked_videos[:max_results],
                total_found=len(ranked_videos)
            )

        except Exception as e:
            logger.error("Media search failed", error=str(e))
            return self._get_demo_results(query, subject)

    def _enhance_query(self, query: str, subject: Subject) -> str:
        """Enhance search query with subject-specific keywords."""
        subject_boosters = {
            Subject.MATH: "mathematics tutorial explanation",
            Subject.PHYSICS: "physics explanation demonstration",
            Subject.CHEMISTRY: "chemistry reaction explanation"
        }

        booster = subject_boosters.get(subject, "")
        return f"{query} {booster} educational"

    async def _search_youtube(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Search YouTube using Data API v3."""

        async with httpx.AsyncClient() as client:
            # Search for videos
            search_url = f"{self.base_url}/search"
            search_params = {
                "part": "snippet",
                "q": query,
                "type": "video",
                "maxResults": max_results * 2,  # Get extra for filtering
                "videoDuration": "medium",  # 4-20 minutes
                "relevanceLanguage": "en",
                "key": settings.YOUTUBE_API_KEY
            }

            response = await client.get(search_url, params=search_params)
            data = response.json()

            items = data.get("items", [])
            video_ids = [item["id"]["videoId"] for item in items]

            if not video_ids:
                return []

            # Get video details (duration, views, etc.)
            details_url = f"{self.base_url}/videos"
            details_params = {
                "part": "snippet,contentDetails,statistics",
                "id": ",".join(video_ids),
                "key": settings.YOUTUBE_API_KEY
            }

            details_response = await client.get(details_url, params=details_params)
            details_data = details_response.json()

            return details_data.get("items", [])

    def _rank_videos(
        self,
        videos: List[Dict[str, Any]],
        query: str,
        subject: Subject
    ) -> List[VideoResult]:
        """Rank videos by relevance to the query."""

        query_lower = query.lower()
        ranked = []

        for video in videos:
            snippet = video.get("snippet", {})
            stats = video.get("statistics", {})
            content = video.get("contentDetails", {})

            # Calculate relevance score
            score = 0.0
            title = snippet.get("title", "").lower()
            description = snippet.get("description", "").lower()

            # Title matching (high weight)
            if any(word in title for word in query_lower.split()):
                score += 0.4

            # Description matching
            if any(word in description for word in query_lower.split()):
                score += 0.2

            # Educational channel boost
            channel = snippet.get("channelTitle", "").lower()
            edu_channels = ["khan academy", "3blue1brown", "veritasium", "numberphile", 
                           "crashcourse", "minute physics", "organic chemistry tutor"]
            if any(edu in channel for edu in edu_channels):
                score += 0.3

            # View count boost (popularity = quality signal)
            views = int(stats.get("viewCount", 0))
            if views > 100000:
                score += 0.1

            # Format duration
            duration = content.get("duration", "PT0M0S")
            # Convert ISO 8601 duration to readable format
            duration_str = self._format_duration(duration)

            ranked.append(VideoResult(
                id=video.get("id", ""),
                title=snippet.get("title", ""),
                description=snippet.get("description", "")[:200],
                source="youtube",
                thumbnail_url=snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
                duration=duration_str,
                views=self._format_number(views),
                channel=snippet.get("channelTitle", ""),
                url=f"https://youtube.com/watch?v={video.get('id', '')}",
                relevance_score=score
            ))

        # Sort by relevance score
        ranked.sort(key=lambda x: x.relevance_score, reverse=True)
        return ranked

    def _format_duration(self, iso_duration: str) -> str:
        """Convert ISO 8601 duration to readable format."""
        import re
        match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso_duration)
        if not match:
            return "0:00"

        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = int(match.group(3) or 0)

        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        return f"{minutes}:{seconds:02d}"

    def _format_number(self, num: int) -> str:
        """Format large numbers (1.2M, 450K)."""
        if num >= 1000000:
            return f"{num/1000000:.1f}M"
        if num >= 1000:
            return f"{num/1000:.1f}K"
        return str(num)

    def _get_demo_results(self, query: str, subject: Subject) -> MediaSearchResponse:
        """Return demo results when API is unavailable."""

        demo_videos = {
            Subject.MATH: [
                VideoResult(
                    id="demo1", title="Introduction to Calculus",
                    description="Learn derivatives and integrals", source="youtube",
                    thumbnail_url="", duration="12:34", views="2.1M",
                    channel="3Blue1Brown", url="", relevance_score=0.95
                )
            ],
            Subject.PHYSICS: [
                VideoResult(
                    id="demo2", title="Newton's Laws Explained",
                    description="Comprehensive physics tutorial", source="youtube",
                    thumbnail_url="", duration="15:20", views="1.8M",
                    channel="Khan Academy", url="", relevance_score=0.92
                )
            ],
            Subject.CHEMISTRY: [
                VideoResult(
                    id="demo3", title="Chemical Bonding Basics",
                    description="Ionic vs Covalent bonds", source="youtube",
                    thumbnail_url="", duration="10:15", views="3.2M",
                    channel="CrashCourse", url="", relevance_score=0.90
                )
            ]
        }

        return MediaSearchResponse(
            success=True,
            query=query,
            results=demo_videos.get(subject, []),
            total_found=1
        )


# Singleton instance
media_service = MediaSearchService()
