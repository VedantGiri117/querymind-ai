
import { useRef, useState } from 'react'

import { AppShell } from '@/components/layout/AppShell'
import { QueryWorkspace } from '@/components/workspace/QueryWorkspace'
import { QueryHistory } from '@/components/history/QueryHistory'
import { Benchmarks } from '@/components/benchmarks/Benchmarks'
import { SchemaExplorer } from '@/components/schema/SchemaExplorer'

import {
  addHistoryEntry,
  loadHistory,
  saveHistory,
} from '@/lib/history'

import type { HistoryEntry } from '@/lib/history'
import type { Page } from '@/components/layout/Sidebar'
import type { QueryResponse } from '@/types/api'

function App() {

  const [activePage, setActivePage] =
    useState<Page>('workspace')

  const [queryKey, setQueryKey] =
    useState(0)

  const [restoredResult, setRestoredResult] =
    useState<QueryResponse | null>(null)

  const [history, setHistory] =
    useState<HistoryEntry[]>(loadHistory)

  const historyRef = useRef(history)

  const [storageAvailable, setStorageAvailable] =
    useState(true)

  function updateHistory(next: HistoryEntry[]) {

    historyRef.current = next

    setHistory(next)

    setStorageAvailable(
      saveHistory(next),
    )
  }

  function rememberQuery(result: QueryResponse) {

    updateHistory(
      addHistoryEntry(historyRef.current, result),
    )

    setRestoredResult(result)
  }

  function startNewQuery() {

    setActivePage('workspace')
    setRestoredResult(null)
    setQueryKey((previous) => previous + 1)
  }

  function openHistoryEntry(entry: HistoryEntry) {

    setRestoredResult(entry.result)
    setActivePage('workspace')
    setQueryKey((previous) => previous + 1)
  }

  function deleteHistoryEntry(id: string) {

    updateHistory(
      historyRef.current.filter(
        (entry) => entry.id !== id,
      ),
    )
  }

  function clearHistory() {
    updateHistory([])
  }

  function renderPage() {

    if (activePage === 'workspace') {

      return (
        <QueryWorkspace
          key={queryKey}
          initialResult={restoredResult}
          onComplete={rememberQuery}
        />
      )
    }

    if (activePage === 'history') {

      return (
        <QueryHistory
          entries={history}
          storageAvailable={storageAvailable}
          onOpen={openHistoryEntry}
          onDelete={deleteHistoryEntry}
          onClear={clearHistory}
        />
      )
    }

    if (activePage === 'benchmarks') {
      return <Benchmarks />
    }

    if (activePage === 'schema') {
      return <SchemaExplorer />
    }

    return (
      <section className="mx-auto max-w-5xl px-5 py-10">

        <h1 className="text-3xl font-semibold">
          Knowledge base
        </h1>

        <p className="mt-3 text-sm text-muted-foreground">
          Retrieved knowledge is available within
          the AI insights panel.
        </p>

      </section>
    )
  }

  return (
    <AppShell
      activePage={activePage}
      onNavigate={setActivePage}
      onNewQuery={startNewQuery}
    >
      {renderPage()}
    </AppShell>
  )
}

export default App
