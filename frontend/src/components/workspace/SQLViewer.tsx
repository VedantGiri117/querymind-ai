
import { useState } from 'react'

import {
  Check,
  Code2,
  Copy,
  ShieldCheck,
} from 'lucide-react'

import { Button } from '@/components/ui/button'

import type { QueryResponse } from '@/types/api'

type SQLVersion =
  | 'generated'
  | 'validated'
  | 'initial'

const SQL_KEYWORDS = new Set([
  'SELECT',
  'FROM',
  'WHERE',
  'JOIN',
  'INNER',
  'LEFT',
  'RIGHT',
  'FULL',
  'OUTER',
  'CROSS',
  'ON',
  'AS',
  'GROUP',
  'BY',
  'ORDER',
  'HAVING',
  'LIMIT',
  'OFFSET',
  'ASC',
  'DESC',
  'DISTINCT',
  'AND',
  'OR',
  'NOT',
  'IN',
  'IS',
  'NULL',
  'BETWEEN',
  'LIKE',
  'ILIKE',
  'CASE',
  'WHEN',
  'THEN',
  'ELSE',
  'END',
  'CAST',
  'EXTRACT',
  'TRUE',
  'FALSE',
])

const SQL_FUNCTIONS = new Set([
  'COUNT',
  'SUM',
  'AVG',
  'MIN',
  'MAX',
  'ROUND',
  'COALESCE',
  'NULLIF',
  'LOWER',
  'UPPER',
  'ABS',
  'LENGTH',
])

const TOKEN_PATTERN =
  /(--[^\r\n]*|'(?:''|[^'])*'|"(?:""|[^"])*"|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_$]*\b)/g

function tokenClass(token: string): string {

  if (token.startsWith('--')) {
    return 'text-muted-foreground'
  }

  if (token.startsWith("'")) {
    return 'text-success'
  }

  if (SQL_KEYWORDS.has(token.toUpperCase())) {
    return 'text-primary'
  }

  if (SQL_FUNCTIONS.has(token.toUpperCase())) {
    return 'text-sky-400'
  }

  if (/^\d+(\.\d+)?$/.test(token)) {
    return 'text-warning'
  }

  return 'text-foreground'
}

interface SQLViewerProps {
  result: QueryResponse
}

export function SQLViewer({
  result,
}: SQLViewerProps) {

  const validatedSql =
    result.execution?.validated_sql ?? ''

  const initialSql =
    result.initial_sql ?? ''

  const [version, setVersion] =
    useState<SQLVersion>(
      validatedSql ? 'validated' : 'generated',
    )

  const [copyStatus, setCopyStatus] =
    useState<'idle' | 'copied' | 'error'>('idle')

  const versions: Record<SQLVersion, string> = {
    generated: result.sql,
    validated: validatedSql,
    initial: initialSql,
  }

  const sql = versions[version]

  const lines = sql.split(/\r\n|\n|\r/)

  function changeVersion(next: SQLVersion) {
    setVersion(next)
    setCopyStatus('idle')
  }

  async function copySQL() {

    try {

      await navigator.clipboard.writeText(sql)

      setCopyStatus('copied')

    } catch {

      setCopyStatus('error')

    }

  }

  return (
    <section className="space-y-4">

      {/* Toolbar */}

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div>

          <h3 className="flex items-center gap-2 text-sm font-medium">

            <Code2 size={16} />

            SQL inspector

          </h3>

          <p className="mt-1 text-xs text-muted-foreground">
            Inspect the SQL generated and executed by QueryMind.
          </p>

        </div>

        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={!sql}
          onClick={() => void copySQL()}
        >

          {copyStatus === 'copied'
            ? <Check size={14} className="text-success" />
            : <Copy size={14} />
          }

          {copyStatus === 'copied'
            ? 'Copied'
            : 'Copy SQL'
          }

        </Button>

      </div>

      {/* SQL version selector */}

      <div className="flex flex-wrap items-center gap-2">

        <Button
          type="button"
          size="sm"
          variant={
            version === 'generated'
              ? 'secondary'
              : 'ghost'
          }
          aria-pressed={version === 'generated'}
          onClick={() => changeVersion('generated')}
        >

          Generated SQL

        </Button>

        {validatedSql && (

          <Button
            type="button"
            size="sm"
            variant={
              version === 'validated'
                ? 'secondary'
                : 'ghost'
            }
            aria-pressed={version === 'validated'}
            onClick={() => changeVersion('validated')}
          >

            Validated SQL

          </Button>

        )}

        {initialSql &&
          initialSql !== result.sql && (

          <Button
            type="button"
            size="sm"
            variant={
              version === 'initial'
                ? 'secondary'
                : 'ghost'
            }
            aria-pressed={version === 'initial'}
            onClick={() => changeVersion('initial')}
          >

            Initial SQL

          </Button>

        )}

      </div>

      {/* SQL code panel */}

      <div className="overflow-hidden rounded-md border border-border">

        <div className="flex items-center justify-between border-b border-border bg-card px-4 py-2">

          <span className="font-mono text-xs text-muted-foreground">
            PostgreSQL
          </span>

          {version === 'validated' && (

            <span className="flex items-center gap-1.5 text-xs text-success">

              <ShieldCheck size={13} />

              Validated

            </span>

          )}

        </div>

        <div className="max-h-105 overflow-auto bg-background py-4">

          <div className="font-mono text-xs leading-7">

            {lines.map((line, lineIndex) => (

              <div
                key={lineIndex}
                className="flex min-w-0"
              >

                <span
                  aria-hidden="true"
                  className="w-12 shrink-0 select-none pr-4 text-right text-muted-foreground"
                >

                  {lineIndex + 1}

                </span>

                <code className="min-w-0 flex-1 whitespace-pre-wrap pr-4 wrap-anywhwere">

                  {line.split(TOKEN_PATTERN).map(
                    (token, tokenIndex) => (

                      <span
                        key={tokenIndex}
                        className={tokenClass(token)}
                      >

                        {token}

                      </span>

                    ),
                  )}

                </code>

              </div>

            ))}

          </div>

        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-border px-4 py-2">

          <span className="text-xs text-muted-foreground">
            {lines.length} lines
          </span>

          <span className="text-xs text-muted-foreground">
            Read-only SQL viewer
          </span>

        </div>

      </div>

      <p
        role="status"
        className="text-xs text-muted-foreground"
      >

        {copyStatus === 'copied' &&
          'SQL copied to clipboard.'}

        {copyStatus === 'error' &&
          'Clipboard unavailable. Select and copy the SQL manually.'}

      </p>

    </section>
  )
}
