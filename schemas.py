"""
Pydantic Models
================
Request/response schemas for API validation and documentation.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
from enum import Enum


class Subject(str, Enum):
    """Scientific disciplines supported by the platform."""
    MATH = "math"
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"


class ProblemType(str, Enum):
    """Types of problems that can be submitted."""
    TEXT = "text"
    IMAGE = "image"
    VOICE = "voice"


# ============== Solver Models ==============

class SolveRequest(BaseModel):
    """Request model for problem solving."""
    problem: str = Field(..., min_length=1, max_length=10000, description="The problem text or LaTeX")
    subject: Subject = Field(default=Subject.MATH, description="Scientific discipline")
    problem_type: ProblemType = Field(default=ProblemType.TEXT, description="Input type")
    image_data: Optional[str] = Field(None, description="Base64 encoded image for OCR")
    difficulty: Optional[str] = Field("auto", description="Difficulty level: easy, medium, hard, auto")
    include_graph: bool = Field(True, description="Generate interactive graph")
    include_sandbox: bool = Field(True, description="Include sandbox variables")
    story_mode: bool = Field(False, description="Transform into narrative")

    model_config = {
        "json_schema_extra": {
            "example": {
                "problem": "Solve the differential equation dy/dx = 2x with y(0) = 1",
                "subject": "math",
                "problem_type": "text",
                "difficulty": "medium",
                "include_graph": True,
                "story_mode": False
            }
        }
    }


class SolutionStep(BaseModel):
    """Individual step in a solution."""
    step_number: int
    title: str
    summary: str
    content: str
    formula: Optional[str] = Field(None, description="LaTeX formula for this step")
    why: Optional[str] = Field(None, description="Explanation of why this step works")
    insight: Optional[str] = Field(None, description="Key insight or tip")


class SolveResponse(BaseModel):
    """Response model for solved problems."""
    success: bool
    subject: Subject
    problem: str
    steps: List[SolutionStep]
    final_answer: str
    formula: Optional[str] = Field(None, description="Final answer in LaTeX")
    graph_data: Optional[List[Dict[str, Any]]] = Field(None, description="Plotly trace data")
    sandbox_variables: Optional[Dict[str, Any]] = Field(None, description="Sandbox variable definitions")
    confidence: float = Field(0.0, ge=0, le=1, description="AI confidence score")
    processing_time_ms: int
    model_used: str


# ============== Media Models ==============

class MediaSearchRequest(BaseModel):
    """Request for educational video search."""
    query: str = Field(..., min_length=1, description="Search query")
    subject: Subject
    max_results: int = Field(5, ge=1, le=10)
    source: Optional[str] = Field(None, description="Filter by source: youtube, khan")


class VideoResult(BaseModel):
    """Individual video result."""
    id: str
    title: str
    description: str
    source: str  # "youtube" or "khan_academy"
    thumbnail_url: str
    duration: Optional[str] = None
    views: Optional[str] = None
    channel: Optional[str] = None
    url: str
    relevance_score: float


class MediaSearchResponse(BaseModel):
    """Response for media search."""
    success: bool
    query: str
    results: List[VideoResult]
    total_found: int


# ============== Sandbox Models ==============

class SandboxSimulationRequest(BaseModel):
    """Request for sandbox simulation."""
    subject: Subject
    variables: Dict[str, float]
    simulation_type: Optional[str] = Field("default", description="Type of simulation")


class SandboxSimulationResponse(BaseModel):
    """Response with simulation data."""
    success: bool
    subject: Subject
    variables: Dict[str, Any]
    graph_data: List[Dict[str, Any]]
    insights: List[str]


# ============== OCR Models ==============

class OCRRequest(BaseModel):
    """Request for OCR image analysis."""
    image_data: str = Field(..., description="Base64 encoded image")
    subject_hint: Optional[Subject] = None


class OCRResponse(BaseModel):
    """Response with extracted text and analysis."""
    success: bool
    extracted_text: str
    detected_subject: Optional[Subject] = None
    confidence: float
    formulas_detected: List[str] = []


# ============== Brain Map Models ==============

class BrainMapRequest(BaseModel):
    """Request for concept map generation."""
    topic: str = Field(..., min_length=1)
    subject: Subject
    depth: int = Field(2, ge=1, le=3, description="Depth of concept tree")


class ConceptNode(BaseModel):
    """Node in the concept tree."""
    id: str
    label: str
    type: Literal["current", "prerequisite", "extension"]
    description: str
    connections: List[str] = []


class BrainMapResponse(BaseModel):
    """Response with concept tree data."""
    success: bool
    topic: str
    subject: Subject
    concepts: List[ConceptNode]


# ============== Story Mode Models ==============

class StoryModeRequest(BaseModel):
    """Request for story transformation."""
    problem: str = Field(..., min_length=1)
    subject: Subject
    theme: Optional[str] = Field("space", description="Story theme: space, adventure, mystery")


class StoryScene(BaseModel):
    """Individual scene in the story."""
    scene_number: int
    text: str
    image_emoji: str
    highlight: str


class StoryModeResponse(BaseModel):
    """Response with narrative transformation."""
    success: bool
    title: str
    scenes: List[StoryScene]
    original_problem: str
