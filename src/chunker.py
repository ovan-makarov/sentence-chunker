'''Sentence-aware chunking for long text.'''

from __future__ import annotations

import argparse
import re
from pathlib import Path

_SENTENCE_BOUNDARY = re.compile(r'(?<=[.!?])\s+')
_WHITESPACE = re.compile(r'\s+')


def normalize_text(text: str) -> str:
    '''Collapse all whitespace runs into single spaces.'''
    return _WHITESPACE.sub(' ', text).strip()


def split_sentences(text: str) -> list[str]:
    '''Split text into sentences using terminal punctuation.'''
    normalized = normalize_text(text)
    if not normalized:
        return []
    parts = _SENTENCE_BOUNDARY.split(normalized)
    return [part.strip() for part in parts if part.strip()]


def _split_long_unit(unit: str, size: int) -> list[str]:
    '''Break a single oversized sentence into word-sized pieces.'''
    if len(unit) <= size:
        return [unit]
    pieces: list[str] = []
    current: list[str] = []
    current_len = 0
    for word in unit.split():
        while len(word) > size:
            if current:
                pieces.append(' '.join(current))
                current = []
                current_len = 0
            pieces.append(word[:size])
            word = word[size:]
        extra = len(word) + (1 if current else 0)
        if current and current_len + extra > size:
            pieces.append(' '.join(current))
            current = [word]
            current_len = len(word)
        else:
            current.append(word)
            current_len += extra
    if current:
        pieces.append(' '.join(current))
    return [piece for piece in pieces if piece]


def _sentence_units(text: str, size: int) -> list[str]:
    '''Return sentence units, splitting any unit longer than size.'''
    units: list[str] = []
    for sentence in split_sentences(text):
        units.extend(_split_long_unit(sentence, size))
    return units


def _tail_start(units: list[str], start: int, end: int, overlap: int, size: int) -> int:
    '''Choose the first sentence index for an overlapping next chunk.'''
    next_unit_len = len(units[end])
    chosen = end
    tail_len = 0
    for index in range(end - 1, start - 1, -1):
        candidate = len(units[index]) + (1 if tail_len else 0) + tail_len
        if candidate > overlap:
            break
        if candidate + 1 + next_unit_len > size:
            break
        chosen = index
        tail_len = candidate
    return chosen


def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    '''Split text into chunks up to size characters with sentence overlap.'''
    if size <= 0:
        raise ValueError('size must be greater than zero')
    if overlap < 0:
        raise ValueError('overlap must not be negative')
    if overlap >= size:
        raise ValueError('overlap must be smaller than size')

    units = _sentence_units(text, size)
    if not units:
        return []

    chunks: list[str] = []
    index = 0
    while index < len(units):
        current = [units[index]]
        current_len = len(units[index])
        cursor = index + 1
        while cursor < len(units):
            extra = 1 + len(units[cursor])
            if current_len + extra > size:
                break
            current.append(units[cursor])
            current_len += extra
            cursor += 1
        chunks.append(' '.join(current))
        if cursor >= len(units):
            break
        next_index = _tail_start(units, index, cursor, overlap, size)
        if next_index <= index:
            next_index = index + 1
        index = next_index
    return chunks


def build_parser() -> argparse.ArgumentParser:
    '''Create the command-line argument parser.'''
    parser = argparse.ArgumentParser(
        prog='chunker',
        description='Split text into overlapping chunks on sentence boundaries.',
    )
    parser.add_argument('path', type=Path, help='UTF-8 text file to split')
    parser.add_argument('--size', type=int, default=1200, help='maximum chunk size')
    parser.add_argument('--overlap', type=int, default=150, help='overlap in characters')
    return parser


def main(argv: list[str] | None = None) -> int:
    '''Run the chunker CLI.'''
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.size <= 0:
        parser.error('--size must be greater than zero')
    if args.overlap < 0 or args.overlap >= args.size:
        parser.error('--overlap must be non-negative and smaller than --size')

    try:
        text = args.path.read_text(encoding='utf-8')
    except OSError as exc:
        parser.exit(2, f'chunker: cannot read {args.path}: {exc}')

    chunks = chunk_text(text, size=args.size, overlap=args.overlap)
    for position, chunk in enumerate(chunks, start=1):
        if position > 1:
            print()
            print('---')
            print()
        print(chunk)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
