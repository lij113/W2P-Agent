"""HTML slide renderer — generates beautiful themed HTML from outlines."""

import os
import re
from typing import List

from w2p.config import Config


THEME = {
    "bg_gradient": "linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%)",
    "card_bg": "rgba(255,255,255,0.08)",
    "accent": "#7c3aed",
    "accent2": "#06b6d4",
    "text_primary": "#ffffff",
    "text_secondary": "rgba(255,255,255,0.7)",
    "font": "'Inter', 'Noto Sans SC', sans-serif",
}


class Renderer:
    def __init__(self, config: Config):
        self.config = config
        self._theme_image: str = ""

    def set_theme_image(self, path: str):
        self._theme_image = path

    def render(self, outline, title: str) -> List[str]:
        return [
            self._slide_html(i, s.content, title, len(outline.slides))
            for i, s in enumerate(outline.slides)
        ]

    def _slide_html(self, i: int, content: str, title: str, total: int) -> str:
        if i == 0:
            return self._title_slide(title, content)
        return self._content_slide(i, content, total)

    def _title_slide(self, title: str, content: str) -> str:
        t = THEME
        subtitle = _strip(content).split("\n")[0][:120] if content else ""
        return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Noto+Sans+SC:wght@300;400;500;700;900&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;font-family:{t["font"]};background:{t["bg_gradient"]};color:{t["text_primary"]};display:flex;align-items:center;justify-content:center;position:relative}}
.bg{{position:absolute;top:0;left:0;right:0;bottom:0;background-image:url('data:image/jpeg;base64,{_b64(self._theme_image)}');background-size:cover;background-position:center;z-index:0}}
.bg::after{{content:'';position:absolute;top:0;left:0;right:0;bottom:0;background:linear-gradient(135deg,rgba(15,12,41,0.88)0%,rgba(48,43,99,0.82)50%,rgba(36,36,62,0.88)100%)}}
.slide{{width:100%;height:100%;padding:80px 160px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;position:relative;z-index:2}}
.bar{{width:80px;height:6px;border-radius:3px;background:linear-gradient(90deg,{t["accent"]},{t["accent2"]});margin-bottom:40px}}
h1{{font-size:76px;font-weight:800;line-height:1.15;margin-bottom:24px;letter-spacing:-2px}}
p{{font-size:26px;line-height:1.7;color:{t["text_secondary"]};max-width:860px}}
</style></head><body>
{"<div class='bg'></div>" if self._theme_image and os.path.exists(self._theme_image) else ""}
<div class="slide"><div class="bar"></div><h1>{_esc(title)}</h1><p>{_esc(subtitle)}</p></div>
</body></html>"""

    def _content_slide(self, i: int, content: str, total: int) -> str:
        t = THEME
        parsed = _parse_outline(content)
        slide_title = parsed["title"] or f"Slide {i + 1}"
        points = parsed["points"]

        pts = ""
        icons = ["🎯", "📊", "💡", "🚀", "⚡", "🔮", "🎨", "📈"]
        for j, p in enumerate(points[:5]):
            h = p["heading"][:80]
            d = p.get("description", "")[:150]
            pts += f"""<div class="pt"><div class="ic">{icons[j % len(icons)]}</div><div>
<h3>{_esc(h)}</h3><p>{_esc(d)}</p></div></div>"""

        return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Noto+Sans+SC:wght@300;400;500;700;900&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1920px;height:1080px;overflow:hidden;font-family:{t["font"]};background:{t["bg_gradient"]};color:{t["text_primary"]};position:relative}}
.bg{{position:absolute;top:0;right:0;width:55%;bottom:0;background-image:url('data:image/jpeg;base64,{_b64(self._theme_image)}');background-size:cover;background-position:center;z-index:0;opacity:0.25;mask-image:linear-gradient(to left,rgba(0,0,0,.6)0%,transparent 100%);-webkit-mask-image:linear-gradient(to left,rgba(0,0,0,.6)0%,transparent 100%)}}
.slide{{width:100%;height:100%;padding:80px 120px;display:flex;flex-direction:column;justify-content:center;position:relative;z-index:2}}
.bar{{width:80px;height:6px;border-radius:3px;background:linear-gradient(90deg,{t["accent"]},{t["accent2"]});margin-bottom:32px}}
h2{{font-size:48px;font-weight:700;line-height:1.2;margin-bottom:24px;letter-spacing:-1px}}
h3{{font-size:22px;font-weight:600;margin-bottom:6px;color:{t["accent"]}}}
p{{font-size:18px;line-height:1.7;color:{t["text_secondary"]}}}
.pt{{display:flex;align-items:flex-start;gap:20px;margin-bottom:28px;padding:18px 24px;border-radius:14px;background:{t["card_bg"]};border:1px solid rgba(255,255,255,.06)}}
.ic{{min-width:44px;height:44px;border-radius:10px;background:linear-gradient(135deg,{t["accent"]},{t["accent2"]});display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0}}
.pg{{position:absolute;bottom:36px;right:60px;font-size:14px;color:{t["text_secondary"]};opacity:.6;z-index:3}}
</style></head><body>
{"<div class='bg'></div>" if self._theme_image and os.path.exists(self._theme_image) else ""}
<div class="slide"><div class="bar"></div><h2>{_esc(slide_title)}</h2>{pts}</div>
<div class="pg">{i} / {total - 1}</div></body></html>"""


def _strip(text: str) -> str:
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    return text.strip()


def _esc(text: str) -> str:
    return _strip(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _b64(path: str) -> str:
    if not path or not os.path.exists(path):
        return ""
    import base64

    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def _parse_outline(content: str) -> dict:
    result = {"title": "", "points": []}
    content = _strip(content)
    lines = content.strip().split("\n")
    for line in lines:
        line = line.strip()
        if line:
            result["title"] = line[:80]
            break
    cur = None
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if re.match(r"^[-*•]\s+", line) or re.match(r"^\d+[.\)、]\s*", line):
            text = re.sub(r"^[-*•]\s+|^\d+[.\)、]\s*", "", line).strip()
            if cur:
                result["points"].append(cur)
            cur = {"heading": text, "description": ""}
        elif cur:
            cur["description"] += line + " "
    if cur:
        result["points"].append(cur)
    if not result["points"]:
        for line in lines:
            line = line.strip()
            if line:
                result["points"].append({"heading": line[:60], "description": ""})
    return result
