# 检索召回参数说明

`POST /api/retrieve` 接收 JSON，按 `mode` 选择召回方式。

## 通用参数

| 参数 | 默认值 | 说明 |
|---|---|---|
| `collection` | 必填 | 目标集合 |
| `mode` | `hybrid` | `vector` / `text` / `hybrid` |
| `query` | 必填 | 查询文本，向量与混合模式会自动向量化 |
| `model` | `bge-small-zh` | 查询文本使用的 Embedding 模型 |
| `top_k` | 5 | 返回条数 |
| `filter` | `{}` | 元数据过滤条件，如 `{"source_file":"demo.md"}` |

## 向量匹配

- `similarity_threshold`：相似度阈值，默认 0，低于阈值的记录被过滤。
- `distance_metric`：`cosine` / `inner_product` / `euclidean`，默认 `cosine`。

## 全文匹配

- `text_algorithm`：`bm25`（默认）或 `tfidf`。
- `score_threshold`：评分阈值，默认 0。

## 混合匹配

- `fusion`：`rrf`（默认，Reciprocal Rank Fusion）或 `weighted`。
- `vector_weight` / `text_weight`：加权融合时的两路权重，默认各 0.5。

## 返回结果

每条结果包含 `id`、`text`、`metadata`、`vector_score`、`text_score` 与 `fused_score`，便于对比不同策略的召回效果。
