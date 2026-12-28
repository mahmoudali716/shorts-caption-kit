"""Offline subtitle helpers for Arabic and multilingual short videos (Python 3.10+)."""
from __future__ import annotations
import argparse
import json
import math
import re
from pathlib import Path


def milliseconds(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('Times must be numbers in seconds')
    if not math.isfinite(value) or value < 0:
        raise ValueError('Times must be finite and nonnegative')
    return round(value * 1000)


def wrap_text(text, width=32):
    """Wrap at spaces without reversing Arabic or modifying punctuation."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError('Each cue needs nonempty text')
    words = text.split()
    lines, line = [], ''
    for word in words:
        if line and len(line) + len(word) + 1 > width:
            lines.append(line)
            line = word
        else:
            line = (line + ' ' + word).strip()
    if line:
        lines.append(line)
    return '\n'.join(lines)


def validate(cues):
    if not isinstance(cues, list) or not cues:
        raise ValueError('Input must be a nonempty JSON array of cues')
    result, previous_end = [], 0
    for index, cue in enumerate(cues, 1):
        if not isinstance(cue, dict):
            raise ValueError(f'Cue {index}: expected an object')
        try:
            start, end = milliseconds(cue['start']), milliseconds(cue['end'])
            text = cue['text']
        except KeyError as error:
            raise ValueError(f'Cue {index}: missing {error.args[0]}') from error
        if end <= start:
            raise ValueError(f'Cue {index}: end must be after start after millisecond rounding')
        if start < previous_end:
            raise ValueError(f'Cue {index}: overlapping or out-of-order timing')
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f'Cue {index}: text must be nonempty')
        result.append((start, end, text))
        previous_end = end
    return result


def stamp(ms, separator=','):
    hours, remainder = divmod(ms, 3600000)
    minutes, remainder = divmod(remainder, 60000)
    seconds, millis = divmod(remainder, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02}{separator}{millis:03}'


def render(cues, output_format='srt', width=32):
    if output_format not in ('srt', 'vtt'):
        raise ValueError('Format must be srt or vtt')
    if width < 1:
        raise ValueError('Line width must be positive')
    blocks = []
    for i, (start, end, text) in enumerate(validate(cues), 1):
        wrapped = wrap_text(text, width)
        if output_format == 'vtt':
            # Escape WebVTT markup so a subtitle remains literal text.
            wrapped = wrapped.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        separator = '.' if output_format == 'vtt' else ','
        blocks.append(f'{i}\n{stamp(start, separator)} --> {stamp(end, separator)}\n{wrapped}')
    prefix = 'WEBVTT\n\n' if output_format == 'vtt' else ''
    return prefix + '\n\n'.join(blocks) + '\n'


def draft_cues(text, duration):
    """Even timing is a draft, not speech alignment."""
    duration_ms = milliseconds(duration)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        raise ValueError('The script must contain at least one nonempty line')
    if duration_ms < len(lines):
        raise ValueError('Duration must allow at least 1ms per cue')
    return [dict(start=round(i * duration_ms / len(lines)) / 1000,
                 end=round((i + 1) * duration_ms / len(lines)) / 1000, text=line)
            for i, line in enumerate(lines)]


def lint(cues, max_cps=20, max_lines=2, width=32):
    warnings = []
    for i, (start, end, text) in enumerate(validate(cues), 1):
        if len(re.sub(r'\s', '', text)) / ((end - start) / 1000) > max_cps:
            warnings.append(f'Cue {i}: reading speed exceeds {max_cps:g} characters/second')
        if len(wrap_text(text, width).splitlines()) > max_lines:
            warnings.append(f'Cue {i}: more than {max_lines} lines at width {width}')
        if any(len(word) > width for word in text.split()):
            warnings.append(f'Cue {i}: a word exceeds the line width')
    return warnings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    draft = sub.add_parser('draft', help='One script line per cue, with approximate even timing')
    draft.add_argument('input', type=Path)
    draft.add_argument('output', type=Path)
    draft.add_argument('--duration', type=float, required=True, help='Full video duration in seconds')
    convert = sub.add_parser('convert', help='Convert explicitly timed JSON cues into SRT or VTT')
    convert.add_argument('input', type=Path)
    convert.add_argument('output', type=Path)
    convert.add_argument('--format', choices=['srt', 'vtt'], default='srt')
    convert.add_argument('--width', type=int, default=32)
    check = sub.add_parser('lint', help='Check timing and flag readability issues')
    check.add_argument('input', type=Path)
    check.add_argument('--max-cps', type=float, default=20)
    check.add_argument('--width', type=int, default=32)
    args = parser.parse_args(argv)
    try:
        if args.command == 'draft':
            data = draft_cues(args.input.read_text(encoding='utf-8-sig'), args.duration)
            args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print('Draft saved. Review and adjust times against the audio before publishing.')
        else:
            data = json.loads(args.input.read_text(encoding='utf-8-sig'))
            if args.command == 'convert':
                args.output.write_text(render(data, args.format, args.width), encoding='utf-8')
                print(f'Saved {args.output}')
            else:
                if args.max_cps <= 0 or not math.isfinite(args.max_cps) or args.width < 1:
                    raise ValueError('Reading speed and width must be positive')
                warnings = lint(data, args.max_cps, width=args.width)
                for warning in warnings:
                    print(warning)
                if warnings:
                    return 1
                print('Timing and readability checks passed. Listen and review the captions before publishing.')
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, f'Error: {error}\n')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
