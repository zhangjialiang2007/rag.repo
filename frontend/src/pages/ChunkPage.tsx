import { useState } from 'react'
import { api, saveStage } from '../api'
import type { ChunkParams, ChunkResponse } from '../types'

export default function ChunkPage() {
  const [file, setFile] = useState<File | null>(null)
  const [separators, setSeparators] = useState('["\\n\\n","\\n","。"]')
  const [chunkSize, setChunkSize] = useState(500)
  const [overlap, setOverlap] = useState(0)
  const [ratio, setRatio] = useState(0)
  const [result, setResult] = useState<ChunkResponse | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function run() {
    if (!file) {
      setError('请先选择文件')
      return
    }
    setBusy(true)
    setError('')
    try {
      let parsed: string[]
      try {
        parsed = JSON.parse(separators) as string[]
      } catch {
        throw new Error('分隔符必须是 JSON 数组字符串，例如 ["\\n\\n","。"]')
      }
      const params: ChunkParams = {
        separators: parsed,
        chunk_size: chunkSize,
        overlap,
        overlap_ratio: ratio,
      }
      const data = await api.chunk(file, params)
      setResult(data)
      saveStage('rag.chunks', data.chunks)
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <section className="card">
        <h2>文档切片</h2>
        <div className="row">
          <div className="field">
            <label>文件（txt / md / pdf / docx）</label>
            <input type="file" accept=".txt,.md,.pdf,.doc,.docx" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
          </div>
          <div className="field" style={{ flex: 1 }}>
            <label>分隔符（JSON 数组字符串）</label>
            <textarea value={separators} onChange={(e) => setSeparators(e.target.value)} />
          </div>
        </div>
        <div className="row" style={{ marginTop: 12 }}>
          <div className="field">
            <label>分段长度（字符）</label>
            <input type="number" min={1} value={chunkSize} onChange={(e) => setChunkSize(Number(e.target.value))} />
          </div>
          <div className="field">
            <label>重叠字符数</label>
            <input type="number" min={0} value={overlap} onChange={(e) => setOverlap(Number(e.target.value))} />
          </div>
          <div className="field">
            <label>重叠比例（0-1，优先）</label>
            <input type="number" min={0} max={0.99} step={0.05} value={ratio} onChange={(e) => setRatio(Number(e.target.value))} />
          </div>
          <button onClick={run} disabled={busy}>{busy ? '处理中…' : '执行切片'}</button>
        </div>
        {error && <p className="error">{error}</p>}
      </section>

      {result && (
        <section className="card">
          <h2>切片结果</h2>
          <p className="hint">
            共 {result.total} 片 · 来源 {result.filename} · 长度 {result.params.chunk_size} · 重叠 {result.params.overlap}
          </p>
          <table>
            <thead><tr><th>序号</th><th>文本</th><th>字符范围</th><th>页码</th><th>来源</th></tr></thead>
            <tbody>
              {result.chunks.map((chunk) => (
                <tr key={chunk.id}>
                  <td>{chunk.index}</td>
                  <td><pre>{chunk.text}</pre></td>
                  <td>{chunk.char_start}-{chunk.char_end}</td>
                  <td>{chunk.page ?? '-'}</td>
                  <td>{String(chunk.metadata.source_file ?? '-')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </>
  )
}
