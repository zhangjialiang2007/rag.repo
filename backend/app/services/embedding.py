"""Embedding 模型注册表与统一调用接口。"""

import os
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.core.schemas import EmbedParams


@dataclass(frozen=True)
class ModelSpec:
    """模型元数据。"""

    kind: str
    provider: str
    model_id: str
    dimension: int
    description: str


MODEL_REGISTRY: Dict[str, ModelSpec] = {
    "bge-small-zh": ModelSpec(
        "local", "sentence-transformers", "BAAI/bge-small-zh-v1.5", 512, "中文小模型，内置运行"
    ),
    "minilm-en": ModelSpec(
        "local", "sentence-transformers", "sentence-transformers/all-MiniLM-L6-v2", 384, "英文小模型，内置运行"
    ),
    "gemini-embedding-001": ModelSpec(
        "remote", "google", "models/gemini-embedding-001", 3072, "Google Gemini，免费层需 API Key"
    ),
    "hf-bge-m3": ModelSpec(
        "remote", "huggingface", "BAAI/bge-m3", 1024, "Hugging Face 推理服务，免费层需 Token"
    ),
}


class EmbeddingError(Exception):
    """向量化失败。"""


def list_models() -> List[Dict[str, Any]]:
    """返回可供页面选择的模型列表。"""
    return [
        {
            "id": key,
            "kind": spec.kind,
            "provider": spec.provider,
            "dimension": spec.dimension,
            "description": spec.description,
        }
        for key, spec in MODEL_REGISTRY.items()
    ]


def _embed_local(spec: ModelSpec, texts: List[str], params: EmbedParams) -> List[List[float]]:
    """使用本地 sentence-transformers 模型向量化。"""
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise EmbeddingError("未安装 sentence-transformers，请先安装项目依赖") from exc

    model = SentenceTransformer(spec.model_id)
    prepared = texts
    if params.task_type == "query" and "bge" in spec.model_id.lower():
        prepared = ["为这个句子生成表示以用于检索相关文章：" + text for text in texts]

    vectors = model.encode(
        prepared,
        batch_size=params.batch_size,
        normalize_embeddings=params.normalize,
        show_progress_bar=False,
    )
    return [vector.tolist() for vector in vectors]


def _embed_gemini(texts: List[str], params: EmbedParams, api_key: Optional[str]) -> List[List[float]]:
    """调用 Google Gemini Embedding API。"""
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise EmbeddingError("Gemini 模型需要 GEMINI_API_KEY 环境变量或请求中传入 api_key")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-001:embedContent?key={key}"
    task = "RETRIEVAL_QUERY" if params.task_type == "query" else "RETRIEVAL_DOCUMENT"
    import httpx

    vectors: List[List[float]] = []
    with httpx.Client(timeout=60) as client:
        for text in texts:
            payload: Dict[str, Any] = {
                "model": "models/gemini-embedding-001",
                "content": {"parts": [{"text": text}]},
                "taskType": task,
            }
            if params.dimension:
                payload["outputDimensionality"] = params.dimension
            response = client.post(url, json=payload)
            if response.status_code != 200:
                raise EmbeddingError(f"Gemini 调用失败：{response.status_code} {response.text[:200]}")
            vectors.append(response.json()["embedding"]["values"])
    return vectors


def _embed_huggingface(texts: List[str], api_key: Optional[str]) -> List[List[float]]:
    """调用 Hugging Face Inference Providers。"""
    token = api_key or os.getenv("HF_TOKEN")
    if not token:
        raise EmbeddingError("Hugging Face 模型需要 HF_TOKEN 环境变量或请求中传入 api_key")

    import httpx

    url = "https://router.huggingface.co/hf-inference/models/BAAI/bge-m3"
    with httpx.Client(timeout=60) as client:
        response = client.post(
            url,
            headers={"Authorization": f"Bearer {token}"},
            json={"inputs": texts},
        )
    if response.status_code != 200:
        raise EmbeddingError(f"Hugging Face 调用失败：{response.status_code} {response.text[:200]}")
    return response.json()


@dataclass
class EmbedResult:
    """向量化结果。"""

    vectors: List[List[float]]
    model: str
    dimension: int
    elapsed_ms: int


def embed_texts(texts: List[str], params: EmbedParams, api_key: Optional[str] = None) -> EmbedResult:
    """将文本列表转换为向量并校验结果一致性。"""
    spec = MODEL_REGISTRY.get(params.model)
    if not spec:
        available = ", ".join(MODEL_REGISTRY)
        raise EmbeddingError(f"未知模型：{params.model}，可用模型：{available}")

    started = time.perf_counter()
    if spec.kind == "local":
        vectors = _embed_local(spec, texts, params)
    elif spec.provider == "google":
        vectors = _embed_gemini(texts, params, api_key)
    else:
        vectors = _embed_huggingface(texts, api_key)

    if len(vectors) != len(texts):
        raise EmbeddingError(f"向量数量 {len(vectors)} 与输入数量 {len(texts)} 不一致")
    dimension = params.dimension or (len(vectors[0]) if vectors else spec.dimension)
    for vector in vectors:
        if len(vector) != dimension:
            raise EmbeddingError(f"向量维度不一致：期望 {dimension}，实际 {len(vector)}")

    return EmbedResult(
        vectors=vectors,
        model=params.model,
        dimension=dimension,
        elapsed_ms=int((time.perf_counter() - started) * 1000),
    )
