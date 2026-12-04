
import { useState } from 'react'

import { cn } from '@/lib/utils'

import type {
  SchemaEdge,
  SchemaTable,
} from '@/types/schema'

interface SchemaGraphProps {
  tables: string[]
  joins: SchemaEdge[]
  bridgeTables?: string[]
  tableDetails?: Record<string, SchemaTable>
}

interface GraphNode {
  name: string
  x: number
  y: number
}

function shortName(name: string): string {
  return name.split('.').pop() ?? name
}

function buildLayout(
  tables: string[],
  joins: SchemaEdge[],
) {
  const adjacency = new Map<string, string[]>()

  for (const table of tables) {
    adjacency.set(table, [])
  }

  for (const join of joins) {

    if (
      !adjacency.has(join.left_table) ||
      !adjacency.has(join.right_table)
    ) {
      continue
    }

    adjacency.get(join.left_table)?.push(
      join.right_table,
    )

    adjacency.get(join.right_table)?.push(
      join.left_table,
    )
  }

  const visited = new Set<string>()
  const levels: string[][] = []

  const roots = [
    ...tables.filter(
      (table) => shortName(table) === 'orders',
    ),
    ...tables,
  ]

  // Breadth-first traversal for graph placement.

  for (const root of roots) {

    if (visited.has(root)) {
      continue
    }

    const queue = [
      { table: root, depth: 0 },
    ]

    visited.add(root)

    let head = 0

    while (head < queue.length) {

      const { table, depth } = queue[head++]

      levels[depth] ??= []
      levels[depth].push(table)

      for (const neighbor of adjacency.get(table) ?? []) {

        if (visited.has(neighbor)) {
          continue
        }

        visited.add(neighbor)

        queue.push({
          table: neighbor,
          depth: depth + 1,
        })
      }
    }
  }

  const maxLevelSize = Math.max(
    1,
    ...levels.map((level) => level.length),
  )

  const width = Math.max(
    520,
    (maxLevelSize + 1) * 170,
  )

  const height = Math.max(
    120,
    levels.length * 100 + 20,
  )

  const nodes: GraphNode[] = []

  levels.forEach((level, depth) => {

    level.forEach((table, index) => {

      nodes.push({
        name: table,
        x: width * (index + 1) / (level.length + 1),
        y: 55 + depth * 100,
      })

    })

  })

  return {
    nodes,
    width,
    height,
  }
}

