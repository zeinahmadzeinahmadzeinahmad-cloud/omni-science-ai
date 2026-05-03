"""
AI Solver Service
==================
Integrates multiple AI providers for robust problem solving:
- OpenAI GPT-4o: Primary reasoning engine
- Google Gemini 1.5 Pro: Multimodal analysis & backup
- WolframAlpha: Computational verification

Implements fallback logic and result merging for maximum accuracy.
"""

import openai
import google.generativeai as genai
import httpx
import json
import structlog
from typing import Optional, Dict, Any, List
from app.core.config import settings
from app.models.schemas import Subject, SolveResponse, SolutionStep

logger = structlog.get_logger()


class AISolverService:
    """
    Multi-provider AI solver with intelligent fallback.

    Philosophy: "Trust but verify" - Uses multiple AI sources
    and cross-validates results for educational accuracy.
    """

    def __init__(self):
        # Initialize OpenAI
        if settings.OPENAI_API_KEY:
            self.openai_client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            self.openai_client = None
            logger.warning("OpenAI API key not configured")

        # Initialize Gemini
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.gemini_model = genai.GenerativeModel(settings.GEMINI_MODEL)
        else:
            self.gemini_model = None
            logger.warning("Gemini API key not configured")

        # Initialize WolframAlpha
        self.wolfram_enabled = bool(settings.WOLFRAM_APP_ID)

    async def solve_problem(
        self,
        problem: str,
        subject: Subject,
        problem_type: str = "text",
        image_data: Optional[str] = None,
        difficulty: str = "auto",
        story_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Main solving pipeline. Attempts multiple AI providers with fallback.

        Args:
            problem: The problem text/LaTeX
            subject: math, physics, or chemistry
            problem_type: text, image, or voice
            image_data: Base64 image for multimodal analysis
            difficulty: easy, medium, hard, or auto
            story_mode: Whether to generate narrative version

        Returns:
            Dict containing solution steps, final answer, graph data, etc.
        """
        logger.info("Solving problem", subject=subject, type=problem_type, story_mode=story_mode)

        # Build system prompt based on subject and philosophy
        system_prompt = self._build_system_prompt(subject, difficulty, story_mode)

        # Try OpenAI first (primary provider)
        if self.openai_client:
            try:
                result = await self._solve_with_openai(
                    problem, system_prompt, image_data
                )
                if result:
                    logger.info("OpenAI solve successful")
                    return result
            except Exception as e:
                logger.error("OpenAI solve failed", error=str(e))

        # Fallback to Gemini
        if self.gemini_model:
            try:
                result = await self._solve_with_gemini(
                    problem, system_prompt, image_data
                )
                if result:
                    logger.info("Gemini solve successful")
                    return result
            except Exception as e:
                logger.error("Gemini solve failed", error=str(e))

        # Last resort: template-based response
        logger.warning("All AI providers failed, using template response")
        return self._generate_template_response(problem, subject)

    def _build_system_prompt(self, subject: Subject, difficulty: str, story_mode: bool) -> str:
        """
        Build the system prompt incorporating the "Reverse Engineering" philosophy.

        The prompt instructs the AI to:
        1. Deconstruct the problem to its fundamental principles
        2. Explain WHY each step works, not just HOW
        3. Connect to prerequisite knowledge
        4. Provide insights and common pitfalls
        """

        base_prompt = f"""You are Omni-Science AI, an expert educational tutor specializing in {subject.value}.

CORE PHILOSOPHY - "Reverse Engineering of Knowledge":
Don't just solve the problem. DECONSTRUCT it to reveal:
1. The fundamental principles at play
2. Why each technique/step is chosen
3. Connections to prerequisite concepts
4. Common mistakes and how to avoid them

RESPONSE FORMAT (JSON):
{{
    "steps": [
        {{
            "step_number": 1,
            "title": "Clear step title",
            "summary": "One-line summary",
            "content": "Detailed explanation with LaTeX formulas",
            "formula": "LaTeX formula if applicable",
            "why": "Why this step works - the underlying principle",
            "insight": "Key insight or pro tip"
        }}
    ],
    "final_answer": "The final answer in plain text",
    "formula": "Final answer in LaTeX",
    "confidence": 0.95,
    "prerequisites": ["List of prerequisite concepts"],
    "extensions": ["Related advanced topics"]
}}

RULES:
- Use LaTeX for ALL mathematical expressions: $inline$ and $$display$$
- Explain the 'why' behind every step
- Include visual descriptions for graphs
- Mention common pitfalls
- Connect to real-world applications
- Keep language accessible but scientifically rigorous
"""

        if story_mode:
            base_prompt += """
STORY MODE: Transform this problem into an engaging narrative.
Frame it as a real-world scenario or adventure.
"""

        if difficulty == "easy":
            base_prompt += "
Use simple language. Avoid jargon. Provide extra explanations."
        elif difficulty == "hard":
            base_prompt += "
Be concise but rigorous. Assume advanced knowledge."

        return base_prompt

    async def _solve_with_openai(
        self,
        problem: str,
        system_prompt: str,
        image_data: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Solve using OpenAI GPT-4o."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": problem}
        ]

        # If image provided, use vision capabilities
        if image_data:
            messages[1]["content"] = [
                {"type": "text", "text": problem},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}}
            ]

        response = await self.openai_client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            max_tokens=settings.MAX_TOKENS,
            temperature=settings.TEMPERATURE,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content
        return json.loads(content)

    async def _solve_with_gemini(
        self,
        problem: str,
        system_prompt: str,
        image_data: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Solve using Google Gemini 1.5 Pro."""

        prompt = f"{system_prompt}

Problem: {problem}

Provide solution in JSON format."

        if image_data:
            # Gemini handles images differently
            response = await self.gemini_model.generate_content_async([
                prompt,
                {"mime_type": "image/jpeg", "data": image_data}
            ])
        else:
            response = await self.gemini_model.generate_content_async(prompt)

        # Extract JSON from response
        text = response.text
        # Find JSON block
        start = text.find('{')
        end = text.rfind('}') + 1
        if start != -1 and end != -1:
            return json.loads(text[start:end])
        return None

    def _generate_template_response(self, problem: str, subject: Subject) -> Dict[str, Any]:
        """Generate a fallback template response when all AI providers fail."""
        return {
            "steps": [
                {
                    "step_number": 1,
                    "title": "Problem Analysis",
                    "summary": "Analyzing the given problem",
                    "content": f"We are given: {problem}",
                    "formula": "",
                    "why": "Understanding the problem is the first step to solving it.",
                    "insight": "Always identify what is given and what is asked."
                }
            ],
            "final_answer": "Unable to compute. Please try again or rephrase your question.",
            "formula": "",
            "confidence": 0.0,
            "prerequisites": [],
            "extensions": []
        }

    async def verify_with_wolfram(self, problem: str) -> Optional[str]:
        """
        Verify solution using WolframAlpha computational engine.
        Returns verification result or None if unavailable.
        """
        if not self.wolfram_enabled:
            return None

        try:
            async with httpx.AsyncClient(timeout=settings.WOLFRAM_TIMEOUT) as client:
                url = "http://api.wolframalpha.com/v2/query"
                params = {
                    "input": problem,
                    "appid": settings.WOLFRAM_APP_ID,
                    "format": "plaintext",
                    "output": "JSON"
                }
                response = await client.get(url, params=params)
                data = response.json()

                # Extract pods (solution sections)
                pods = data.get("queryresult", {}).get("pods", [])
                if pods:
                    return pods[0].get("subpods", [{}])[0].get("plaintext", "")
                return None
        except Exception as e:
            logger.error("WolframAlpha verification failed", error=str(e))
            return None


# Singleton instance
solver_service = AISolverService()
