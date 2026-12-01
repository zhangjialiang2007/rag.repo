import { useEffect, useState } from 'react'
import { api } from '../api'
import type { RetrievePayload, RetrieveResponse } from '../types'

export default function RetrievePage() {
  const [collections, setCollections] = useState<string[]>([])
  const [payload, setPayload] = useState<RetrievePayload>({
    collection: '',
    mode: 'hybrid',
    query: '',
    model: 'bge-small-zh',
    top_k: 5,
    similarity_threshold: 0,
    distance_metric: 'cosine',
    text_algorithm: 'bm25',
    score_threshold: 0,
    fusion: 'rrf',
    vector_weight: 0.5,
    text_weight: 0.5,
    filter: {},
  })
  const [filterText, setFilterText] = useState('{}')
  const [result, setResult] = useState<RetrieveResponse | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    api.collections()
      .then((data) => {
        setCollections(data.collections)
        if (data.collections.length > 0) {
          setPayload((current) => ({ ...current, collection: data.collections[0] }))
        }
      })
      .catch((err) => setError(err instanceof Error ? err.message : String(err)))
  }, [])

  function update<K extends keyof RetrievePayload>(key: K, value: RetrievePayload[K]) {
    setPayload((current) => ({ ...current, [key]: value }))
  }

  async function run() {
    setBusy(true)
    setError('')
    try {
      const filter = JSON.parse(filterText) as Record<string, unknown>
      const data = await api.retrieve({ ...payload, filter })
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setBusy(false)
    }
  }

  const useVector = payload.mode !== 'text'
  const useText = payload.mode !== 'vector'

  return (
    <>
      <section className="card">
        <h2>检索召回</h2>
        <div className="row">
          <div className="field">
            <label>集合</label>
            <select value={payload.collection} onChange={(e) => update('collection', e.target.value)}>
              <option value="">请选择</option>
              {collections.map((name) => <option key={name} value={name}>{name}</option>)}
            </select>
          </div>
          <div className="field">
            <label>模式</label>
            <select value={payload.mode} onChange={(e) => update('mode', e.target.value as RetrievePayload['mode'])}>
              <option value="vector">向量匹配</option>
              <option value="text">全文匹配</option>
              <option value="hybrid">混合匹配</option>
            </select>
          </div>
          <div className="field">
            <label>返回数量</label>
            <input type="number" min={1} value={payload.top_k} onChange={(e) => update('top_k', Number(e.target.value))} />
          </div>
        </div>
        <div className="field" style={{ marginTop: 12 }}>
          <label>查询文本</label>
          <textarea value={payload.query} onChange={(e) => update('query', e.target.value)} placeholder="输入要检索的内容" />
        </div>
        <div className="row" style={{ marginTop: 12 }}>
          {useVector && (
            <>
              <div className="field">
                <label>查询模型</label>
                <input value={payload.model} onChange={(e) => update('model', e.target.value)} />
              </div>
              <div className="field">
                <label>相似度阈值</label>
                <input type="number" min={0} max={1} step={0.05} value={payload.similarity_threshold} onChange={(e) => update('similarity_threshold', Number(e.target.value))} />
              </div>
              <div className="field">
                <label>距离度量</label>
                <select value={payload.distance_metric} onChange={(e) => update('distance_metric', e.target.value as RetrievePayload['distance_metric'])}>
                  <option value="cosine">cosine</option>
                  <option value="inner_product">inner_product</option>
                  <option value="euclidean">euclidean</option>
                </select>
              </div>
            </>
          )}
          {useText && (
            <>
              <div className="field">
                <label>全文算法</label>
                <select value={payload.text_algorithm} onChange={(e) => update('text_algorithm', e.target.value as RetrievePayload['text_algorithm'])}>
                  <option value="bm25">bm25</option>
                  <option value="tfidf">tfidf</option>
                </select>
              </div>
              <div className="field">
                <label>评分阈值</label>
                <input type="number" min={0} step={0.1} value={payload.score_threshold} onChange={(e) => update('score_threshold', Number(e.target.value))} />
              </div>
            </>
          )}
        </div>
        {payload.mode === 'hybrid' && (
          <div className="row" style={{ marginTop: 12 }}>
            <div className="field">
              <label>融合算法</label>
              <select value={payload.fusion} onChange={(e) => update('fusion', e.target.value as RetrievePayload['fusion'])}>
                <option value="rrf">rrf</option>
                <option value="weighted">weighted</option>
              </select>
            </div>
            <div className="field">
              <label>向量权重</label>
              <input type="number" min={0} max={1} step={0.1} value={payload.vector_weight} onChange={(e) => update('vector_weight', Number(e.target.value))} />
            </div>
            <div className="field">
              <label>全文权重</label>
              <input type="number" min={0} max={1} step={0.1} value={payload.text_weight} onChange={(e) => update('text_weight', Number(e.target.value))} />
            </div>
          </div>
        )}
        <div className="row" style={{ marginTop: 12 }}>
          <div className="field" style={{ flex: 1 }}>
            <label>元数据过滤（JSON 对象）</label>
            <input value={filterText} onChange={(e) => setFilterText(e.target.value)} />
          </div>
          <button onClick={run} disabled={busy}>{busy ? '检索中…' : '执行检索'}</button>
        </div>
        {error && <p className="error">{error}</p>}
      </section>

      {result && (
        <section className="card">
          <h2>召回结果</h2>
          <p className="hint">模式 {result.mode} · 集合 {result.collection} · {result.total} 条</p>
          <table>
            <thead><tr><th>最终分</th><th>向量分</th><th>全文分</th><th>文本</th><th>元数据</th></tr></thead>
            <tbody>
              {result.results.map((item) => (
                <tr key={item.id}>
                  <td>{item.fused_score.toFixed(4)}</td>
                  <td>{item.vector_score.toFixed(4)}</td>
                  <td>{item.text_score.toFixed(4)}</td>
                  <td><pre>{item.text.slice(0, 160)}</pre></td>
                  <td><pre>{JSON.stringify(item.metadata)}</pre></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </>
  )
}
