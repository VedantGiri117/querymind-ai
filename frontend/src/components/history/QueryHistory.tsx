
import { useState } from 'react'

import {
  ArrowUpRight,
  History,
  Search,
  Trash2,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

import type { HistoryEntry } from '@/lib/history'

interface QueryHistoryProps {
  entries: HistoryEntry[]
  storageAvailable: boolean
  onOpen: (entry: HistoryEntry) => void
  onDelete: (id: string) => void
  onClear: () => void
}

export function QueryHistory({
  entries,
  storageAvailable,
  onOpen,
  onDelete,
  onClear,
}: QueryHistoryProps) {

  const [search, setSearch] = useState('')

  const filtered = entries.filter((entry) => {

    const text = [
      entry.result.question,
      entry.result.mode,
      entry.result.answer,
    ].join(' ').toLowerCase()

    return text.includes(
      search.trim().toLowerCase(),
    )

  })

  return (
    <section className="mx-auto max-w-5xl px-5 py-10 sm:px-8 lg:py-14">

      <h1 className="text-3xl font-semibold tracking-tight">
        Query history
      </h1>

      <p className="mt-2 text-sm text-muted-foreground">
        Revisit previous questions and saved results.
      </p>

      <div className="mt-7 flex flex-wrap items-center gap-3">

        <div className="relative min-w-0 flex-1">

          <Search
            size={16}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground"
          />

          <Input
            aria-label="Search query history"
            placeholder="Search previous queries..."
            value={search}
            onChange={(event) => {
              setSearch(event.target.value)
            }}
            className="pl-9"
          />

        </div>

        <Button
          type="button"
          variant="outline"
          disabled={entries.length === 0}
          onClick={() => {

            if (
              window.confirm(
                'Delete all saved query history?',
              )
            ) {
              onClear()
            }

          }}
        >
          <Trash2 size={14} />
          Clear history
        </Button>

      </div>

      <div className="mt-4 flex flex-wrap justify-between gap-2 text-xs text-muted-foreground">

        <span>
          {filtered.length} of {entries.length} saved queries
        </span>

        <span>
          Stored on this browser
        </span>

      </div>

      {!storageAvailable && (

        <p role="alert" className="mt-4 text-xs text-warning">
          Browser storage is unavailable or full.
          New history may be lost when you reload.
        </p>

      )}

      <div className="mt-5 border-t border-border">

        {filtered.map((entry) => (

          <div
            key={entry.id}
            className="flex items-start gap-3 border-b border-border py-5"
          >

            <div className="min-w-0 flex-1">

              <button
                type="button"
                onClick={() => onOpen(entry)}
                className="wrap-break-words text-left text-sm font-medium transition-colors hover:text-primary"
              >
                {entry.result.question}
              </button>

              <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">

                <span className="capitalize">
                  {entry.result.mode}
                </span>

                <span>
                  {new Date(entry.createdAt).toLocaleString('en-IN')}
                </span>

                <span>
                  {entry.result.total_seconds.toFixed(2)} s
                </span>

                <span className={
                  entry.result.status === 'success'
                    ? 'text-success'
                    : 'text-warning'
                }>
                  {entry.result.status.replace(/_/g, ' ')}
                </span>

              </div>

              <p className="mt-2 truncate text-xs text-muted-foreground">
                {entry.result.answer}
              </p>

            </div>

            <Button
              type="button"
              variant="ghost"
              size="icon"
              aria-label="Open saved result"
              title="Open saved result"
              onClick={() => onOpen(entry)}
            >
              <ArrowUpRight size={17} />
            </Button>

            <Button
              type="button"
              variant="ghost"
              size="icon"
              aria-label="Delete saved query"
              title="Delete saved query"
              onClick={() => onDelete(entry.id)}
              className="text-muted-foreground hover:text-error"
            >
              <Trash2 size={16} />
            </Button>

          </div>

        ))}

        {filtered.length === 0 && (

          <div className="py-16 text-center">

            <History
              size={30}
              strokeWidth={1.5}
              className="mx-auto mb-4 text-muted-foreground"
            />

            <h2 className="text-sm font-medium">

              {entries.length === 0
                ? 'No saved queries'
                : 'No matching queries'}

            </h2>

            <p className="mt-2 text-xs text-muted-foreground">

              {entries.length === 0
                ? 'Your completed query responses will appear here.'
                : 'Try a different search term.'}

            </p>

          </div>

        )}

      </div>

      <p className="mt-5 text-xs leading-relaxed text-muted-foreground">
        Saved results are snapshots of previous executions.
        Opening them does not make an AI request or refresh
        the underlying database values.
      </p>

    </section>
  )
}
