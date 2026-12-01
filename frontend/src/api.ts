import type {
  ChunkParams,
  ChunkResponse,
  EmbedParams,
  EmbedResponse,
  ModelInfo,
  RecordItem,
  RetrievePayload,
  RetrieveResponse,
} from './types'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, options)
  const data = await response.json()
  if (!response.ok) {
    throw new Error(data.detail || `请求失败：${response.status}`)
  }
  return data as T
}

function json(body: unknown): RequestInit {
  return {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }
}

export const api = {
  chunk(file: File, params: ChunkParams) {
    const form = new FormData()
    form.append('file', file)
    form.append('separators', JSON.stringify(params.separators))
    form.append('chunk_size', String(params.chunk_size))
    form.append('overlap', String(params.overlap))
    form.append('overlap_ratio', String(params.overlap_ratio))
    return request<ChunkResponse>('/api/chunk', { method: 'POST', body: form })
  },

  models() {
    return request<{ models: ModelInfo[] }>('/api/models')
  },

  embed(chunks: unknown[], params: EmbedParams) {
    return request<EmbedResponse>('/api/embed', json({ chunks, params }))
  },

  collections() {
    return request<{ collections: string[] }>('/api/collections')
  },

  createCollection(name: string) {
    return request<{ name: string }>('/api/collections', json({ name }))
  },

  deleteCollection(name: string) {
    return request<{ deleted: boolean }>(`/api/collections/${encodeURIComponent(name)}`, {
      method: 'DELETE',
    })
  },

  writeRecords(collection: string, model: string, records: RecordItem[], replace = true) {
    return request<{ written: number }>(
      '/api/store/records',
      json({ collection, model, replace, records }),
    )
  },

  getRecords(collection: string, filter?: Record<string, unknown>) {
    const query = new URLSearchParams({ collection })
    if (filter && Object.keys(filter).length > 0) {
      query.set('filter', JSON.stringify(filter))
    }
    return request<{ records: RecordItem[] }>(`/api/store/records?${query}`)
  },

  retrieve(payload: RetrievePayload) {
    return request<RetrieveResponse>('/api/retrieve', json(payload))
  },
}

export function loadStage<T>(key: string): T | null {
  try {
    const raw = localStorage.getItem(key)
    return raw ? (JSON.parse(raw) as T) : null
  } catch {
    return null
  }
}

export function saveStage(key: string, value: unknown) {
  localStorage.setItem(key, JSON.stringify(value))
}
