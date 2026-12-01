# 向量库存储结构说明

数据以 Chroma 本地持久化方式保存于 `backend/.data/chroma`，服务重启后仍可查询。

## 集合

- `GET /api/collections`：列出全部集合。
- `POST /api/collections`：JSON `{"name": "demo"}` 创建集合。
- `DELETE /api/collections/{name}`：删除集合及其全部数据。

## 记录字段

| 字段 | 说明 |
|---|---|
| `id` | 记录唯一标识，重复写入时更新原记录 |
| `text` | 切片原文 |
| `vector` | Embedding 向量 |
| `metadata` | 来源文件、页码、切片参数，以及写入时自动补充的 `model` 与 `dimension` |

## 写入

`POST /api/store/records` 接收：

```json
{
  "collection": "demo",
  "model": "bge-small-zh",
  "replace": true,
  "records": [
    {"id": "demo.md:0", "text": "...", "vector": [0.1, 0.2], "metadata": {"source_file": "demo.md"}}
  ]
}
```

写入时校验同集合内向量维度一致，不一致将返回错误。

## 查询与删除

- `GET /api/store/records?collection=demo`：读取记录。
- `GET /api/store/records?collection=demo&filter={"source_file":"demo.md"}`：按元数据过滤。
- `GET /api/store/records?collection=demo&ids=demo.md:0,demo.md:1`：按标识读取。
- `DELETE /api/store/records?collection=demo&ids=...`：按标识或 `filter` 删除。
