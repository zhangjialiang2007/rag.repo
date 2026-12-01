"""RAG 后端服务入口。"""

from fastapi import FastAPI

from app.api import chunk, embed, retrieve, store

app = FastAPI(title="RAG API")
app.include_router(chunk.router)
app.include_router(embed.router)
app.include_router(store.router)
app.include_router(retrieve.router)


@app.get("/health")
def health() -> dict[str, str]:
    """健康检查端点，用于确认服务可用。"""
    return {"status": "ok"}
