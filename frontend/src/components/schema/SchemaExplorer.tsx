
import { useEffect, useState } from 'react'

import {
  Database,
  LoaderCircle,
  RefreshCw,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { fetchDatabaseSchema } from '@/lib/api'

import { SchemaGraph } from './SchemaGraph'

import type {
  DatabaseSchema,
} from '@/types/schema'

export function SchemaExplorer() {

  const [schema, setSchema] =
    useState<DatabaseSchema | null>(null)

  const [error, setError] =
    useState<string | null>(null)

  const [refresh, setRefresh] =
    useState(0)

  useEffect(() => {

    const controller = new AbortController()

    async function loadSchema() {

      try {

        const response = await fetchDatabaseSchema(
          controller.signal,
        )

        if (!controller.signal.aborted) {
          setSchema(response)
        }

      } catch (err: unknown) {

        if (!controller.signal.aborted) {

          setError(
            err instanceof Error
              ? err.message
              : 'Unable to load database schema.',
          )

        }

      }

    }

    void loadSchema()

    return () => {
      controller.abort()
    }

  }, [refresh])

  function reloadSchema() {
    setSchema(null)
    setError(null)
    setRefresh((previous) => previous + 1)
  }

  const tables = schema?.tables ?? []

  const columnCount = tables.reduce(
    (total, table) =>
      total + table.columns.length,
    0,
  )

  const joins = tables.flatMap((table) =>
    table.foreign_keys.map((key) => ({
      left_table: `${schema?.schema}.${table.name}`,
      right_table:
        `${key.referenced_schema ?? schema?.schema}.${key.referenced_table}`,
    })),
  )

  const tableDetails = Object.fromEntries(
    tables.map((table) => [
      `${schema?.schema}.${table.name}`,
      table,
    ]),
  )

  return (
    <section className="mx-auto max-w-5xl px-5 py-10 sm:px-8 lg:py-14">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div>

          <h1 className="text-3xl font-semibold tracking-tight">
            Schema explorer
          </h1>

          <p className="mt-2 text-sm text-muted-foreground">
            Explore database tables, columns and relationships.
          </p>

        </div>

        <Button
          variant="outline"
          size="sm"
          onClick={reloadSchema}
          disabled={!schema && !error}
        >
          <RefreshCw size={14} />
          Refresh schema
        </Button>

      </div>

      {!schema && !error && (

        <div
          role="status"
          className="py-16 text-center"
        >

          <LoaderCircle
            size={25}
            className="mx-auto animate-spin text-primary motion-reduce:animate-none"
          />

          <p className="mt-3 text-sm text-muted-foreground">
            Loading database metadata...
          </p>

        </div>

      )}

      {error && (

        <p
          role="alert"
          className="mt-8 rounded-md border border-error/30 p-4 text-sm text-error"
        >
          {error}
        </p>

      )}

      {schema && (

        <div className="mt-8 space-y-7">

          <div className="flex items-center gap-2 text-xs text-muted-foreground">

            <Database size={15} />

            PostgreSQL / {schema.schema}

          </div>

          <div className="grid grid-cols-3 gap-4 border-y border-border py-5">

            {[
              {
                label: 'Tables',
                value: tables.length,
              },
              {
                label: 'Columns',
                value: columnCount,
              },
              {
                label: 'Foreign keys',
                value: joins.length,
              },
            ].map((metric) => (

              <div key={metric.label}>

                <p className="text-xs text-muted-foreground">
                  {metric.label}
                </p>

                <p className="mt-2 text-2xl font-medium tabular-nums">
                  {metric.value}
                </p>

              </div>

            ))}

          </div>

          <div>

            <h2 className="text-sm font-medium">
              Database relationships
            </h2>

            <p className="mt-2 text-xs text-muted-foreground">
              Select a table to inspect its columns,
              primary keys and foreign keys.
            </p>

          </div>

          <SchemaGraph
            tables={Object.keys(tableDetails)}
            joins={joins}
            tableDetails={tableDetails}
          />

          <p className="text-xs text-muted-foreground">
            Metadata is retrieved directly from PostgreSQL.
            No Gemini requests are made.
          </p>

        </div>

      )}

    </section>
  )
}
