# Shorts Caption Kit

A small, offline Python tool for Arabic and multilingual short-video captions. No account, cloud API, paid service, or third-party package is required. Python 3.10 or newer.

## What it does

- Makes a draft timing sheet from one script line per cue.
- Converts reviewed timing sheets into UTF-8 SRT or WebVTT.
- Flags overlapping cues, empty captions, fast reading speeds, and long lines.
- Keeps Arabic text in its original logical order. Your video editor/player controls right-to-left display and font rendering.

## Quick start

Download the repository, open a terminal in its folder, then run:

```sh
python captionkit.py draft script-ar.txt cues-ar.json --duration 9
python captionkit.py lint cues-ar.json
python captionkit.py convert cues-ar.json captions-ar.srt
python captionkit.py convert cues-ar.json captions-ar.vtt --format vtt
```

On Windows, use `py` instead of `python` if needed. A lint exit code of 1 means readability warnings, 2 means invalid input or an I/O error, and 0 means the automated checks passed.

**Draft timings are evenly distributed, not synchronized to speech. Listen to the audio and edit the JSON times before publishing.** This tool does not transcribe, translate, generate voices, or remove the need for editorial review.

## Timing format

Times are seconds, rounded to the nearest millisecond. Cues must be ordered and must not overlap. Gaps are allowed.

```json
[
  {"start": 0, "end": 2.5, "text": "سمعت صوت غريب ورا الباب."},
  {"start": 2.7, "end": 5, "text": "استني، متفتحش دلوقتي!"}
]
```

`--width 32` controls wrapping in `convert` and `lint`. Long unbroken words are not split. The default lint speed is 20 non-space characters per second and is a configurable warning threshold, not a language-specific accessibility standard. Use `lint --max-cps 15` for a stricter check. Combining marks and emoji are counted as Python characters, not visual glyphs.

## بالعربي

أداة بسيطة لترجمات الفيديو، بتشتغل على جهازك من غير تسجيل أو إنترنت. اكتب كل جملة في سطر، واعمل ملف توقيت مبدئي. راجع التوقيت مع الصوت وعدله في ملف JSON، وبعد كده صدّر SRT أو VTT. الأداة لا تولّد صوت ولا تضبط الكلام على الصوت تلقائياً.

## Tests

```sh
python -m unittest discover -s . -v
```

## Contributing

Bug reports and small pull requests are welcome. Include a minimal example with invented or nonprivate text and a test for behavior changes. Please do not submit personal scripts, credentials, private channel assets, or API keys.

## Roadmap

- Import existing SRT files for checks.
- Add optional scene labels and shot-list exports.
- Add more tests for mixed Arabic/Latin text.

This is an early-stage utility. There is no claim of existing users, adoption, or eligibility for any sponsorship program.

## License

MIT. See LICENSE.
