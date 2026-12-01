export interface ChunkParams {
  separators: string[];
  chunk_size: number;
  overlap: number;
  overlap_ratio: number;
}

export interface Chunk {
  id: string;
  text: string;
  index: number;
  char_start: number;
  char_end: number;
  page: number | null;
  metadata: Record<string, unknown>;
}

export interface ChunkResponse {
  filename: string;
  total: number;
  params: ChunkParams;
  chunks: Chunk[];
}

export interface EmbedParams {
  model: string;
  batch_size: number;
  dimension: number | null;
  normalize: boolean;
  task_type: 'passage' | 'query';
  api_key?: string;
}

export interface EmbeddingItem {
  chunk_id: string;
  text: string;
  vector: number[];
  metadata: Record<string, unknown>;
}

export interface EmbedResponse {
  model: string;
  dimension: number;
  total: number;
  elapsed_ms: number;
  vectors: EmbeddingItem[];
}

export interface ModelInfo {
  id: string;
  kind: string;
  provider: string;
  dimension: number;
  description: string;
}

export interface RecordItem {
  id: string;
  text: string;
  vector: number[];
  metadata: Record<string, unknown>;
}

export interface RetrievePayload {
  collection: string;
  mode: 'vector' | 'text' | 'hybrid';
  query: string;
  model: string;
  top_k: number;
  similarity_threshold: number;
  distance_metric: 'cosine' | 'inner_product' | 'euclidean';
  text_algorithm: 'bm25' | 'tfidf';
  score_threshold: number;
  fusion: 'rrf' | 'weighted';
  vector_weight: number;
  text_weight: number;
  filter: Record<string, unknown>;
}

export interface RetrieveResult {
  id: string;
  text: string;
  metadata: Record<string, unknown>;
  vector_score: number;
  text_score: number;
  fused_score: number;
}

export interface RetrieveResponse {
  mode: string;
  collection: string;
  total: number;
  results: RetrieveResult[];
}
