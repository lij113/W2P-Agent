"""PPTX assembler — converts slide screenshots into a PowerPoint file."""

import os

from pptx import Presentation
from pptx.util import Emu, Inches
from PIL import Image


def assemble(screenshot_paths: list, output_path: str, title: str = "Presentation"):
    if not screenshot_paths:
        raise ValueError("No screenshots provided")

    first = Image.open(screenshot_paths[0])
    w, h = first.size

    prs = Presentation()
    prs.slide_width = Emu(int(Inches(w / 96)))
    prs.slide_height = Emu(int(Inches(h / 96)))
    blank = prs.slide_layouts[6]

    for path in screenshot_paths:
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(path, 0, 0, prs.slide_width, prs.slide_height)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    prs.save(output_path)
    return output_path
