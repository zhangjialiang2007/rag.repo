"""检索召回服务：向量匹配、全文匹配与混合匹配。"""

import math
import re
from typing import Any, Dict, List, Optional

from app.core.schemas import RetrieveRequest
from app.services.embedding import EmbedParams, embed_texts
from app.services.vector_store import _collection, get_records


def _tokenize(text: str) -> List[str]:
    """中英文混合分词：中文按字，英文与数字按词。"""
    return re.findall(r"[\u4e00-\u9fa5]|[a-z0-9]+", text.lower())


def _bm25_scores(corpus: List[List[str]], query: List[str], k1: float = 1.5, b: float = 0.75) -> List[float]:
    """Okapi BM25 评分，作为全文检索的默认算法。"""
    total = len(corpus)
    if total == 0:
        return []
    avg_length = sum(len(doc) for doc in corpus) / total
    doc_freq: Dict[str, int] = {}
    for doc in corpus:
        for term in set(doc):
            doc_freq[term] = doc_freq.get(term, 0) + 1

    scores: List[float] = []
    for doc in corpus:
        term_freq: Dict[str, int] = {}
        for term in doc:
            term_freq[term] = term_freq.get(term, 0) + 1
        score = 0.0
        for term in query:
            if term not in term_freq:
                continue
            frequency = doc_freq.get(term, 0)
            inverse = math.log((total - frequency + 0.5) / (frequency + 0.5) + 1)
            count = term_freq[term]
            denominator = count + k1 * (1 - b + b * len(doc) / avg_length)
            score += inverse * (count * (k1 + 1)) / denominator
        scores.append(score)
    return scores


def _tfidf_scores(corpus: List[List[str]], query: List[str]) -> List[float]:
    """TF-IDF 余弦相似度，作为全文检索的可选算法。"""
    total = len(corpus)
    if total == 0:
        return []
    doc_freq: Dict[str, int] = {}
    for doc in corpus:
        for term in set(doc):
            doc_freq[term] = doc_freq.get(term, 0) + 1

    query_freq: Dict[str, int] = {}
    for term in query:
        query_freq[term] = query_freq.get(term, 0) + 1
    query_vector = {
        term: (count / len(query)) * math.log(total / (1 + doc_freq.get(term, 0)))
        for term, count in query_freq.items()
    } if query else {}

    scores: List[float] = []
    for doc in corpus:
        term_freq: Dict[str, int] = {}
        for term in doc:
            term_freq[term] = term_freq.get(term, 0) + 1
        vector = {
            term: (count / len(doc)) * math.log(total / (1 + doc_freq.get(term, 0)))
            for term, count in term_freq.items()
        } if doc else {}
        dot = sum(query_vector[term] * vector.get(term, 0.0) for term in query_vector)
        query_norm = math.sqrt(sum(value * value for value in query_vector.values()))
        doc_norm = math.sqrt(sum(value * value for value in vector.values()))
        scores.append(dot / (query_norm * doc_norm) if query_norm and doc_norm else 0.0)
    return scores


def _item(record: Dict[str, Any], vector_score: float = 0.0, text_score: float = 0.0) -> Dict[str, Any]:
    """构造统一的召回结果条目。"""
    return {
        "id": record["id"],
        "text": record["text"],
        "metadata": record.get("metadata", {}),
        "vector_score": vector_score,
        "text_score": text_score,
        "fused_score": max(vector_score, text_score),
    }


def _vector_search(request: RetrieveRequest, query_vector: List[float]) -> List[Dict[str, Any]]:
    """在集合中执行向量相似度检索。"""
    kwargs: Dict[str, Any] = {
        "query_embeddings": [query_vector],
        "n_results": request.top_k,
        "include": ["documents", "metadatas", "distances"],
    }
    if request.filter:
        kwargs["where"] = request.filter
    result = _collection(request.collection).query(**kwargs)

    items: List[Dict[str, Any]] = []
    for index, record_id in enumerate(result["ids"][0]):
        score = 1.0 - result["distances"][0][index]
        if score < request.similarity_threshold:
            continue
        record = {
            "id": record_id,
            "text": result["documents"][0][index],
            "metadata": result["metadatas"][0][index] or {},
        }
        items.append(_item(record, vector_score=score))
    return items


def _text_search(request: RetrieveRequest, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """执行全文检索，默认 BM25，可选 TF-IDF。"""
    corpus = [_tokenize(record["text"]) for record in records]
    query = _tokenize(request.query)
    if request.text_algorithm == "bm25":
        scores = _bm25_scores(corpus, query)
    else:
        scores = _tfidf_scores(corpus, query)

    ranked = sorted(zip(records, scores), key=lambda pair: -pair[1])
    items: List[Dict[str, Any]] = []
    for record, score in ranked[: request.top_k]:
        if score < request.score_threshold:
            continue
        items.append(_item(record, text_score=float(score)))
    return items


def _fuse(request: RetrieveRequest, vector_items: List[Dict[str, Any]], text_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """融合两路召回结果，支持 RRF 与加权分数。"""
    details: Dict[str, Dict[str, Any]] = {}
    for item in vector_items:
        details[item["id"]] = item
    for item in text_items:
        if item["id"] in details:
            details[item["id"]]["text_score"] = item["text_score"]
        else:
            details[item["id"]] = item

    scores: Dict[str, float] = {}
    if request.fusion == "rrf":
        constant = 60
        for items in (vector_items, text_items):
            for rank, item in enumerate(items, start=1):
                scores[item["id"]] = scores.get(item["id"], 0.0) + 1.0 / (constant + rank)
    else:
        def normalized(items: List[Dict[str, Any]], key: str) -> Dict[str, float]:
            maximum = max((item[key] for item in items), default=0.0)
            return {item["id"]: item[key] / maximum if maximum else 0.0 for item in items}

        vector_map = normalized(vector_items, "vector_score")
        text_map = normalized(text_items, "text_score")
        for record_id in set(vector_map) | set(text_map):
            scores[record_id] = (
                request.vector_weight * vector_map.get(record_id, 0.0)
                + request.text_weight * text_map.get(record_id, 0.0)
            )

    results: List[Dict[str, Any]] = []
    for record_id, score in sorted(scores.items(), key=lambda pair: -pair[1])[: request.top_k]:
        item = dict(details[record_id])
        item["fused_score"] = score
        results.append(item)
    return results


def retrieve(request: RetrieveRequest) -> Dict[str, Any]:
    """按指定模式执行召回。"""
    records = get_records(request.collection, where=request.filter, limit=1000)
    vector_items: List[Dict[str, Any]] = []
    text_items: List[Dict[str, Any]] = []

    if request.mode in ("vector", "hybrid"):
        embedding = embed_texts(
            [request.query],
            EmbedParams(model=request.model, task_type="query", normalize=True),
        )
        vector_items = _vector_search(request, embedding.vectors[0])

    if request.mode in ("text", "hybrid"):
        text_items = _text_search(request, records)

    if request.mode == "vector":
        results = vector_items
    elif request.mode == "text":
        results = text_items
    else:
        results = _fuse(request, vector_items, text_items)

    return {
        "mode": request.mode,
        "collection": request.collection,
        "total": len(results),
        "results": results,
    }
