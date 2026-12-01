"""基于 Chroma 的本地向量库封装。"""

from typing import Any, Dict, List, Optional

from app.core.config import CHROMA_DIR
from app.core.schemas import RecordIn

_client = None

_METRIC_MAP = {
    "cosine": "cosine",
    "euclidean": "l2",
    "inner_product": "ip",
}


class StoreError(Exception):
    """存储操作失败。"""


def _get_client():
    """惰性创建持久化客户端，避免模块导入时依赖 Chroma。"""
    global _client
    if _client is None:
        import chromadb

        _client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return _client


def list_collections() -> List[str]:
    return [item.name for item in _get_client().list_collections()]


def create_collection(name: str, metric: str = "cosine") -> None:
    """创建集合，已存在时沿用原设置。"""
    space = _METRIC_MAP.get(metric, "cosine")
    _get_client().get_or_create_collection(name=name, metadata={"hnsw:space": space})


def delete_collection(name: str) -> None:
    try:
        _get_client().delete_collection(name=name)
    except Exception as exc:
        if "does not exist" in str(exc) or "not found" in str(exc).lower():
            raise StoreError(f"集合不存在：{name}") from exc
        raise


def _collection(name: str, metric: str = "cosine"):
    return _get_client().get_or_create_collection(
        name=name,
        metadata={"hnsw:space": _METRIC_MAP.get(metric, "cosine")},
    )


def write_records(name: str, model: str, records: List[RecordIn], replace: bool = True) -> int:
    """写入记录并校验向量维度一致性。"""
    if not records:
        return 0
    collection = _collection(name)

    existing = collection.get(limit=1, include=["embeddings"])
    embeddings = existing.get("embeddings") if existing else None
    if embeddings is not None and len(embeddings) > 0:
        expected = len(embeddings[0])
        for record in records:
            if len(record.vector) != expected:
                raise StoreError(f"向量维度不一致：集合期望 {expected}，实际 {len(record.vector)}")

    ids = [record.id for record in records]
    documents = [record.text for record in records]
    embeddings = [record.vector for record in records]
    metadatas = [
        {**record.metadata, "model": model, "dimension": len(record.vector)}
        for record in records
    ]

    if replace:
        collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)
    else:
        collection.add(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)
    return len(records)


def get_records(
    name: str,
    ids: Optional[List[str]] = None,
    where: Optional[Dict[str, Any]] = None,
    limit: int = 100,
) -> List[Dict[str, Any]]:
    """按 ID 或元数据条件读取记录。"""
    kwargs: Dict[str, Any] = {
        "include": ["documents", "embeddings", "metadatas"],
        "limit": limit,
    }
    if ids:
        kwargs["ids"] = ids
    if where:
        kwargs["where"] = where
    result = _collection(name).get(**kwargs)
    items = []
    for index, record_id in enumerate(result.get("ids", [])):
        vector = result["embeddings"][index]
        if hasattr(vector, "tolist"):
            vector = vector.tolist()
        items.append(
            {
                "id": record_id,
                "text": result["documents"][index],
                "vector": vector,
                "metadata": result["metadatas"][index] or {},
            }
        )
    return items


def delete_records(
    name: str,
    ids: Optional[List[str]] = None,
    where: Optional[Dict[str, Any]] = None,
) -> None:
    """按 ID 或元数据条件删除记录。"""
    if not ids and not where:
        raise StoreError("删除记录需要指定 ids 或 where")
    kwargs: Dict[str, Any] = {}
    if ids:
        kwargs["ids"] = ids
    if where:
        kwargs["where"] = where
    _collection(name).delete(**kwargs)
