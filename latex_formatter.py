"""
LaTeX Formatter Utilities
========================
Helper functions for formatting and validating LaTeX output.
"""

import re


def clean_latex(latex_str: str) -> str:
    """Clean and normalize LaTeX string."""
    if not latex_str:
        return ""

    # Remove unnecessary whitespace
    latex_str = re.sub(r'\s+', ' ', latex_str)

    # Ensure proper math delimiters
    if not latex_str.startswith('$$') and not latex_str.startswith('$'):
        latex_str = f'$${latex_str}$$'

    return latex_str.strip()


def validate_latex(latex_str: str) -> bool:
    """Basic LaTeX syntax validation."""
    if not latex_str:
        return False

    # Check for balanced braces
    braces = 0
    for char in latex_str:
        if char == '{':
            braces += 1
        elif char == '}':
            braces -= 1
        if braces < 0:
            return False

    return braces == 0


def extract_formulas(text: str) -> list:
    """Extract LaTeX formulas from text."""
    # Match $...$ and $$...$$
    patterns = [
        r'\$\$(.*?)\$\$',
        r'\$(.*?)\$',
        r'\\[(.*?)\\]',
        r'\\((.*?)\\)'
    ]

    formulas = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.DOTALL)
        formulas.extend(matches)

    return formulas
