import { useEffect, useState } from 'react'
import { api, loadStage } from '../api'
import type { EmbeddingItem, RecordItem } from '../types'

export default function StorePage() {
  const [collections, setCollections] = useState<string[]>([])
  const [selected, setSelected] = useState('')
  const [newName, setNewName] = useState('')
  const [vectors, setVectors] = useState<EmbeddingItem[]>([])
  const [model, setModel] = useState('bge-small-zh')
  const [filter, setFilter] = useState('{}')
  const [records, setRecords] = useState<RecordItem[]>([])
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function refresh() {
    try {
      const data = await api.collections()
      setCollections(data.collections)
      if (!selected && data.collections.length > 0) setSelected(data.collections[0])
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  useEffect(() => {
    setVectors(loadStage<EmbeddingItem[]>('rag.vectors') ?? [])
    void refresh()
  }, [])

  async function create() {
    if (!newName.trim()) return
    try {
      await api.createCollection(newName.trim())
      setNewName('')
      setSelected(newName.trim())
      await refresh()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  async function remove() {
    if (!selected) return
    try {
      await api.deleteCollection(selected)
      setSelected('')
      setRecords([])
      await refresh()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  async function write() {
    if (!selected) {
      setError('请先选择或创建集合')
      return
    }
    if (vectors.length === 0) {
      setError('尚未取得向量结果，请先在“向量化”页面执行向量化')
      return
    }
    try {
      const items: RecordItem[] = vectors.map((item) => ({
        id: item.chunk_id,
        text: item.text,
        vector: item.vector,
        metadata: item.metadata,
      }))
      const data = await api.writeRecords(selected, model, items)
      setMessage(`已写入 ${data.written} 条记录`)
      setError('')
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  async function browse() {
    if (!selected) {
      setError('请先选择集合')
      return
    }
    try {
      const parsed = JSON.parse(filter) as Record<string, unknown>
      const data = await api.getRecords(selected, parsed)
      setRecords(data.records)
      setError('')
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }

  return (
    <>
      <section className="card">
        <h2>集合管理</h2>
        <div className="row">
          <div className="field">
            <label>新建集合</label>
            <input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="集合名称" />
          </div>
          <button onClick={create}>创建</button>
          <div className="field">
            <label>当前集合</label>
            <select value={selected} onChange={(e) => setSelected(e.target.value)}>
              <option value="">请选择</option>
              {collections.map((name) => <option key={name} value={name}>{name}</option>)}
            </select>
          </div>
          <button className="danger" onClick={remove} disabled={!selected}>删除集合</button>
        </div>
      </section>

      <section className="card">
        <h2>写入向量化结果</h2>
        <p className="hint">来自上一阶段：{vectors.length} 条向量</p>
        <div className="row">
          <div className="field">
            <label>模型标识</label>
            <input value={model} onChange={(e) => setModel(e.target.value)} />
          </div>
          <button onClick={write}>写入集合</button>
        </div>
        {message && <p className="hint">{message}</p>}
        {error && <p className="error">{error}</p>}
      </section>

      <section className="card">
        <h2>记录浏览</h2>
        <div className="row">
          <div className="field" style={{ flex: 1 }}>
            <label>元数据过滤（JSON 对象）</label>
            <input value={filter} onChange={(e) => setFilter(e.target.value)} placeholder='{"source_file":"demo.md"}' />
          </div>
          <button className="secondary" onClick={browse}>查询记录</button>
        </div>
        <p className="hint">共 {records.length} 条</p>
        <table>
          <thead><tr><th>ID</th><th>文本</th><th>维度</th><th>元数据</th></tr></thead>
          <tbody>
            {records.map((record) => (
              <tr key={record.id}>
                <td>{record.id}</td>
                <td><pre>{record.text.slice(0, 120)}</pre></td>
                <td>{record.vector.length}</td>
                <td><pre>{JSON.stringify(record.metadata)}</pre></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  )
}
