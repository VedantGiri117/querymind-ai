
export type QueryMode =
  | 'baseline'
  | 'rag'
  | 'enhanced'

export type QueryStatus =
  | 'success'
  | 'clarification_required'
  | 'unsupported'

export interface QueryRequest {
  question: string
  mode: QueryMode
  allow_fallback: boolean
}

export type CellValue =
  | string
  | number
  | boolean
  | null

export interface QueryExecution {
  validated_sql: string
  columns: string[]
  rows: Record<string, CellValue>[]
  row_count: number
  row_limit: number
  execution_seconds: number
}

export interface LinkedEntity {
  mention: string
  entity_type: string
  entity_id: number
  canonical_name: string
  code: string | null
  parent_id: number | null
  parent_name: string | null
  table: string
  column: string
  match_type: string
}

export interface EntityLinking {
  question: string
  entities: LinkedEntity[]
  entity_count: number
  ambiguous_entities: unknown[]
  requires_disambiguation: boolean
  linked_tables: string[]
  catalog_size: number
  elapsed_seconds: number
}

export interface SchemaJoin {
  left_table: string
  right_table: string
  join_options: string[][]
}

export interface SchemaLinking {
  intent: string

  original_table_count: number
  selected_table_count: number

  original_column_count: number
  selected_column_count: number

  table_reduction_pct: number

  selected_tables: string[]
  bridge_tables: string[]
  excluded_tables: string[]

  joins: SchemaJoin[]

  used_full_schema_fallback: boolean
  fallback_reason: string | null
}

export interface RetrievedDocument {
  document_key: string
  document_type: string
  title: string
  similarity: number
}

export interface RetrievalDetails {
  embedding_model: string
  embedding_dimensions: number
  embedding_requests?: number

  knowledge_count: number
  examples_count: number

  original_document_count?: number
  selected_document_count?: number
  excluded_document_count?: number

  embedding_seconds?: number
  retrieval_seconds?: number
  total_seconds?: number

  documents: RetrievedDocument[]
}

export interface CorrectionDetails {
  attempted: boolean
  attempts: number
  successful: boolean

  sqlstate: string | null
  reason: string | null

  model: string | null
  fallback_used: boolean

  input_tokens: number | null
  output_tokens: number | null
  total_tokens: number | null

  latency_seconds: number
}

export interface QueryResponse {
  question: string
  mode: QueryMode
  status: QueryStatus

  answer: string
  explanation: string

  sql: string
  initial_sql?: string

  model: string
  fallback_used: boolean

  input_tokens: number | null
  output_tokens: number | null
  total_tokens: number | null

  latency_seconds: number
  total_seconds: number

  execution: QueryExecution | null
  retrieval: RetrievalDetails | null
  entity_linking: EntityLinking | null
  schema_linking: SchemaLinking | null
  correction: CorrectionDetails | null

  context_seconds?: number
  prompt_characters?: number
  schema_seconds?: number
  execution_pipeline_seconds?: number
  generation_pipeline_seconds?: number
}
