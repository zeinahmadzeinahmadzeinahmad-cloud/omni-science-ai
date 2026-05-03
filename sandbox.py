"""
Sandbox API
============
Virtual laboratory simulation endpoints.

POST /api/v1/sandbox/simulate
- Runs real-time simulations
- Returns graph data for visualization
- Supports variable manipulation
"""

from fastapi import APIRouter, HTTPException
import structlog

from app.models.schemas import Subject, SandboxSimulationRequest, SandboxSimulationResponse
from app.services.sandbox_engine import sandbox_engine

logger = structlog.get_logger()
router = APIRouter()


@router.post("/simulate", response_model=SandboxSimulationResponse)
async def run_simulation(request: SandboxSimulationRequest):
    """
    Run a virtual sandbox simulation.

    Simulations available:
    - **Math**: Quadratic/cubic function visualization
    - **Physics**: Projectile motion, harmonic oscillators
    - **Chemistry**: Reaction kinetics, Arrhenius plots

    Manipulate variables in real-time and observe changes.
    """
    try:
        logger.info("Running simulation", 
                   subject=request.subject,
                   variables=request.variables,
                   type=request.simulation_type)

        result = sandbox_engine.simulate(
            subject=request.subject,
            variables=request.variables,
            simulation_type=request.simulation_type
        )

        return result

    except Exception as e:
        logger.error("Simulation error", error=str(e))
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")


@router.get("/variables/{subject}")
async def get_default_variables(subject: Subject):
    """Get default variable definitions for a subject."""
    defaults = {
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
    }

    return {
        "success": True,
        "subject": subject,
        "variables": defaults.get(subject.value, {})
    }
