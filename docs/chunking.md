# 文档切片参数说明

`POST /api/chunk` 以 multipart 方式接收文件与切片参数。

## 请求参数

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `file` | 文件 | 必填 | 支持 txt、md、pdf、docx；旧版 `.doc` 需另存为 `.docx` |
| `separators` | JSON 数组字符串 | `["\n\n"]` | 按顺序逐级切分的分隔符，如 `"["\\n\\n","。"]"` |
| `chunk_size` | 整数 | 500 | 单片最大字符数，超长文本按此长度二次切分 |
| `overlap` | 整数 | 0 | 相邻片段重叠的字符数 |
| `overlap_ratio` | 浮点数 | 0.0 | 按 `chunk_size` 比例计算重叠，设置时优先于 `overlap`，取值范围 [0, 1) |

## 切分顺序

1. 按 `separators` 中的分隔符依次切分，保留自然段落边界。
2. 对超过 `chunk_size` 的段落按字符数二次切分。
3. 在相邻片段间按 `overlap` 或 `overlap_ratio` 施加重叠。

## 示例

```bash
curl -F "file=@demo.md" \
  -F 'separators=["\n\n","。"]' \
  -F "chunk_size=500" \
  -F "overlap=50" \
  http://localhost:8000/api/chunk
```

返回每个切片的文本、序号、起止字符位置、页码（PDF）及本次使用的切片参数。
