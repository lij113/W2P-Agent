"""Main agent orchestrator — ties together all pipeline stages."""

import os
from dataclasses import dataclass
from typing import Callable, Optional

from w2p.analyzer import analyze
from w2p.assembler import assemble
from w2p.capture import capture
from w2p.config import Config
from w2p.painter import generate
from w2p.planner import Planner
from w2p.renderer import Renderer


@dataclass
class Result:
    success: bool
    pptx_path: Optional[str] = None
    error: Optional[str] = None
    slides: int = 0
    title: str = ""


class Agent:
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.planner = Planner(self.config)
        self.renderer = Renderer(self.config)
        self._progress: Optional[Callable[[str, float], None]] = None

    def on_progress(self, cb: Callable[[str, float], None]):
        self._progress = cb

    def _log(self, msg: str, pct: float = 0):
        if self._progress:
            self._progress(msg, pct)
        print(f"  [{pct:.0%}] {msg}")

    async def run(self, word_path: str) -> Result:
        try:
            if not os.path.exists(word_path):
                return Result(success=False, error=f"File not found: {word_path}")

            self._log("Parsing document...", 0.05)
            markdown = await self._parse_word(word_path)
            if not markdown:
                return Result(success=False, error="Failed to parse document")

            self._log("Analyzing structure...", 0.15)
            analysis = analyze(markdown)

            self._log(f"Planning {self.config.n_slides} slides...", 0.30)
            outline = await self.planner.plan(analysis)

            if self.config.enable_themed_image:
                self._log("Generating themed illustration...", 0.45)
                theme_img = os.path.join(self.config.output_dir, "theme.jpg")
                os.makedirs(self.config.output_dir, exist_ok=True)
                generate(
                    theme_img,
                    title=analysis.title,
                    summary=analysis.summary,
                    content_type=analysis.content_type,
                    ollama_url=self.config.ollama_url,
                    model=self.config.ollama_image_model,
                )
                self.renderer.set_theme_image(theme_img)

            self._log("Rendering HTML slides...", 0.55)
            html_slides = self.renderer.render(outline, analysis.title)

            self._log("Capturing screenshots...", 0.70)
            screenshots = await capture(html_slides, self.config.output_dir)

            self._log("Assembling PPTX...", 0.90)
            safe = (
                "".join(c for c in analysis.title if c.isalnum() or c in " -_").strip()
                or "presentation"
            )
            pptx_path = os.path.join(self.config.output_dir, f"{safe}.pptx")
            assemble(screenshots, pptx_path, analysis.title)

            self._log(f"Saved: {pptx_path}", 1.0)
            return Result(
                success=True,
                pptx_path=pptx_path,
                slides=len(html_slides),
                title=analysis.title,
            )

        except Exception as e:
            import traceback

            traceback.print_exc()
            return Result(success=False, error=str(e))

    async def _parse_word(self, path: str) -> str:
        from docling.document_converter import DocumentConverter
        from docling.datamodel.pipeline_options import PdfPipelineOptions
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import EasyOcrOptions

        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = False
        pipeline_options.do_table_structure = True

        converter = DocumentConverter(
            format_options={InputFormat.DOCX: pipeline_options}
        )
        result = converter.convert(path)
        return result.document.export_to_markdown()
