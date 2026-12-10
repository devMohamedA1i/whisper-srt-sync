# ai-whisper-srt-sync

Convert word-level Whisper timestamps into tightly paced SRT and ASS subtitle files.

Built in Python for local AI, LLM, and RAG engineering workflows—designed to run offline with deterministic tests and zero paid API dependencies.

## Problem

Whisper can emit word timings, but naive chunking creates unreadable lines or captions that disappear too quickly. This tool groups words by sentence, pause, duration, and character limits, then renders SRT or styled ASS.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Convert word JSON to SRT:

```bash
ai-whisper-srt-sync words.json --output captions.srt
```

3. Render styled ASS:

```bash
ai-whisper-srt-sync words.json --format ass --font-name Arial --font-size 28 --output captions.ass
```

## Architecture

`parse_words` accepts a flat `words` array or nested segments, validates ordering, and sorts by start. `group_words` breaks cues at sentence endings, pauses, character/word limits, and maximum duration while enforcing a minimum display time. Renderers emit SRT blocks or an ASS script with one Default style.

## Usage

```python
import json
from ai_whisper_srt_sync import group_words, parse_words, to_srt

words = parse_words(json.loads(open("words.json").read()))
print(to_srt(group_words(words, max_chars=42)))
```

CLI flags: `--format {srt,ass}`, `--output/-o`, `--max-chars`, `--max-words`, `--max-duration`, `--min-duration`, `--pause-threshold`, `--title`, `--font-name`, `--font-size`, `--margin-v`, and `--json` for cue statistics.

## License

Apache-2.0. See [LICENSE](LICENSE).
