"""API 请求与响应数据结构。"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ChunkParams(BaseModel):
    """切片参数。"""

    separators: List[str] = Field(
        default_factory=lambda: ["\n\n", "\n", "。", "，", " "],
        description="切分分隔符，按顺序逐级切分",
    )
    chunk_size: int = Field(default=500, ge=1, description="单片最大字符数")
    overlap: int = Field(default=0, ge=0, description="相邻片段重叠字符数")
    overlap_ratio: float = Field(default=0.0, ge=0.0, lt=1.0, description="按比例计算重叠，优先于 overlap")


class ChunkOut(BaseModel):
    """单个切片结果。"""

    id: str
    text: str
    index: int
    char_start: int
    char_end: int
    page: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChunkResponse(BaseModel):
    """切片接口响应。"""

    filename: str
    total: int
    params: ChunkParams
    chunks: List[ChunkOut]


class EmbedParams(BaseModel):
    """向量化参数。"""

    model: str = "bge-small-zh"
    batch_size: int = Field(default=32, ge=1)
    dimension: Optional[int] = None
    normalize: bool = True
    task_type: str = Field(default="passage", pattern="^(passage|query)$")
    api_key: Optional[str] = Field(default=None, description="远程模型凭据，不持久化")


class EmbedRequest(BaseModel):
    """向量化请求。"""

    chunks: List[ChunkOut]
    params: EmbedParams = Field(default_factory=EmbedParams)


class EmbeddingItem(BaseModel):
    """单条向量结果。"""

    chunk_id: str
    text: str
    vector: List[float]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class EmbedResponse(BaseModel):
    """向量化接口响应。"""

    model: str
    dimension: int
    total: int
    elapsed_ms: int
    vectors: List[EmbeddingItem]


class CollectionCreate(BaseModel):
    """创建集合请求。"""

    name: str = Field(min_length=1)


class RecordIn(BaseModel):
    """写入单条记录。"""

    id: str
    text: str
    vector: List[float]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class StoreWriteIn(BaseModel):
    """写入记录请求。"""

    collection: str
    model: str
    records: List[RecordIn]
    replace: bool = True


class RetrieveRequest(BaseModel):
    """检索请求。"""

    collection: str
    mode: str = Field(default="hybrid", pattern="^(vector|text|hybrid)$")
    query: str
    model: str = "bge-small-zh"
    top_k: int = Field(default=5, ge=1)
    similarity_threshold: float = Field(default=0.0, ge=0.0, le=1.0)
    distance_metric: str = Field(default="cosine", pattern="^(cosine|inner_product|euclidean)$")
    text_algorithm: str = Field(default="bm25", pattern="^(bm25|tfidf)$")
    score_threshold: float = Field(default=0.0, ge=0.0)
    fusion: str = Field(default="rrf", pattern="^(rrf|weighted)$")
    vector_weight: float = Field(default=0.5, ge=0.0, le=1.0)
    text_weight: float = Field(default=0.5, ge=0.0, le=1.0)
    filter: Dict[str, Any] = Field(default_factory=dict)
