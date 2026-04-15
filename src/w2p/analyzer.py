"""Document analyzer — extracts structure, key points, and metadata from markdown."""

import re
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Section:
    level: int
    title: str
    content: str = ""
    subsections: List["Section"] = field(default_factory=list)


@dataclass
class Analysis:
    title: str
    summary: str
    sections: List[Section]
    key_points: List[str]
    has_data: bool
    estimated_slides: int
    content_type: str
    raw_markdown: str


def analyze(markdown: str) -> Analysis:
    sections = _parse_sections(markdown)
    title = _extract_title(sections, markdown)
    key_points = _extract_key_points(markdown)
    has_data = _detect_data(markdown)
    content_type = _classify_content(sections, markdown)
    estimated_slides = _estimate_slides(sections, markdown)
    summary = _generate_summary(sections, key_points)
    return Analysis(
        title=title,
        summary=summary,
        sections=sections,
        key_points=key_points,
        has_data=has_data,
        estimated_slides=estimated_slides,
        content_type=content_type,
        raw_markdown=markdown,
    )


def _parse_sections(markdown: str) -> List[Section]:
    sections: List[Section] = []
    current: Optional[Section] = None
    buf: List[str] = []
    for line in markdown.split("\n"):
        m = re.match(r"^(#{1,4})\s+(.+)$", line)
        if m:
            if current:
                current.content = "\n".join(buf).strip()
                sections.append(current)
            current = Section(level=len(m.group(1)), title=m.group(2).strip())
            buf = []
        else:
            buf.append(line)
    if current:
        current.content = "\n".join(buf).strip()
        sections.append(current)
    root: List[Section] = []
    stack: List[Section] = []
    for s in sections:
        while stack and stack[-1].level >= s.level:
            stack.pop()
        if stack:
            stack[-1].subsections.append(s)
        else:
            root.append(s)
        stack.append(s)
    return root


def _extract_title(sections: List[Section], markdown: str) -> str:
    if sections:
        return sections[0].title
    first = markdown.strip().split("\n")[0] if markdown.strip() else "Untitled"
    return re.sub(r"^#+\s*", "", first).strip() or "Untitled"


def _extract_key_points(markdown: str) -> List[str]:
    points = []
    for line in markdown.split("\n"):
        line = line.strip()
        if re.match(r"^[-*+]\s+", line):
            p = re.sub(r"^[-*+]\s+", "", line)
            p = re.sub(r"\*\*(.+?)\*\*", r"\1", p)
            if len(p) > 10:
                points.append(p)
        elif re.match(r"^\d+\.\s+", line):
            p = re.sub(r"^\d+\.\s+", "", line)
            p = re.sub(r"\*\*(.+?)\*\*", r"\1", p)
            if len(p) > 10:
                points.append(p)
    return points[:30]


def _detect_data(markdown: str) -> bool:
    for pat in [r"\d+\.?\d*\s*%", r"\$[\d,]+", r"\d{4}年", r"\|.*\|.*\|"]:
        if re.search(pat, markdown, re.IGNORECASE):
            return True
    return False


def _classify_content(sections: List[Section], markdown: str) -> str:
    t = markdown.lower()
    mapping = {
        "report": ["report", "报告", "analysis", "分析", "findings", "调研"],
        "proposal": ["proposal", "方案", "plan", "计划", "strategy", "战略"],
        "tutorial": ["tutorial", "教程", "guide", "指南", "how to", "培训"],
        "product": ["product", "产品", "feature", "功能", "specification", "规格"],
        "meeting": ["meeting", "会议", "minutes", "纪要", "summary", "总结"],
    }
    for ctype, keywords in mapping.items():
        if any(w in t for w in keywords):
            return ctype
    return "general"


def _estimate_slides(sections: List[Section], markdown: str) -> int:
    n = len(sections)
    words = len(markdown.split())
    if n <= 3:
        base = max(5, n + 2)
    elif n <= 8:
        base = n + 2
    else:
        base = min(15, n + 1)
    if words > 3000:
        base = min(base + 2, 20)
    return base


def _generate_summary(sections: List[Section], key_points: List[str]) -> str:
    if not sections:
        return "Document with no clear structure."
    titles = [s.title for s in sections[:8]]
    s = f"Document covers: {', '.join(titles)}"
    if key_points:
        s += f". Key points: {'; '.join(key_points[:3])}"
    return s
