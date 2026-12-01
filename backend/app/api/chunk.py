"""文档切片接口。"""

import json
import shutil
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.core.config import UPLOAD_DIR
from app.core.schemas import ChunkParams, ChunkResponse
from app.services.chunker import chunk_text
from app.services.document_parser import DocumentParseError, extract_text

router = APIRouter(prefix="/api", tags=["chunk"])


@router.post("/chunk", response_model=ChunkResponse)
async def create_chunks(
    file: UploadFile = File(...),
    separators: str = Form('["\\n\\n"]'),
    chunk_size: int = Form(500),
    overlap: int = Form(0),
    overlap_ratio: float = Form(0.0),
) -> ChunkResponse:
    """上传文件并按参数返回切片列表。"""
    try:
        parsed_separators = json.loads(separators)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="separators 必须是 JSON 数组字符串") from exc

    params = ChunkParams(
        separators=parsed_separators,
        chunk_size=chunk_size,
        overlap=overlap,
        overlap_ratio=overlap_ratio,
    )

    filename = Path(file.filename or "upload").name
    target = UPLOAD_DIR / filename
    with target.open("wb") as output:
        shutil.copyfileobj(file.file, output)

    try:
        text, page_offsets = extract_text(target)
    except DocumentParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    chunks = chunk_text(text, params, page_offsets)
    for chunk in chunks:
        chunk.id = f"{filename}:{chunk.index}"
        chunk.metadata["source_file"] = filename
    return ChunkResponse(filename=filename, total=len(chunks), params=params, chunks=chunks)
