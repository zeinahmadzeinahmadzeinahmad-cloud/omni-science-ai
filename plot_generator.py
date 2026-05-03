"""
Plot Generator Utilities
=========================
Generate Plotly-compatible graph data for various subjects.
"""

import numpy as np
from typing import Dict, List, Any


def generate_function_plot(
    func_str: str,
    x_range: tuple = (-10, 10),
    num_points: int = 200
) -> List[Dict[str, Any]]:
    """Generate plot data for a mathematical function."""

    x = np.linspace(x_range[0], x_range[1], num_points)

    # Safe evaluation of function string
    try:
        y = eval(func_str, {"np": np, "x": x, "sin": np.sin, "cos": np.cos, 
                           "tan": np.tan, "exp": np.exp, "log": np.log, "sqrt": np.sqrt})
    except Exception:
        y = x  # Fallback to identity function

    return [{
        "x": x.tolist(),
        "y": y.tolist(),
        "type": "scatter",
        "mode": "lines",
        "name": f"f(x) = {func_str}",
        "line": {"color": "#00f5ff", "width": 3}
    }]


def generate_parametric_plot(
    x_func: str,
    y_func: str,
    t_range: tuple = (0, 2*np.pi),
    num_points: int = 200
) -> List[Dict[str, Any]]:
    """Generate parametric plot data."""

    t = np.linspace(t_range[0], t_range[1], num_points)

    try:
        x = eval(x_func, {"np": np, "t": t, "sin": np.sin, "cos": np.cos})
        y = eval(y_func, {"np": np, "t": t, "sin": np.sin, "cos": np.cos})
    except Exception:
        x, y = t, t

    return [{
        "x": x.tolist(),
        "y": y.tolist(),
        "type": "scatter",
        "mode": "lines",
        "name": "Parametric Curve",
        "line": {"color": "#b829dd", "width": 3}
    }]
