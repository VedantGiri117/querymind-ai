
export interface SchemaColumn {
  name: string
  type: string
  nullable: boolean
}

export interface ForeignKey {
  columns: string[]
  referenced_schema: string | null
  referenced_table: string
  referenced_columns: string[]
}

export interface SchemaTable {
  name: string
  columns: SchemaColumn[]
  primary_key: string[]
  foreign_keys: ForeignKey[]
}

export interface DatabaseSchema {
  schema: string
  tables: SchemaTable[]
}

export interface SchemaEdge {
  left_table: string
  right_table: string
}
