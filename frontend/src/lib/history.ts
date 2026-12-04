
import type { QueryResponse } from '@/types/api'

export interface HistoryEntry {
  id: string
  createdAt: string
  result: QueryResponse
}

const STORAGE_KEY = 'querymind.history.v1'

const MAX_HISTORY = 20

function isHistoryEntry(
  value: unknown,
): value is HistoryEntry {

  if (
    typeof value !== 'object' ||
    value === null
  ) {
    return false
  }

  const entry = value as Partial<HistoryEntry>

  const result = entry.result

  return (
    typeof entry.id === 'string' &&
    typeof entry.createdAt === 'string' &&
    result !== undefined &&
    result !== null &&
    typeof result.question === 'string' &&
    typeof result.answer === 'string' &&
    typeof result.total_seconds === 'number' &&
    ['baseline', 'rag', 'enhanced'].includes(result.mode) &&
    [
      'success',
      'clarification_required',
      'unsupported',
    ].includes(result.status)
  )
}

export function loadHistory(): HistoryEntry[] {

  try {

    const raw = localStorage.getItem(STORAGE_KEY)

    if (!raw) {
      return []
    }

    const parsed: unknown = JSON.parse(raw)

    if (!Array.isArray(parsed)) {
      return []
    }

    return parsed
      .filter(isHistoryEntry)
      .slice(0, MAX_HISTORY)

  } catch {

    return []

  }
}

export function saveHistory(
  history: HistoryEntry[],
): boolean {

  try {

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(history.slice(0, MAX_HISTORY)),
    )

    return true

  } catch {

    return false

  }
}

export function addHistoryEntry(
  history: HistoryEntry[],
  result: QueryResponse,
): HistoryEntry[] {

  const entry: HistoryEntry = {
    id: crypto.randomUUID(),
    createdAt: new Date().toISOString(),
    result,
  }

  return [
    entry,
    ...history,
  ].slice(0, MAX_HISTORY)
}
