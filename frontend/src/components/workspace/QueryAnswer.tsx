
import {
  CheckCircle2,
  CircleHelp,
  Info,
} from 'lucide-react'

import { formatCell } from '@/lib/results'
import { QueryResults } from './QueryResults'

import type { QueryResponse } from '@/types/api'

interface QueryAnswerProps {
  result: QueryResponse
}

export function QueryAnswer({
  result,
}: QueryAnswerProps) {

  const modeLabel = {
    baseline: 'Baseline',
    rag: 'RAG',
    enhanced: 'Enhanced',
  }[result.mode]

  // Handle clarification and unsupported questions.

  if (result.status !== 'success') {

    const clarification =
      result.status === 'clarification_required'

    const Icon = clarification
      ? CircleHelp
      : Info

    return (
      <section
        aria-live="polite"
        className="mt-10 border-t border-border pt-6"
      >

        <div className="flex items-center gap-2">

          <Icon
            size={18}
            className="text-warning"
          />

          <h2 className="text-sm font-medium">
            {clarification
              ? 'Clarification required'
              : 'Unsupported question'}
          </h2>

        </div>

        <p className="mt-3 text-sm leading-relaxed text-muted-foreground">
          {result.answer}
        </p>

      </section>
    )
  }

  // Extract database execution results.

  const execution = result.execution

  const scalar =
    execution?.row_count === 1 &&
    execution.columns.length === 1

  const column = scalar
    ? execution.columns[0]
    : null

  const value = column !== null
    ? execution?.rows[0]?.[column]
    : null

  // Prepare actual performance metrics.

  const metrics = [
    {
      label: 'Response time',
      value: `${result.total_seconds.toFixed(2)} s`,
    },
    {
      label: 'Generation tokens',
      value:
        result.total_tokens?.toLocaleString('en-IN')
        ?? 'Unavailable',
    },
    {
      label: 'Rows returned',
      value:
        execution?.row_count.toLocaleString('en-IN')
        ?? '0',
    },
    {
      label: 'Selected tables',
      value: result.schema_linking
        ? `${result.schema_linking.selected_table_count} / ${result.schema_linking.original_table_count}`
        : 'Full schema',
    },
  ]

  return (
    <section
      aria-live="polite"
      className="mt-10 min-w-0 border-t border-border pt-6"
    >

      {/* Execution status */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div className="flex items-center gap-2">

          <CheckCircle2
            size={16}
            className="text-success"
          />

          <span className="text-sm font-medium text-success">
            Query completed
          </span>

        </div>

        <span className="text-xs text-muted-foreground">
          {modeLabel}
        </span>

      </div>

      {/* Database-grounded answer */}

      <div className="py-7">

        <p className="mb-3 text-xs font-medium uppercase tracking-wider text-muted-foreground">
          Result
        </p>

        {scalar && value !== null && value !== undefined ? (

          <div className="wrap-break-words text-4xl font-semibold tracking-tight tabular-nums sm:text-5xl">
            {formatCell(value)}
          </div>

        ) : (

          <h2 className="text-xl font-medium">
            {result.answer}
          </h2>

        )}

        <p className="mt-4 text-sm leading-relaxed text-muted-foreground">
          {result.explanation}
        </p>

      </div>

      {/* Performance metrics */}

      <div className="grid grid-cols-2 gap-x-6 gap-y-6 border-y border-border py-5 lg:grid-cols-4">

        {metrics.map((metric) => (

          <div key={metric.label}>

            <p className="text-xs text-muted-foreground">
              {metric.label}
            </p>

            <p className="mt-2 text-lg font-medium tabular-nums">
              {metric.value}
            </p>

          </div>

        ))}

      </div>

      {/* Model information */}

      <div className="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs text-muted-foreground">

        <span>
          Model: {result.model}
        </span>

        <span>
          Fallback: {result.fallback_used ? 'Used' : 'Not used'}
        </span>

        {result.correction && (

          <span>
            Corrections: {result.correction.attempts}
          </span>

        )}

      </div>

      {/* Dynamic result table and SQL inspector */}

      <QueryResults result={result} />

    </section>
  )
}
