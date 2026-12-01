# RAG 项目

前后端分离的 RAG 项目骨架。项目具体功能待补充。

## 目录结构

- `frontend/`：TypeScript + React + Vite 前端
- `backend/`：Python + FastAPI 后端
- `openspec/`：OpenSpec 规格驱动开发制品（中文）

## 本地启动

双击根目录下的批处理文件即可操作：

| 文件 | 作用 |
|---|---|
| `start.bat` | 一键启动前后端 |
| `rag.bat` | 菜单：启动 / 重启前端 / 重启后端 / 停止 |
| `restart-frontend.bat` | 重启前端 |
| `restart-backend.bat` | 重启后端 |
| `stop.bat` | 停止前后端 |

启动后访问 http://localhost:5173，后端 API 位于 http://127.0.0.1:8000。首次运行会自动创建虚拟环境并安装依赖。

核心逻辑在 `start.ps1`，也可用命令行调用，例如 `powershell -File start.ps1 restart-backend`。
