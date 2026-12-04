
import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'

import {
  ArrowUpRight,
  BarChart3,
  LoaderCircle,
  X,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'

import { executeQuery } from '@/lib/api'

import type {
  QueryMode,
  QueryResponse,
} from '@/types/api'

interface BenchmarkRun {
  mode: QueryMode
  result: QueryResponse | null
  error: string | null
}

const MODES: QueryMode[] = [
  'baseline',
  'rag',
  'enhanced',
]

const MODE_LABELS: Record<QueryMode, string> = {
  baseline: 'Baseline',
  rag: 'RAG',
  enhanced: 'Enhanced',
}

const DESCRIPTIONS: Record<QueryMode, string> = {
  baseline: 'Direct Text-to-SQL generation',
  rag: 'Retrieval-augmented generation',
  enhanced: 'Entity linking and selective schema',
}

export function Benchmarks() {

  const [question, setQuestion] = useState('')

  const [submittedQuestion, setSubmittedQuestion] =
    useState('')

  const [runs, setRuns] =
    useState<BenchmarkRun[]>([])

  const [running, setRunning] = useState(false)

  const [cancelled, setCancelled] = useState(false)

  const [activeMode, setActiveMode] =
    useState<QueryMode | null>(null)

  const controllerRef =
    useRef<AbortController | null>(null)

  useEffect(() => {

    return () => {

      controllerRef.current?.abort()
      controllerRef.current = null

    }

  }, [])

  async function runComparison(
    event: FormEvent<HTMLFormElement>,
  ) {

    event.preventDefault()

    const cleanedQuestion = question.trim()

    if (
      !cleanedQuestion ||
      cleanedQuestion.length > 1000 ||
      controllerRef.current
    ) {
      return
    }

    const controller = new AbortController()

    controllerRef.current = controller

    setSubmittedQuestion(cleanedQuestion)
    setRuns([])
    setRunning(true)
    setCancelled(false)

    try {

      for (const mode of MODES) {

        if (controller.signal.aborted) {
          break
        }

        setActiveMode(mode)

        try {

          const response = await executeQuery(
            {
              question: cleanedQuestion,
              mode,
              allow_fallback: false,
            },
            controller.signal,
          )

          if (
            controller.signal.aborted ||
            controllerRef.current !== controller
          ) {
            break
          }

          setRuns((previous) => [
            ...previous,
            {
              mode,
              result: response,
              error: null,
            },
          ])

        } catch (err: unknown) {

          if (
            controller.signal.aborted ||
            controllerRef.current !== controller
          ) {
            break
          }

          setRuns((previous) => [
            ...previous,
            {
              mode,
              result: null,
              error: err instanceof Error
                ? err.message
                : 'Request failed.',
            },
          ])

        }

      }

    } finally {

      if (controllerRef.current === controller) {

        controllerRef.current = null

        setRunning(false)
        setActiveMode(null)

      }

    }
  }

  function cancelComparison() {

    controllerRef.current?.abort()
    controllerRef.current = null

    setRunning(false)
    setActiveMode(null)
    setCancelled(true)

  }

  const successfulRuns = runs.filter(
    (run) => run.result?.status === 'success',
  )

  const maxTime = Math.max(
    0.001,
    ...successfulRuns.map(
      (run) => run.result?.total_seconds ?? 0,
    ),
  )

  const modelSet = new Set(
    runs
      .filter((run) => run.result !== null)
      .map((run) => run.result?.model),
  )

  return (
    <section className="mx-auto max-w-5xl px-5 py-10 sm:px-8 lg:py-14">

      <h1 className="text-3xl font-semibold tracking-tight">
        Architecture benchmarks
      </h1>

      <p className="mt-2 text-sm text-muted-foreground">
        Compare Baseline, RAG and Enhanced pipelines
        using the same question.
      </p>

      {/* Benchmark composer */}

      <form
        onSubmit={runComparison}
        className="mt-7 rounded-md border border-border bg-card"
      >

        <Textarea
          aria-label="Benchmark question"
          placeholder="Enter a question to compare..."
          value={question}
          maxLength={1000}
          disabled={running}
          onChange={(event) => {
            setQuestion(event.target.value)
          }}
          className="min-h-28 resize-y rounded-none border-0 bg-transparent p-5 text-sm shadow-none dark:bg-transparent"
        />

        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border p-3">

          <span className="text-xs text-muted-foreground">
            3 architectures · Fallback disabled
          </span>

          {running ? (

            <Button
              type="button"
              variant="outline"
              onClick={cancelComparison}
            >
              <X size={15} />
              Cancel
            </Button>

          ) : (

            <Button
              type="submit"
              disabled={!question.trim()}
            >
              Run comparison
              <ArrowUpRight size={16} />
            </Button>

          )}

        </div>

      </form>

      <p className="mt-3 text-xs leading-relaxed text-muted-foreground">
        Each comparison sends three query requests.
        RAG and Enhanced also perform vector retrieval.
        SQL correction may require additional generation.
      </p>

      {/* Architecture execution status */}

      <div className="mt-8 border-y border-border py-2">

        {MODES.map((mode) => {

          const run = runs.find(
            (item) => item.mode === mode,
          )

          const active = activeMode === mode

          return (

            <div
              key={mode}
              className="flex items-center justify-between gap-3 border-b border-border py-4 last:border-b-0"
            >

              <div>

                <h2 className="text-sm font-medium">
                  {MODE_LABELS[mode]}
                </h2>

                <p className="mt-1 text-xs text-muted-foreground">
                  {DESCRIPTIONS[mode]}
                </p>

              </div>

              {active ? (

                <span className="flex items-center gap-2 text-xs text-primary">
                  <LoaderCircle
                    size={14}
                    className="animate-spin motion-reduce:animate-none"
                  />
                  Running
                </span>

              ) : run?.error ? (

                <span className="text-xs text-error">
                  Failed
                </span>

              ) : run?.result ? (

                <span className={
                  run.result.status === 'success'
                    ? 'text-xs text-success'
                    : 'text-xs text-warning'
                }>
                  {run.result.status.replace(/_/g, ' ')}
                </span>

              ) : (

                <span className="text-xs text-muted-foreground">
                  {cancelled ? 'Not completed' : 'Pending'}
                </span>

              )}

            </div>

          )
        })}

      </div>

      {cancelled && (

        <p className="mt-4 text-xs text-warning">
          Comparison cancelled. Completed results
          are retained.
        </p>

      )}

      {/* Comparison results */}

      {runs.length > 0 && (

        <div className="mt-8 space-y-6">

          <div>

            <h2 className="text-lg font-medium">
              Performance comparison
            </h2>

            <p className="mt-2 wrap-break-words text-sm text-muted-foreground">
              {submittedQuestion}
            </p>

          </div>

          <div className="overflow-x-auto rounded-md border border-border">

            <table className="w-full min-w-170 text-left text-sm">

              <thead className="bg-card text-xs text-muted-foreground">

                <tr>
                  <th className="p-3">Architecture</th>
                  <th className="p-3">Latency</th>
                  <th className="p-3">Tokens</th>
                  <th className="p-3">Schema</th>
                  <th className="p-3">Rows</th>
                  <th className="p-3">Status</th>
                </tr>

              </thead>

              <tbody>

                {runs.map((run) => (

                  <tr
                    key={run.mode}
                    className="border-t border-border"
                  >

                    <td className="p-3 font-medium">
                      {MODE_LABELS[run.mode]}
                    </td>

                    <td className="p-3 tabular-nums">
                      {run.result
                        ? `${run.result.total_seconds.toFixed(2)} s`
                        : '—'}
                    </td>

                    <td className="p-3 tabular-nums">
                      {run.result?.total_tokens?.toLocaleString('en-IN')
                        ?? '—'}
                    </td>

                    <td className="p-3">
                      {run.result?.schema_linking
                        ? `${run.result.schema_linking.selected_table_count} / ${run.result.schema_linking.original_table_count}`
                        : run.result
                          ? 'Full schema'
                          : '—'}
                    </td>

                    <td className="p-3 tabular-nums">
                      {run.result?.execution?.row_count
                        ?? '—'}
                    </td>

                    <td className="p-3 text-xs">
                      {run.error
                        ? 'Failed'
                        : run.result?.status.replace(/_/g, ' ')}
                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

          {/* Measured latency bars */}

          {successfulRuns.length > 0 && (

            <div className="border-b border-border pb-6">

              <h3 className="mb-5 text-sm font-medium">
                End-to-end backend latency
              </h3>

              <div className="space-y-5">

                {successfulRuns.map((run) => {

                  const seconds =
                    run.result?.total_seconds ?? 0

                  return (

                    <div key={run.mode}>

                      <div className="mb-2 flex justify-between gap-3 text-xs">

                        <span className="text-muted-foreground">
                          {MODE_LABELS[run.mode]}
                        </span>

                        <span className="tabular-nums">
                          {seconds.toFixed(2)} s
                        </span>

                      </div>

                      <div className="h-3 overflow-hidden rounded-sm bg-secondary">

                        <div
                          className={
                            run.mode === 'enhanced'
                              ? 'h-full bg-primary'
                              : 'h-full bg-muted-foreground/60'
                          }
                          style={{
                            width: `${seconds / maxTime * 100}%`,
                          }}
                        />

                      </div>

                    </div>

                  )
                })}

              </div>

            </div>

          )}

          {/* Actual answers and generated SQL */}

          <div>

            <h3 className="mb-4 text-sm font-medium">
              Answers and generated SQL
            </h3>

            <div className="space-y-4">

              {runs.map((run) => (

                <details
                  key={run.mode}
                  className="rounded-md border border-border p-4"
                >

                  <summary className="cursor-pointer text-sm font-medium">
                    {MODE_LABELS[run.mode]}
                  </summary>

                  {run.error ? (

                    <p className="mt-3 text-sm text-error">
                      {run.error}
                    </p>

                  ) : run.result && (

                    <div className="mt-4 space-y-3">

                      <p className="text-sm">
                        {run.result.answer}
                      </p>

                      <p className="text-xs text-muted-foreground">
                        {run.result.explanation}
                      </p>

                      <p className="break-all font-mono text-xs text-muted-foreground">
                        Model: {run.result.model}
                      </p>

                      {run.result.sql && (

                        <pre className="overflow-x-auto whitespace-pre-wrap break-all rounded-sm bg-card p-3 font-mono text-xs leading-relaxed">
                          {run.result.execution?.validated_sql
                            ?? run.result.sql}
                        </pre>

                      )}

                    </div>

                  )}

                </details>

              ))}

            </div>

          </div>

          {modelSet.size > 1 && (

            <p className="text-xs text-warning">
              Different generation models were reported.
              Treat this comparison with caution.
            </p>

          )}

          <p className="text-xs leading-relaxed text-muted-foreground">
            These are individual live measurements,
            not average benchmark results. Generation
            tokens exclude embeddings and unreported
            failed requests. Successful execution does
            not establish answer correctness.
          </p>

        </div>

      )}

      {!running && runs.length === 0 && (

        <div className="py-12 text-center">

          <BarChart3
            size={30}
            strokeWidth={1.5}
            className="mx-auto mb-3 text-muted-foreground"
          />

          <p className="text-sm font-medium">
            No comparison results yet
          </p>

          <p className="mt-2 text-xs text-muted-foreground">
            Enter a question to benchmark the three pipelines.
          </p>

        </div>

      )}

    </section>
  )
}
