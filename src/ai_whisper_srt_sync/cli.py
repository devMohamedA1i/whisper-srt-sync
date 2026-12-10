"""CLI for ai-whisper-srt-sync."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import group_words, parse_words, to_ass, to_srt


def build_parser():
    p = argparse.ArgumentParser(
        prog="ai-whisper-srt-sync",
        description="Convert word-level Whisper JSON into SRT or ASS subtitles.",
    )
    p.add_argument("input", nargs="?", default="-", help="word JSON file, or - for stdin")
    p.add_argument("--format", choices=["srt", "ass"], default="srt")
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--max-chars", type=int, default=42)
    p.add_argument("--max-words", type=int, default=12)
    p.add_argument("--max-duration", type=float, default=7.0)
    p.add_argument("--min-duration", type=float, default=0.8)
    p.add_argument("--pause-threshold", type=float, default=0.6)
    p.add_argument("--title", default="Subtitles")
    p.add_argument("--font-name", default="Arial")
    p.add_argument("--font-size", type=int, default=22)
    p.add_argument("--margin-v", type=int, default=24)
    p.add_argument("--json", action="store_true", help="emit cue statistics as JSON")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text("utf-8")
        words = parse_words(json.loads(raw))
        cues = group_words(
            words,
            args.max_chars,
            args.max_words,
            args.max_duration,
            args.pause_threshold,
            args.min_duration,
        )
        if args.json:
            out = json.dumps(
                {"words": len(words), "cues": len(cues), "items": [c.to_dict() for c in cues]},
                indent=2,
            )
        elif args.format == "ass":
            out = to_ass(cues, args.title, args.font_name, args.font_size, args.margin_v)
        else:
            out = to_srt(cues)
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
