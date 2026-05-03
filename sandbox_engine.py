"""
Sandbox Simulation Engine
===========================
Real-time physics and chemistry simulations for the Virtual Sandbox.

Supports:
- Projectile motion (Physics)
- Harmonic oscillators (Physics)
- Quadratic/cubic functions (Math)
- Reaction kinetics (Chemistry)
- Orbital mechanics (Physics)
"""

import numpy as np
from typing import Dict, Any, List
from app.models.schemas import Subject, SandboxSimulationResponse


class SandboxEngine:
    """
    Physics and Chemistry simulation engine.

    Generates Plotly-compatible trace data for real-time visualization.
    All calculations use SI units internally.
    """

    def __init__(self):
        self.simulations = {
            Subject.MATH: self._math_simulation,
            Subject.PHYSICS: self._physics_simulation,
            Subject.CHEMISTRY: self._chemistry_simulation
        }

    def simulate(
        self,
        subject: Subject,
        variables: Dict[str, float],
        simulation_type: str = "default"
    ) -> SandboxSimulationResponse:
        """
        Run simulation and generate graph data.

        Args:
            subject: Scientific discipline
            variables: Dictionary of variable values
            simulation_type: Specific simulation to run

        Returns:
            SandboxSimulationResponse with graph data and insights
        """
        simulator = self.simulations.get(subject, self._math_simulation)
        return simulator(variables, simulation_type)

    def _math_simulation(self, variables: Dict[str, float], sim_type: str) -> SandboxSimulationResponse:
        """Mathematical function visualization."""

        a = variables.get("a", 1)
        b = variables.get("b", 0)
        c = variables.get("c", 0)

        x = np.linspace(-10, 10, 200)

        if sim_type == "cubic":
            d = variables.get("d", 0)
            y = a * x**3 + b * x**2 + c * x + d
            title = f"Cubic: {a}x³ + {b}x² + {c}x + {d}"
        else:
            # Quadratic default
            y = a * x**2 + b * x + c
            title = f"Quadratic: {a}x² + {b}x + {c}"

        # Find vertex for insights
        if a != 0 and sim_type != "cubic":
            vertex_x = -b / (2 * a)
            vertex_y = a * vertex_x**2 + b * vertex_x + c
            insights = [
                f"Vertex at ({vertex_x:.2f}, {vertex_y:.2f})",
                f"{'Opens upward' if a > 0 else 'Opens downward'}",
                f"Axis of symmetry: x = {vertex_x:.2f}"
            ]
        else:
            insights = ["Adjust coefficients to see curve changes"]

        graph_data = [{
            "x": x.tolist(),
            "y": y.tolist(),
            "type": "scatter",
            "mode": "lines",
            "name": title,
            "line": {"color": "#00f5ff", "width": 3}
        }]

        return SandboxSimulationResponse(
            success=True,
            subject=Subject.MATH,
            variables=variables,
            graph_data=graph_data,
            insights=insights
        )

    def _physics_simulation(self, variables: Dict[str, float], sim_type: str) -> SandboxSimulationResponse:
        """Physics simulation - projectile motion by default."""

        g = variables.get("gravity", 9.8)
        v0 = variables.get("velocity", 10)
        angle_deg = variables.get("angle", 45)
        mass = variables.get("mass", 1)

        angle_rad = np.radians(angle_deg)
        vx = v0 * np.cos(angle_rad)
        vy = v0 * np.sin(angle_rad)

        # Time of flight
        t_flight = 2 * vy / g
        t = np.linspace(0, t_flight, 200)

        # Trajectory
        x = vx * t
        y = vy * t - 0.5 * g * t**2

        # Maximum height
        t_max = vy / g
        h_max = vy * t_max - 0.5 * g * t_max**2

        # Range
        range_val = vx * t_flight

        insights = [
            f"Time of flight: {t_flight:.2f}s",
            f"Maximum height: {h_max:.2f}m (at t={t_max:.2f}s)",
            f"Horizontal range: {range_val:.2f}m",
            f"Initial velocity components: vx={vx:.2f}m/s, vy={vy:.2f}m/s",
            f"On {'Earth' if abs(g - 9.8) < 0.1 else 'Mars' if abs(g - 3.72) < 0.1 else 'custom planet'} (g={g}m/s²)"
        ]

        graph_data = [{
            "x": x.tolist(),
            "y": y.tolist(),
            "type": "scatter",
            "mode": "lines",
            "name": f"m={mass}kg, v₀={v0}m/s, θ={angle_deg}°",
            "line": {"color": "#b829dd", "width": 3}
        }]

        # Add velocity vectors at start
        graph_data.append({
            "x": [0, vx * 0.5],
            "y": [0, vy * 0.5],
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Initial velocity vector",
            "line": {"color": "#00ff9d", "width": 2, "dash": "dot"}
        })

        return SandboxSimulationResponse(
            success=True,
            subject=Subject.PHYSICS,
            variables=variables,
            graph_data=graph_data,
            insights=insights
        )

    def _chemistry_simulation(self, variables: Dict[str, float], sim_type: str) -> SandboxSimulationResponse:
        """Chemistry simulation - reaction kinetics."""

        T = variables.get("temperature", 298)  # Kelvin
        P = variables.get("pressure", 1)  # atm
        conc = variables.get("concentration", 0.1)  # M

        # Arrhenius equation simulation
        R = 8.314  # J/(mol·K)
        Ea = 50000  # J/mol (activation energy)
        A = 1e10  # Pre-exponential factor

        temp_range = np.linspace(200, 500, 100)
        k_values = A * np.exp(-Ea / (R * temp_range))

        # Reaction rate at given temperature
        k_current = A * np.exp(-Ea / (R * T))
        rate = k_current * conc

        insights = [
            f"Rate constant at {T}K: {k_current:.2e} s⁻¹",
            f"Reaction rate: {rate:.2e} M/s",
            f"Activation energy: {Ea/1000:.1f} kJ/mol",
            f"Temperature increase of 10K doubles the rate (approx)"
        ]

        graph_data = [{
            "x": temp_range.tolist(),
            "y": k_values.tolist(),
            "type": "scatter",
            "mode": "lines",
            "name": f"Arrhenius Plot (Ea={Ea/1000}kJ/mol)",
            "line": {"color": "#00ff9d", "width": 3}
        }]

        # Mark current temperature
        graph_data.append({
            "x": [T],
            "y": [k_current],
            "type": "scatter",
            "mode": "markers",
            "name": f"Current: {T}K",
            "marker": {"color": "#ff6b6b", "size": 12, "symbol": "star"}
        })

        return SandboxSimulationResponse(
            success=True,
            subject=Subject.CHEMISTRY,
            variables=variables,
            graph_data=graph_data,
            insights=insights
        )


# Singleton instance
sandbox_engine = SandboxEngine()
