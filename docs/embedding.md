# Embedding 模型与参数说明

## 内置模型

| 模型 ID | 来源 | 维度 | 说明 |
|---|---|---|---|
| `bge-small-zh` | BAAI/bge-small-zh-v1.5 | 512 | 中文小模型，本地运行，无需 API Key |
| `minilm-en` | sentence-transformers/all-MiniLM-L6-v2 | 384 | 英文小模型，本地运行 |

首次使用内置模型时需下载模型文件，页面会显示加载耗时。

## 免费远程服务

| 模型 ID | 服务 | 维度 | 凭据 | 官方来源 |
|---|---|---|---|---|
| `gemini-embedding-001` | Google AI Studio | 3072 | `GEMINI_API_KEY` | https://ai.google.dev/gemini-api/docs/models/gemini-embedding-001 |
| `hf-bge-m3` | Hugging Face Inference Providers | 1024 | `HF_TOKEN` | https://huggingface.co/docs/api-inference |

免费额度与调用限制以各服务官方公告为准；凭据可通过环境变量提供，也可在单次请求中临时传入，不会被持久化。

## 请求参数

`POST /api/embed` 接收 JSON：

- `chunks`：切片数组，来自 `/api/chunk` 的返回。
- `params.model`：模型 ID。
- `params.batch_size`：批量大小，默认 32。
- `params.dimension`：输出维度，模型支持时生效。
- `params.normalize`：是否归一化，默认 true。
- `params.task_type`：`passage`（入库）或 `query`（检索），默认 `passage`。
- `params.api_key`：远程模型凭据，可选。

响应包含模型标识、实际维度、处理数量、耗时及每条记录的完整向量值。
