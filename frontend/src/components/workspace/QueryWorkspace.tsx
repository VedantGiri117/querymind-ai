
import { useState } from 'react'
import type { FormEvent } from 'react'

import {
  AlertCircle,
  ArrowUpRight,
  Database,
  LoaderCircle,
  X,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

import { useQuery } from '@/hooks/useQuery'
import { QueryAnswer } from './QueryAnswer'

import type {
  QueryMode,
  QueryResponse,
} from '@/types/api'

interface QueryWorkspaceProps {
  initialResult?: QueryResponse | null
  onComplete?: (result: QueryResponse) => void
}

const exampleQuestions = [
  'How many customers are registered?',
  'UP mein 2025 mein total sales kitni hui?',
  'Show the top 5 states by revenue.',
]

const architectureDescriptions: Record<QueryMode, string> = {
  baseline:
    'Direct SQL generation using the full database schema.',

  rag:
    'Semantic retrieval with domain knowledge and verified SQL examples.',

  enhanced:
    'Entity linking, selective schema, BFS join planning and SQL correction.',
}

export function QueryWorkspace({
  initialResult = null,
  onComplete,
}: QueryWorkspaceProps) {

  const [question, setQuestion] =
    useState(initialResult?.question ?? '')

  const [mode, setMode] =
    useState<QueryMode>(
      initialResult?.mode ?? 'enhanced',
    )

  const [restored, setRestored] =
    useState(initialResult !== null)

  const {
    result,
    loading,
    error,
    runQuery,
    cancelQuery,
  } = useQuery(initialResult, onComplete)

  const canSubmit =
    question.trim().length > 0 &&
    !loading

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {

    event.preventDefault()

    if (!canSubmit) {
      return
    }

    setRestored(false)

    await runQuery(question, mode, true)

  }

  return (
    <section className="mx-auto max-w-5xl px-5 py-10 sm:px-8 lg:py-14">

      <div className="mb-7 flex items-center gap-2 text-xs text-muted-foreground">
        <Database size={14} />
        Indian retail / PostgreSQL
      </div>

      <h1 className="text-3xl font-semibold tracking-tight">
        Query workspace
      </h1>

      <p className="mt-2 text-sm text-muted-foreground">
        Explore your database using natural language.
      </p>

      <form
        onSubmit={handleSubmit}
        aria-busy={loading}
        className="mt-7 rounded-md border border-border bg-card"
      >

        <Textarea
          aria-label="Natural language query"
          placeholder="Ask a question about your data..."
          value={question}
          onChange={(event) => {
            setQuestion(event.target.value)
          }}
          onKeyDown={(event) => {

            if (
              event.key === 'Enter' &&
              (event.metaKey || event.ctrlKey)
            ) {

              event.preventDefault()

              if (canSubmit) {
                event.currentTarget.form?.requestSubmit()
              }

            }

          }}
          disabled={loading}
          maxLength={1000}
          className="min-h-32 resize-y rounded-none border-0 bg-transparent p-5 text-sm leading-relaxed shadow-none dark:bg-transparent"
        />

        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border p-3">

          <Select
            value={mode}
            onValueChange={(value) => {
              setMode(value as QueryMode)
            }}
            disabled={loading}
          >

            <SelectTrigger
              aria-label="Query architecture"
              className="w-40 bg-background"
            >
              <SelectValue />
            </SelectTrigger>

            <SelectContent>

              <SelectItem value="baseline">
                Baseline
              </SelectItem>

              <SelectItem value="rag">
                RAG
              </SelectItem>

              <SelectItem value="enhanced">
                Enhanced
              </SelectItem>

            </SelectContent>

          </Select>

          <div className="flex flex-wrap items-center gap-3">

            <span className="text-[11px] tabular-nums text-muted-foreground">
              {question.length}/1000
            </span>

            {loading ? (

              <Button
                type="button"
                variant="outline"
                onClick={cancelQuery}
              >
                <X size={15} />
                Cancel
              </Button>

            ) : (

              <Button
                type="submit"
                disabled={!canSubmit}
                className="gap-2 font-semibold"
              >
                Run query
                <ArrowUpRight size={16} />
              </Button>

            )}

          </div>

        </div>

      </form>

      <div className="mt-3 flex flex-wrap items-start justify-between gap-2">

        <p className="max-w-xl text-xs leading-relaxed text-muted-foreground">
          {architectureDescriptions[mode]}
        </p>

        <span className="hidden text-[11px] text-muted-foreground sm:inline">

          <kbd className="rounded border border-border px-1.5 py-0.5 font-mono">
            Ctrl / ⌘
          </kbd>

          {' + '}

          <kbd className="rounded border border-border px-1.5 py-0.5 font-mono">
            Enter
          </kbd>

        </span>

      </div>

      {!result && !loading && (

        <div className="mt-7">

          <p className="mb-3 text-xs text-muted-foreground">
            Try a question
          </p>

          <div className="flex flex-wrap gap-2">

            {exampleQuestions.map((example) => (

              <button
                key={example}
                type="button"
                onClick={() => setQuestion(example)}
                className="rounded-sm border border-border px-3 py-2 text-left text-xs text-muted-foreground transition-colors hover:border-primary/50 hover:text-foreground"
              >
                {example}
              </button>

            ))}

          </div>

        </div>

      )}

      {loading && (

        <div
          role="status"
          className="mt-12 border-t border-border py-12 text-center"
        >

          <LoaderCircle
            size={26}
            className="mx-auto mb-4 animate-spin text-primary motion-reduce:animate-none"
          />

          <h2 className="text-sm font-medium">
            Processing your query
          </h2>

          <p className="mt-2 text-xs text-muted-foreground">
            Waiting for the AI backend to return results.
          </p>

        </div>

      )}

      {error && (

        <div
          role="alert"
          className="mt-8 flex items-start gap-3 rounded-md border border-error/30 bg-error/5 p-4"
        >

          <AlertCircle
            size={18}
            className="mt-0.5 shrink-0 text-error"
          />

          <div>

            <h2 className="text-sm font-medium">
              Query not completed
            </h2>

            <p className="mt-1 text-sm text-muted-foreground">
              {error}
            </p>

          </div>

        </div>

      )}

      {result && !loading && (

        <>

          <div className="mt-6 text-xs text-muted-foreground">

            {restored
              ? 'Viewing a saved response. No new AI request was made.'
              : 'Results for:'}

            <p className="mt-2 wrap-break-words text-sm text-foreground">
              {result.question}
            </p>

          </div>

          <QueryAnswer result={result} />

        </>

      )}

      {!result && !loading && !error && (

        <div className="mt-12 border-t border-border py-12 text-center">

          <Database
            size={28}
            strokeWidth={1.5}
            className="mx-auto mb-4 text-muted-foreground"
          />

          <h2 className="text-sm font-medium">
            No query results yet
          </h2>

          <p className="mt-2 text-xs text-muted-foreground">
            Ask a question to explore your data.
          </p>

        </div>

      )}

    </section>
  )
}
