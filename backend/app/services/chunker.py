"""文本切片引擎：分隔符优先、长度兜底、重叠后置。"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from app.core.schemas import ChunkOut, ChunkParams


@dataclass
class _Range:
    """文本区间，使用全局字符偏移。"""

    start: int
    end: int


def _split_range(text: str, span: _Range, separator: str) -> List[_Range]:
    """在单个区间内按分隔符切分，丢弃分隔符本身。"""
    segment = text[span.start:span.end]
    parts: List[_Range] = []
    cursor = 0
    while True:
        idx = segment.find(separator, cursor)
        if idx < 0:
            if cursor < len(segment):
                parts.append(_Range(span.start + cursor, span.end))
            break
        if idx > cursor:
            parts.append(_Range(span.start + cursor, span.start + idx))
        cursor = idx + len(separator)
    return parts


def _segment(text: str, separators: List[str]) -> List[_Range]:
    """按分隔符顺序逐级切分。"""
    ranges = [_Range(0, len(text))]
    for separator in separators:
        if not separator:
            continue
        next_ranges: List[_Range] = []
        for span in ranges:
            next_ranges.extend(_split_range(text, span, separator))
        ranges = next_ranges
    return ranges


def _page_at(offset: int, page_offsets: Optional[List[int]]) -> Optional[int]:
    """根据字符偏移定位页码（从 1 开始）。"""
    if not page_offsets:
        return None
    page = 0
    for start in page_offsets:
        if start <= offset:
            page += 1
        else:
            break
    return page or None


def chunk_text(
    text: str,
    params: ChunkParams,
    page_offsets: Optional[List[int]] = None,
) -> List[ChunkOut]:
    """按参数切片并返回带元数据的片段。"""
    overlap = params.overlap
    if params.overlap_ratio > 0:
        overlap = int(params.chunk_size * params.overlap_ratio)
    overlap = min(overlap, params.chunk_size - 1)
    step = params.chunk_size - overlap

    chunks: List[ChunkOut] = []
    for span in _segment(text, params.separators):
        if span.end <= span.start:
            continue
        if span.end - span.start <= params.chunk_size:
            pieces = [span]
        else:
            pieces = []
            cursor = span.start
            while cursor < span.end:
                end = min(cursor + params.chunk_size, span.end)
                pieces.append(_Range(cursor, end))
                if end == span.end:
                    break
                cursor += step

        for piece in pieces:
            metadata: Dict[str, Any] = {
                "separators": params.separators,
                "chunk_size": params.chunk_size,
                "overlap": overlap,
                "overlap_ratio": params.overlap_ratio,
            }
            chunks.append(
                ChunkOut(
                    id=f"{len(chunks)}",
                    text=text[piece.start:piece.end],
                    index=len(chunks),
                    char_start=piece.start,
                    char_end=piece.end,
                    page=_page_at(piece.start, page_offsets),
                    metadata=metadata,
                )
            )
    return chunks
