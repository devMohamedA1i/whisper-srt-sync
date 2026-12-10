import json

import pytest

from ai_whisper_srt_sync import format_timestamp, group_words, parse_words, to_ass, to_srt
from ai_whisper_srt_sync.cli import main


def words():
    return parse_words(
        {
            "segments": [
                {
                    "words": [
                        {"word": " Hello", "start": 0.0, "end": 0.3},
                        {"word": "world.", "start": 0.4, "end": 0.8},
                        {"word": "Next", "start": 1.0, "end": 1.3},
                        {"word": "line", "start": 1.4, "end": 2.0},
                    ]
                }
            ]
        }
    )


def test_parse_sorts_and_strips():
    assert [w.text for w in words()] == ["Hello", "world.", "Next", "line"]


def test_grouping_sentence_break():
    cues = group_words(words())
    assert cues[0].text == "Hello world."
    assert cues[1].text == "Next line"


def test_grouping_max_words():
    cues = group_words(words(), max_words=2)
    assert len(cues) == 2


def test_min_duration():
    cues = group_words(words(), min_duration=2.0)
    assert cues[0].end >= 2.0


def test_timestamps():
    assert format_timestamp(3661.234) == "01:01:01,234"
    assert format_timestamp(3661.234, ass=True) == "1:01:01.23"
    with pytest.raises(ValueError):
        format_timestamp(-1)


def test_srt_output():
    out = to_srt(group_words(words()))
    assert "00:00:00,000 --> 00:00:00,800" in out
    assert "\n2\n" in out


def test_ass_output_and_escaping():
    from ai_whisper_srt_sync import Cue

    out = to_ass([Cue(0, 1, "a {b} line")])
    assert "[V4+ Styles]" in out
    assert r"\{b\}" in out


def test_cli_file(tmp_path, capsys):
    data = {"words": [{"text": "Hello", "start": 0, "end": 1}]}
    f = tmp_path / "words.json"
    f.write_text(json.dumps(data))
    assert main([str(f)]) == 0
    assert "Hello" in capsys.readouterr().out


def test_cli_json(tmp_path, capsys):
    f = tmp_path / "words.json"
    f.write_text(json.dumps({"words": [{"text": "Hello", "start": 0, "end": 1}]}))
    assert main([str(f), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["cues"] == 1
