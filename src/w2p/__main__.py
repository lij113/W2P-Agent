"""W2P-Agent CLI — convert Word documents to beautiful presentations."""

import argparse
import asyncio
import os
import sys


def main():
    parser = argparse.ArgumentParser(
        description="W2P-Agent: AI-powered Word to PPT converter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  w2p document.docx
  w2p document.docx --slides 10 --language Chinese
  w2p document.docx --output ./output --no-theme
        """,
    )
    parser.add_argument("word_file", help="Path to Word document (.docx)")
    parser.add_argument(
        "--slides", "-n", type=int, default=8, help="Number of slides (default: 8)"
    )
    parser.add_argument(
        "--language", "-l", default="Chinese", help="Language (default: Chinese)"
    )
    parser.add_argument(
        "--tone", default="professional", help="Content tone (default: professional)"
    )
    parser.add_argument(
        "--output",
        "-o",
        default="./output",
        help="Output directory (default: ./output)",
    )
    parser.add_argument(
        "--no-theme", action="store_true", help="Skip themed image generation"
    )
    args = parser.parse_args()

    if not os.path.exists(args.word_file):
        print(f"Error: File not found: {args.word_file}")
        sys.exit(1)

    from w2p.config import Config
    from w2p.agent import Agent

    config = Config(
        n_slides=args.slides,
        language=args.language,
        tone=args.tone,
        output_dir=args.output,
        enable_themed_image=not args.no_theme,
    )

    print(f"\n  W2P-Agent")
    print(f"  {'=' * 40}")
    print(f"  Input:    {args.word_file}")
    print(f"  Slides:   {args.slides}")
    print(f"  Language: {args.language}")
    print()

    agent = Agent(config)
    result = asyncio.run(agent.run(args.word_file))

    print()
    if result.success:
        print(f"  Done!")
        print(f"  Title: {result.title}")
        print(f"  Slides: {result.slides}")
        print(f"  Output: {result.pptx_path}")
    else:
        print(f"  Failed: {result.error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
