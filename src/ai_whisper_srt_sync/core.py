"""Convert word-level timestamps into paced SRT and ASS cues."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Word:
    text: str
    start: float
    end: float


@dataclass(frozen=True, slots=True)
class Cue:
    start: float
    end: float
    text: str

    def to_dict(self):
        return {"start": self.start, "end": self.end, "text": self.text}


def parse_words(data):
    words = []
    if isinstance(data, dict):
        raw_words = data.get("words") or []
        if not raw_words:
            for segment in data.get("segments") or []:
                raw_words.extend(segment.get("words") or [])
    else:
        raw_words = data
    for item in raw_words:
        text = str(item.get("text", item.get("word", ""))).strip()
        if not text:
            continue
        start = float(item.get("start", 0.0))
        end = float(item.get("end", start))
        if end < start:
            raise ValueError("word end must not be before start")
        words.append(Word(text, start, end))
    words.sort(key=lambda w: (w.start, w.end))
    return words


def group_words(
    words, max_chars=42, max_words=12, max_duration=7.0, pause_threshold=0.6, min_duration=0.8
):
    cues = []
    current = []

    def flush():
        if not current:
            return
        start = current[0].start
        end = max(current[-1].end, start + min_duration)
        text = " ".join(w.text for w in current)
        text = re.sub(r"\s+([,.!?;:])", r"\1", text)
        cues.append(Cue(start, end, text))

    for word in words:
        if current:
            joined = " ".join(w.text for w in current + [word])
            duration = word.end - current[0].start
            pause = word.start - current[-1].end
            previous = current[-1].text
            sentence_end = previous.endswith((".", "!", "?"))
            if (
                len(joined) > max_chars
                or len(current) + 1 > max_words
                or duration > max_duration
                or pause >= pause_threshold
                or sentence_end
            ):
                flush()
                current = []
        current.append(word)
    flush()
    return cues


def format_timestamp(seconds, ass=False):
    if seconds < 0:
        raise ValueError("timestamp must not be negative")
    total_ms = int(round(seconds * 1000))
    hours, rem = divmod(total_ms, 3600000)
    minutes, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    if ass:
        centis = ms // 10
        return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def to_srt(cues):
    blocks = []
    for i, cue in enumerate(cues, 1):
        blocks.append(
            f"{i}\n{format_timestamp(cue.start)} --> {format_timestamp(cue.end)}\n{cue.text}\n"
        )
    return "\n".join(blocks).strip() + ("\n" if blocks else "")


def _ass_escape(text):
    return text.replace("\\", "\\\\").replace("{", r"\{").replace("}", r"\}").replace("\n", "\\N")


def to_ass(cues, title="Subtitles", font_name="Arial", font_size=22, margin_v=24):
    lines = [
        "[Script Info]",
        f"Title: {title}",
        "ScriptType: v4.00+",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,"
        + ",".join(
            [
                font_name,
                str(font_size),
                "&H00FFFFFF",
                "&H0000FFFF",
                "&H00000000",
                "&H64000000",
                "0",
                "0",
                "0",
                "0",
                "100",
                "100",
                "0",
                "0",
                "1",
                "2",
                "0",
                "2",
                "10",
                "10",
                str(margin_v),
                "1",
            ]
        ),
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for cue in cues:
        lines.append(
            f"Dialogue: 0,{format_timestamp(cue.start, True)},"
            f"{format_timestamp(cue.end, True)},Default,,0,0,0,,"
            f"{_ass_escape(cue.text)}"
        )
    return "\n".join(lines) + "\n"
