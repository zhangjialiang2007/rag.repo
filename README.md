# RAG 项目

前后端分离的 RAG 项目骨架。项目具体功能待补充。

## 目录结构

- `frontend/`：TypeScript + React + Vite 前端
- `backend/`：Python + FastAPI 后端
- `openspec/`：OpenSpec 规格驱动开发制品（中文）

## 本地启动

前端：

```bash
cd frontend
npm install
npm run dev
```

后端：

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -e .
uvicorn app.main:app --reload
```
