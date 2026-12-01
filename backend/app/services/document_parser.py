"""按文件类型抽取文档纯文本。"""

from pathlib import Path
from typing import List, Optional, Tuple

from docx import Document
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}


class DocumentParseError(Exception):
    """文档无法解析。"""


def extract_text(path: Path) -> Tuple[str, Optional[List[int]]]:
    """返回抽取文本与 PDF 每页起始字符偏移（非 PDF 为 None）。"""
    suffix = path.suffix.lower()
    if suffix == ".doc":
        raise DocumentParseError("不支持旧版 .doc 二进制格式，请另存为 .docx 后重试")
    if suffix not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise DocumentParseError(f"不支持的文件格式：{suffix}。支持格式：{supported}")

    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="replace"), None

    if suffix == ".pdf":
        reader = PdfReader(str(path))
        parts: List[str] = []
        offsets: List[int] = []
        total = 0
        for page in reader.pages:
            text = page.extract_text() or ""
            offsets.append(total)
            parts.append(text)
            total += len(text)
        return "".join(parts), offsets

    document = Document(str(path))
    lines = [paragraph.text for paragraph in document.paragraphs]
    return "\n".join(lines), None
