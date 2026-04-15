"""Themed image generator — uses local Ollama to create topic-relevant illustrations."""

import base64
import io
import os

import httpx
from PIL import Image


STYLE = "digital art, clean, modern, sleek, high quality, 4k, cinematic lighting, dark moody background"

TOPICS = {
    "agent": "a futuristic AI robot head with glowing blue circuits and neural network patterns",
    "人工智能": "a futuristic AI robot head with glowing blue circuits and neural network patterns",
    "智能": "a sleek humanoid robot with holographic interface, glowing accents",
    "大模型": "a massive glowing neural network brain made of light beams and data streams",
    "大语言": "a massive glowing neural network brain made of light beams and data streams",
    "llm": "a massive glowing neural network brain made of light beams and data streams",
    "市场": "an ascending bar chart made of glowing glass blocks with golden light",
    "report": "a holographic data dashboard floating in space with charts and metrics",
    "报告": "a holographic data dashboard floating in space with charts and metrics",
    "技术": "a motherboard with glowing circuit traces leading to a central processor",
    "科技": "a futuristic tech lab with holographic displays and robotic arms",
    "产品": "a sleek product floating in a spotlight with abstract light trails",
    "方案": "a blueprint with glowing lines connecting nodes in a network diagram",
    "战略": "a chess board with glowing pieces, strategic and elegant",
    "媒体": "a broadcast studio with multiple floating screens showing news feeds",
    "金融": "a glowing stock ticker with holographic currency symbols floating",
    "投资": "a golden bull sculpture with light rays and market charts",
    "教育": "an open book with light beams forming a knowledge tree",
    "医疗": "a DNA helix with glowing nodes and medical cross symbols",
    "环境": "a floating earth with green energy circuits and wind turbines",
    "安全": "a digital shield with lock and encryption patterns",
    "营销": "a megaphone made of light projecting colorful brand logos",
    "data": "a 3D data visualization with floating holographic charts and numbers",
    "数据": "a 3D data visualization with floating holographic charts and numbers",
    "开发": "a code editor with glowing syntax and floating code blocks",
    "自动化": "a gear mechanism with robotic arms and flow arrows",
    "协作": "multiple connected nodes with light beams between them",
    "区块链": "a chain of glowing blocks with cryptographic patterns",
}


def _pick_theme(title: str, summary: str, content_type: str) -> str:
    text = (title + " " + summary + " " + content_type).lower()
    for kw, prompt in TOPICS.items():
        if kw in text:
            return prompt
    return "an abstract constellation of connected dots forming a brain network"


def generate(
    output_path: str,
    title: str = "",
    summary: str = "",
    content_type: str = "",
    ollama_url: str = "http://localhost:11434",
    model: str = "x/z-image-turbo:latest",
) -> str:
    subject = _pick_theme(title, summary, content_type)
    prompt = f"{subject}, {STYLE}"
    try:
        resp = httpx.post(
            f"{ollama_url}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False, "raw": True},
            timeout=180.0,
        )
        data = resp.json()
        img_b64 = data.get("image") or (data.get("images", [None])[0])
        if not img_b64:
            return ""
        img = Image.open(io.BytesIO(base64.b64decode(img_b64)))
        img = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
        img.save(output_path, "JPEG", quality=85, optimize=True)
        print(
            f"  Theme image: {os.path.basename(output_path)} ({os.path.getsize(output_path) // 1024}KB)"
        )
        return output_path
    except Exception as e:
        print(f"  Theme image failed: {e}")
        return ""
