"""向量化接口。"""

from fastapi import APIRouter, HTTPException

from app.core.schemas import EmbedRequest, EmbedResponse, EmbeddingItem
from app.services.embedding import EmbeddingError, embed_texts, list_models

router = APIRouter(prefix="/api", tags=["embedding"])


@router.get("/models")
def get_models() -> dict:
    """列出可用 Embedding 模型。"""
    return {"models": list_models()}


@router.post("/embed", response_model=EmbedResponse)
def create_embeddings(payload: EmbedRequest) -> EmbedResponse:
    """对切片文本执行向量化并返回完整向量。"""
    texts = [chunk.text for chunk in payload.chunks]
    try:
        result = embed_texts(texts, payload.params, payload.params.api_key)
    except EmbeddingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    items = [
        EmbeddingItem(
            chunk_id=chunk.id,
            text=chunk.text,
            vector=vector,
            metadata=chunk.metadata,
        )
        for chunk, vector in zip(payload.chunks, result.vectors)
    ]
    return EmbedResponse(
        model=result.model,
        dimension=result.dimension,
        total=len(items),
        elapsed_ms=result.elapsed_ms,
        vectors=items,
    )
