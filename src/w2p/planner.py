"""Outline planner — uses LLM to generate presentation slide outlines."""

import re
from typing import List

from w2p.analyzer import Analysis
from w2p.llm import LLMClient, Message


class SlideOutline:
    def __init__(self, content: str):
        self.content = content


class Outline:
    def __init__(self, slides: List[SlideOutline]):
        self.slides = slides


class Planner:
    def __init__(self, config):
        self.config = config
        self.client = LLMClient()

    async def plan(self, analysis: Analysis) -> Outline:
        system = self._system_prompt(analysis)
        user = self._user_prompt(analysis)

        raw = await self.client.complete(
            [
                Message(role="system", content=system),
                Message(role="user", content=user),
            ]
        )

        slides = self._parse_response(raw, analysis)
        return Outline(slides=slides)

    def _system_prompt(self, a: Analysis) -> str:
        tone_map = {
            "professional": "Formal business language, data-driven, precise.",
            "casual": "Conversational, approachable, simple language.",
            "educational": "Explanatory, build concepts progressively.",
            "sales_pitch": "Persuasive, benefit-focused.",
        }
        type_map = {
            "report": "Focus on data, key findings, recommendations.",
            "proposal": "Structure as Problem → Solution → Benefits → Timeline.",
            "tutorial": "Step-by-step structure, progressive learning.",
            "product": "Highlight features, benefits, use cases.",
            "meeting": "Summarize decisions, action items, next steps.",
            "general": "Logical flow from introduction to conclusion.",
        }
        return f"""You are an expert presentation architect.
Document type: {a.content_type}
{type_map.get(a.content_type, type_map["general"])}

Tone: {self.config.tone}
{tone_map.get(self.config.tone, tone_map["professional"])}

Generate exactly {self.config.n_slides} slides.
Language: {self.config.language}

Return ONLY a JSON object with a "slides" array. Each element has a "content" field with a detailed markdown outline.
Output ONLY valid JSON. No markdown fences, no explanation."""

    def _user_prompt(self, a: Analysis) -> str:
        sections = ""
        for s in a.sections[:15]:
            indent = "  " * (s.level - 1)
            sections += f"{indent}- {s.title}\n"
            if s.content:
                sections += f"{indent}  {s.content[:400]}\n"
        return f"""# Document Title
{a.title}

# Structure
{sections}

# Key Points
{chr(10).join(f"- {p}" for p in a.key_points[:15])}

# Stats
- Has data: {a.has_data}
- Word count: ~{len(a.raw_markdown.split())}
- Sections: {len(a.sections)}"""

    def _parse_response(self, raw: str, analysis: Analysis) -> List[SlideOutline]:
        raw = raw.strip()
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        match = re.search(r"\{[\s\S]*\}", raw)
        if match:
            import json

            try:
                data = json.loads(match.group(0))
                if "slides" in data:
                    return [SlideOutline(s.get("content", "")) for s in data["slides"]]
            except json.JSONDecodeError:
                pass

        return self._fallback(analysis)

    def _fallback(self, a: Analysis) -> List[SlideOutline]:
        slides = [SlideOutline(f"# {a.title}\n\n{a.summary}")]
        for s in a.sections[: self.config.n_slides - 1]:
            content = f"## {s.title}\n\n"
            if s.content:
                content += "\n".join(s.content.split("\n")[:8])
            slides.append(SlideOutline(content))
        while len(slides) < self.config.n_slides:
            slides.append(SlideOutline(f"Additional point {len(slides) + 1}"))
        return slides[: self.config.n_slides]
