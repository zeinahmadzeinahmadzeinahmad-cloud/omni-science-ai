"""
Solver API
===========
Main problem-solving endpoint integrating AI providers.

POST /api/v1/solver/solve
- Accepts problem text/image
- Returns step-by-step solution
- Includes graph data and sandbox variables
"""

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
import time
import structlog

from app.models.schemas import SolveRequest, SolveResponse, SolutionStep
from app.services.ai_solver import solver_service
from app.services.sandbox_engine import sandbox_engine

logger = structlog.get_logger()
router = APIRouter()


@router.post("/solve", response_model=SolveResponse)
async def solve_problem(request: SolveRequest):
    """
    Solve a scientific problem using AI.

    This endpoint:
    1. Analyzes the problem using GPT-4o or Gemini 1.5 Pro
    2. Generates step-by-step solutions with LaTeX formulas
    3. Creates graph data for visualization
    4. Prepares sandbox variables for exploration
    5. Optionally transforms into a story

    Returns a comprehensive solution with educational depth.
    """
    start_time = time.time()

    try:
        logger.info("Processing solve request", 
                   subject=request.subject,
                   type=request.problem_type,
                   story_mode=request.story_mode)

        # Solve using AI
        ai_result = await solver_service.solve_problem(
            problem=request.problem,
            subject=request.subject,
            problem_type=request.problem_type.value,
            image_data=request.image_data,
            difficulty=request.difficulty,
            story_mode=request.story_mode
        )

        # Parse steps
        steps = []
        for step_data in ai_result.get("steps", []):
            steps.append(SolutionStep(
                step_number=step_data.get("step_number", 0),
                title=step_data.get("title", ""),
                summary=step_data.get("summary", ""),
                content=step_data.get("content", ""),
                formula=step_data.get("formula"),
                why=step_data.get("why"),
                insight=step_data.get("insight")
            ))

        # Generate graph data if requested
        graph_data = None
        if request.include_graph:
            # Extract variables from solution for graphing
            graph_data = sandbox_engine.simulate(
                subject=request.subject,
                variables={"a": 1, "b": 0, "c": 0},  # Default, can be enhanced
                simulation_type="default"
            ).graph_data

        # Generate sandbox variables
        sandbox_vars = None
        if request.include_sandbox:
            sandbox_vars = {
                "math": {
                    "a": {"value": 1, "min": -5, "max": 5, "step": 0.1, "label": "Coefficient a", "unit": ""},
                    "b": {"value": 0, "min": -5, "max": 5, "step": 0.1, "label": "Coefficient b", "unit": ""},
                    "c": {"value": 0, "min": -10, "max": 10, "step": 0.5, "label": "Constant c", "unit": ""}
                },
                "physics": {
                    "gravity": {"value": 9.8, "min": 1, "max": 20, "step": 0.1, "label": "Gravity", "unit": "m/s²"},
                    "mass": {"value": 1, "min": 0.1, "max": 10, "step": 0.1, "label": "Mass", "unit": "kg"},
                    "velocity": {"value": 5, "min": 0, "max": 50, "step": 1, "label": "Initial Velocity", "unit": "m/s"},
                    "angle": {"value": 45, "min": 0, "max": 90, "step": 1, "label": "Launch Angle", "unit": "°"}
                },
                "chemistry": {
                    "temperature": {"value": 25, "min": -50, "max": 200, "step": 1, "label": "Temperature", "unit": "°C"},
                    "pressure": {"value": 1, "min": 0.1, "max": 10, "step": 0.1, "label": "Pressure", "unit": "atm"},
                    "concentration": {"value": 0.1, "min": 0.01, "max": 2, "step": 0.01, "label": "Concentration", "unit": "M"}
                }
            }.get(request.subject.value)

        processing_time = int((time.time() - start_time) * 1000)

        return SolveResponse(
            success=True,
            subject=request.subject,
            problem=request.problem,
            steps=steps,
            final_answer=ai_result.get("final_answer", ""),
            formula=ai_result.get("formula"),
            graph_data=graph_data,
            sandbox_variables=sandbox_vars,
            confidence=ai_result.get("confidence", 0.8),
            processing_time_ms=processing_time,
            model_used="gpt-4o"
        )

    except Exception as e:
        logger.error("Solve endpoint error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to solve problem: {str(e)}"
        )


@router.post("/verify")
async def verify_solution(problem: str, proposed_answer: str):
    """
    Verify a solution using WolframAlpha computational engine.

    Returns verification result with confidence score.
    """
    try:
        verification = await solver_service.verify_with_wolfram(problem)

        return {
            "success": True,
            "verification": verification,
            "proposed_answer": proposed_answer,
            "is_correct": verification and proposed_answer.lower() in verification.lower()
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Verification failed: {str(e)}"
        )
