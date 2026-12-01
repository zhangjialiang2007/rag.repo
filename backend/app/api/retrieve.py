"""检索召回接口。"""

from fastapi import APIRouter, HTTPException

from app.core.schemas import RetrieveRequest
from app.services.retrieval import retrieve

router = APIRouter(prefix="/api", tags=["retrieval"])


@router.post("/retrieve")
def search(payload: RetrieveRequest) -> dict:
    """按向量、全文或混合模式执行召回。"""
    try:
        return retrieve(payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"检索失败：{exc}") from exc
