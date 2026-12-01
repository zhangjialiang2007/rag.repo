"""向量库存储接口。"""

import json
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query

from app.core.schemas import CollectionCreate, StoreWriteIn
from app.services.vector_store import (
    StoreError,
    create_collection,
    delete_collection,
    delete_records,
    get_records,
    list_collections,
    write_records,
)

router = APIRouter(prefix="/api", tags=["store"])


def _parse_filter(raw: Optional[str]) -> Optional[Dict[str, Any]]:
    """解析元数据过滤条件。"""
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="filter 必须是 JSON 对象字符串") from exc


@router.get("/collections")
def get_collections() -> dict:
    return {"collections": list_collections()}


@router.post("/collections")
def add_collection(payload: CollectionCreate) -> dict:
    create_collection(payload.name)
    return {"name": payload.name}


@router.delete("/collections/{name}")
def remove_collection(name: str) -> dict:
    try:
        delete_collection(name)
    except StoreError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"name": name, "deleted": True}


@router.post("/store/records")
def add_records(payload: StoreWriteIn) -> dict:
    try:
        count = write_records(payload.collection, payload.model, payload.records, payload.replace)
    except StoreError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"collection": payload.collection, "written": count}


@router.get("/store/records")
def read_records(
    collection: str,
    ids: Optional[str] = None,
    filter: Optional[str] = None,
    limit: int = Query(default=100, ge=1),
) -> dict:
    id_list: Optional[List[str]] = ids.split(",") if ids else None
    try:
        records = get_records(collection, id_list, _parse_filter(filter), limit)
    except StoreError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"collection": collection, "total": len(records), "records": records}


@router.delete("/store/records")
def remove_records(
    collection: str,
    ids: Optional[str] = None,
    filter: Optional[str] = None,
) -> dict:
    id_list: Optional[List[str]] = ids.split(",") if ids else None
    try:
        delete_records(collection, id_list, _parse_filter(filter))
    except StoreError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"collection": collection, "deleted": True}
