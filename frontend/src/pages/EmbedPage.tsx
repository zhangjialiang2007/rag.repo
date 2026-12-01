import { useEffect, useState } from 'react'
import { api, loadStage, saveStage } from '../api'
import type { Chunk, EmbedParams, EmbedResponse, ModelInfo } from '../types'

export default function EmbedPage() {
  const [chunks, setChunks] = useState<Chunk[]>([])
  const [models, setModels] = useState<ModelInfo[]>([])
  const [params, setParams] = useState<EmbedParams>({
    model: 'bge-small-zh',
    batch_size: 32,
    dimension: null,
    normalize: true,
    task_type: 'passage',
    api_key: '',
  })
  const [result, setResult] = useState<EmbedResponse | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    setChunks(loadStage<Chunk[]>('rag.chunks') ?? [])
    api.models()
      .then((data) => setModels(data.models))
      .catch((err) => setError(err instanceof Error ? err.message : String(err)))
  }, [])

  async function run() {
    if (chunks.length === 0) {
      setError('尚未取得切片结果，请先在“文档切片”页面执行切片')
      return
    }
    setBusy(true)
    setError('')
    try {
      const payload: EmbedParams = { ...params, api_key: params.api_key || undefined }
      const data = await api.embed(chunks, payload)
      setResult(data)
      saveStage('rag.vectors', data.vectors)
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <section className="card">
        <h2>向量化</h2>
        <p className="hint">待处理切片：{chunks.length} 片（来自上一阶段）</p>
        <div className="row">
          <div className="field">
            <label>Embedding 模型</label>
            <select value={params.model} onChange={(e) => setParams({ ...params, model: e.target.value })}>
              {models.map((model) => <option key={model.id} value={model.id}>{model.id}（{model.dimension} 维）</option>)}
            </select>
          </div>
          <div className="field">
            <label>批量大小</label>
            <input type="number" min={1} value={params.batch_size} onChange={(e) => setParams({ ...params, batch_size: Number(e.target.value) })} />
          </div>
          <div className="field">
            <label>输出维度（可选）</label>
            <input type="number" min={1} value={params.dimension ?? ''} onChange={(e) => setParams({ ...params, dimension: e.target.value ? Number(e.target.value) : null })} />
          </div>
          <div className="field">
            <label>任务类型</label>
            <select value={params.task_type} onChange={(e) => setParams({ ...params, task_type: e.target.value as 'passage' | 'query' })}>
              <option value="passage">passage（入库）</option>
              <option value="query">query（检索）</option>
            </select>
          </div>
        </div>
        <div className="row" style={{ marginTop: 12 }}>
          <div className="field">
            <label>API Key（远程模型，可选）</label>
            <input type="password" value={params.api_key ?? ''} onChange={(e) => setParams({ ...params, api_key: e.target.value })} />
          </div>
          <div className="field" style={{ justifyContent: 'flex-end' }}>
            <label><input type="checkbox" checked={params.normalize} onChange={(e) => setParams({ ...params, normalize: e.target.checked })} /> 归一化</label>
          </div>
          <button onClick={run} disabled={busy}>{busy ? '向量化中…' : '执行向量化'}</button>
        </div>
        {error && <p className="error">{error}</p>}
      </section>

      {result && (
        <section className="card">
          <h2>向量结果</h2>
          <p className="hint">
            <span className="badge">{result.model}</span>
            {result.dimension} 维 · {result.total} 条 · {result.elapsed_ms} ms
          </p>
          <table>
            <thead><tr><th>切片</th><th>文本</th><th>向量（前 12 维 / 完整值）</th></tr></thead>
            <tbody>
              {result.vectors.map((item) => (
                <tr key={item.chunk_id}>
                  <td>{item.chunk_id}</td>
                  <td><pre>{item.text.slice(0, 120)}</pre></td>
                  <td><div className="vector-box">{item.vector.slice(0, 12).map((n) => n.toFixed(4)).join(', ')} …（共 {item.vector.length} 维）</div></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </>
  )
}
