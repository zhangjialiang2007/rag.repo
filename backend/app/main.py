"""RAG 后端服务入口。"""

from fastapi import FastAPI

app = FastAPI(title="RAG API")


@app.get("/health")
def health() -> dict[str, str]:
    """健康检查端点，用于确认服务可用。"""
    return {"status": "ok"}