export function SchemaGraph({
  tables,
  joins,
  bridgeTables = [],
  tableDetails = {},
}: SchemaGraphProps) {

  const [selected, setSelected] =
    useState<string | null>(null)

  const { nodes, width, height } =
    buildLayout(tables, joins)

  const nodeMap = new Map(
    nodes.map((node) => [node.name, node]),
  )

  const neighbors = new Set<string>()

  for (const join of joins) {

    if (join.left_table === selected) {
      neighbors.add(join.right_table)
    }

    if (join.right_table === selected) {
      neighbors.add(join.left_table)
    }
  }

  function selectTable(table: string) {
    setSelected((previous) =>
      previous === table ? null : table,
    )
  }

  const details = selected
    ? tableDetails[selected]
    : undefined

  if (tables.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        No schema information available.
      </p>
    )
  }

  return (
    <section className="space-y-4">

      <div className="flex flex-wrap gap-2">

        {tables.map((table) => (

          <button
            key={table}
            type="button"
            aria-pressed={selected === table}
            onClick={() => selectTable(table)}
            className={cn(
              'rounded-sm border px-3 py-1.5 font-mono text-xs transition-colors',
              selected === table
                ? 'border-primary bg-accent text-primary'
                : 'border-border text-muted-foreground hover:text-foreground',
            )}
          >
            {shortName(table)}
          </button>

        ))}

      </div>

      <div className="overflow-x-auto rounded-md border border-border bg-background p-3">

        <svg
          viewBox={`0 0 ${width} ${height}`}
          width={width}
          height={height}
          role="img"
          aria-label="Database table relationship graph"
          className="mx-auto block max-w-none"
        >

          {/* Foreign-key relationships */}

          {joins.map((join, index) => {

            const left =
              nodeMap.get(join.left_table)

            const right =
              nodeMap.get(join.right_table)

            if (!left || !right) {
              return null
            }

            const active =
              selected === null ||
              selected === join.left_table ||
              selected === join.right_table

            return (
              <line
                key={index}
                x1={left.x}
                y1={left.y}
                x2={right.x}
                y2={right.y}
                stroke={
                  active
                    ? 'var(--primary)'
                    : 'var(--border)'
                }
                strokeWidth={active ? 1.8 : 1}
              />
            )
          })}

          {/* Database table nodes */}

          {nodes.map((node) => {

            const active =
              selected === null ||
              selected === node.name ||
              neighbors.has(node.name)

            const bridge =
              bridgeTables.includes(node.name)

            return (

              <g
                key={node.name}
                opacity={active ? 1 : 0.35}
              >

                <rect
                  x={node.x - 76}
                  y={node.y - 23}
                  width={152}
                  height={46}
                  rx={5}
                  fill="var(--card)"
                  stroke={
                    selected === node.name
                      ? 'var(--primary)'
                      : 'var(--muted-foreground)'
                  }
                  strokeWidth={
                    selected === node.name ? 2 : 1
                  }
                  strokeDasharray={
                    bridge ? '4 3' : undefined
                  }
                />

                <text
                  x={node.x}
                  y={node.y - 1}
                  textAnchor="middle"
                  fill="var(--foreground)"
                  fontSize="11"
                  fontFamily="monospace"
                >
                  {shortName(node.name)}
                </text>

                <text
                  x={node.x}
                  y={node.y + 13}
                  textAnchor="middle"
                  fill="var(--muted-foreground)"
                  fontSize="9"
                >
                  {bridge
                    ? 'Bridge table'
                    : tableDetails[node.name]
                      ? `${tableDetails[node.name].columns.length} columns`
                      : 'Selected table'}
                </text>

              </g>

            )
          })}

        </svg>

      </div>

      <div className="flex flex-wrap gap-5 text-xs text-muted-foreground">

        <span className="flex items-center gap-2">
          <span className="size-3 rounded-sm border border-muted-foreground bg-card" />
          Table
        </span>

        <span className="flex items-center gap-2">
          <span className="h-0.5 w-5 bg-primary" />
          Foreign-key relationship
        </span>

        {bridgeTables.length > 0 && (
          <span className="flex items-center gap-2">
            <span className="size-3 rounded-sm border border-dashed border-muted-foreground" />
            Bridge table
          </span>
        )}

      </div>

      {selected && (

        <div className="space-y-4 border-t border-border pt-5">

          <h3 className="font-mono text-sm">
            {selected}
          </h3>

          <p className="text-xs text-muted-foreground">
            {neighbors.size} directly connected tables
          </p>

          <div className="flex flex-wrap gap-2">

            {[...neighbors].map((table) => (

              <button
                key={table}
                type="button"
                onClick={() => selectTable(table)}
                className="rounded-sm border border-border px-2 py-1 font-mono text-xs hover:text-primary"
              >
                {shortName(table)}
              </button>

            ))}

          </div>

          {details && (

            <div className="overflow-x-auto rounded-md border border-border">

              <table className="w-full text-left text-xs">

                <thead className="bg-card">

                  <tr>
                    <th className="p-3">Column</th>
                    <th className="p-3">Type</th>
                    <th className="p-3">Key</th>
                    <th className="p-3">Nullable</th>
                  </tr>

                </thead>

                <tbody>

                  {details.columns.map((column) => {

                    const primary =
                      details.primary_key.includes(
                        column.name,
                      )

                    const foreign =
                      details.foreign_keys.some(
                        (key) => key.columns.includes(
                          column.name,
                        ),
                      )

                    return (

                      <tr
                        key={column.name}
                        className="border-t border-border"
                      >

                        <td className="p-3 font-mono">
                          {column.name}
                        </td>

                        <td className="p-3 font-mono text-muted-foreground">
                          {column.type}
                        </td>

                        <td className="p-3 text-primary">
                          {[primary ? 'PK' : '', foreign ? 'FK' : '']
                            .filter(Boolean)
                            .join(' / ') || '—'}
                        </td>

                        <td className="p-3">
                          {column.nullable ? 'Yes' : 'No'}
                        </td>

                      </tr>

                    )
                  })}

                </tbody>

              </table>

            </div>

          )}

          {details && details.foreign_keys.length > 0 && (

            <div className="space-y-2">

              <h4 className="text-xs font-medium">
                Outgoing foreign keys
              </h4>

              {details.foreign_keys.map((key, index) => (

                <p
                  key={index}
                  className="break-all font-mono text-xs text-muted-foreground"
                >
                  {key.columns.join(', ')}
                  {' → '}
                  {key.referenced_schema
                    ? `${key.referenced_schema}.`
                    : ''}
                  {key.referenced_table}
                  {' ('}
                  {key.referenced_columns.join(', ')}
                  {')'}
                </p>

              ))}

            </div>

          )}

        </div>

      )}

    </section>
  )
}
