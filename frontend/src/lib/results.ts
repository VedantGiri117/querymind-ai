
import type {
  CellValue,
  QueryExecution,
} from '@/types/api'

// Format numbers using the Indian numbering system
// without converting PostgreSQL decimal strings to floats.

function groupIndianNumber(value: string): string {
  const negative = value.startsWith('-')

  const unsigned = negative
    ? value.slice(1)
    : value

  const [integer, fraction] = unsigned.split('.')

  const lastThree = integer.slice(-3)
  const remaining = integer.slice(0, -3)

  const grouped = remaining
    ? remaining.replace(
        /\B(?=(\d{2})+(?!\d))/g,
        ',',
      ) + ',' + lastThree
    : lastThree

  return (
    (negative ? '-' : '') +
    grouped +
    (fraction !== undefined ? `.${fraction}` : '')
  )
}

export function formatCell(
  value: CellValue | undefined,
): string {

  if (value === null || value === undefined) {
    return 'NULL'
  }

  if (typeof value === 'boolean') {
    return value ? 'true' : 'false'
  }

  if (typeof value === 'number') {
    const text = String(value)

    return /^-?\d+(\.\d+)?$/.test(text)
      ? groupIndianNumber(text)
      : text
  }

  // Preserve decimal precision and trailing zeros.

  if (/^-?(0|[1-9]\d*)\.\d+$/.test(value)) {
    return groupIndianNumber(value)
  }

  return value
}

// Escape CSV values and reduce spreadsheet
// formula injection risks.

function escapeCsvCell(
  value: CellValue | undefined,
): string {

  if (value === null || value === undefined) {
    return ''
  }

  let text = String(value)

  const safeNumericString =
    /^-?\d+(\.\d+)?$/.test(text)

  if (
    typeof value === 'string' &&
    !safeNumericString &&
    (
      /^\s*[=+\-@]/.test(text) ||
      /^[\t\r\n]/.test(text)
    )
  ) {
    text = "'" + text
  }

  return `"${text.replace(/"/g, '""')}"`
}

export function buildResultsCsv(
  execution: QueryExecution,
): string {

  const header = execution.columns
    .map(escapeCsvCell)
    .join(',')

  const rows = execution.rows.map((row) =>
    execution.columns
      .map((column) => escapeCsvCell(row[column]))
      .join(','),
  )

  return [header, ...rows].join('\r\n')
}

export function downloadResultsCsv(
  execution: QueryExecution,
): void {

  const csv = buildResultsCsv(execution)

  // UTF-8 BOM improves compatibility with
  // spreadsheet applications.

  const blob = new Blob(
    ['\uFEFF', csv],
    {
      type: 'text/csv;charset=utf-8;',
    },
  )

  const url = URL.createObjectURL(blob)

  const link = document.createElement('a')

  const timestamp = new Date()
    .toISOString()
    .replace(/[:.]/g, '-')

  link.href = url

  link.download =
    `querymind-results-${timestamp}.csv`

  document.body.appendChild(link)

  link.click()
  link.remove()

  window.setTimeout(() => {
    URL.revokeObjectURL(url)
  }, 1000)
}
