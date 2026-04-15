# W2P-Agent

AI-powered Word to PPT converter. Fully automated pipeline from `.docx` to beautiful `.pptx`.

```
Word (.docx)
  → Docling parse → Markdown
  → LLM analyze → Structure + key points
  → LLM plan → Slide outlines
  → Ollama generate → Themed illustration
  → HTML render → Beautiful slides
  → Playwright capture → Screenshots
  → python-pptx → .pptx
```

## Quick Start

```bash
# Install
pip install -e .
playwright install chromium

# Configure LLM (any OpenAI-compatible API)
export W2P_LLM_URL=https://api.openai.com/v1
export W2P_LLM_KEY=sk-xxx
export W2P_LLM_MODEL=gpt-4.1

# Convert a document
w2p document.docx --slides 8 --language Chinese --output ./output
```

## Options

```
w2p document.docx [OPTIONS]

  --slides, -n      Number of slides (default: 8)
  --language, -l    Output language (default: Chinese)
  --tone            Content tone: professional|casual|educational (default: professional)
  --output, -o      Output directory (default: ./output)
  --no-theme        Skip AI-generated themed illustration
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `W2P_LLM_URL` | LLM API base URL | `https://api.openai.com/v1` |
| `W2P_LLM_KEY` | LLM API key | - |
| `W2P_LLM_MODEL` | Model name | `gpt-4.1` |
| `W2P_OLLAMA_URL` | Ollama server URL | `http://localhost:11434` |
| `W2P_OLLAMA_MODEL` | Image generation model | `x/z-image-turbo:latest` |

## Requirements

- Python ≥ 3.10
- [Docling](https://github.com/docling-project/docling) for document parsing
- Any OpenAI-compatible LLM API
- [Ollama](https://ollama.com) with a text-to-image model (optional, for themed illustrations)
- Playwright + Chromium (for HTML-to-screenshot)

## Architecture

```
src/w2p/
├── __main__.py    # CLI entry point
├── agent.py       # Main orchestrator
├── config.py      # Configuration
├── llm.py         # LLM client (OpenAI-compatible)
├── analyzer.py    # Document structure analysis
├── planner.py     # LLM-based outline planning
├── renderer.py    # HTML slide generation
├── painter.py     # Themed image generation (Ollama)
├── capture.py     # Playwright screenshot capture
└── assembler.py   # PPTX assembly
```

## License

MIT
