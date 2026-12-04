
import type {
  CellValue,
  QueryExecution,
} from '@/types/api'

export type ChartKind =
  | 'bar'
  | 'line'
  | 'pie'

export interface ChartPoint {
  label: string
  value: number
}

export interface ChartAnalysis {
  dimension: string
  metrics: string[]
  temporal: boolean
  defaultKind: ChartKind
}

export function parseNumeric(
  value: CellValue | undefined,
): number | null {

  if (typeof value === 'number') {
    return Number.isFinite(value)
      ? value
      : null
  }

  if (
    typeof value === 'string' &&
    /^-?\d+(\.\d+)?$/.test(value)
  ) {

    const number = Number(value)

    return Number.isFinite(number)
      ? number
      : null
  }

  return null
}

// Avoid treating identifiers as analytical measures.

function isIdentifier(column: string): boolean {
  return /(^id$|_id$|_code$|^id_)/i.test(column)
}

// Recognise numeric month columns.

function isMonthColumn(column: string): boolean {
  return /^(month|month_number)$/i.test(column)
}

function isTemporalColumn(
  column: string,
  values: CellValue[],
): boolean {

  if (values.length === 0) {
    return false
  }

  // Support numeric months from EXTRACT(MONTH).

  if (isMonthColumn(column)) {

    return values.every((value) => {

      const month = parseNumeric(value)

      return (
        month !== null &&
        Number.isInteger(month) &&
        month >= 1 &&
        month <= 12
      )

    })
  }

  // Recognise calendar years.

  if (/(^|_)year$/i.test(column)) {

    return values.every((value) =>
      /^\d{4}$/.test(String(value)),
    )

  }

  // Recognise YYYY-MM and YYYY-MM-DD formats.

  return values.every((value) => {

    if (
      typeof value !== 'string' ||
      !/^\d{4}-\d{2}(-\d{2})?$/.test(value)
    ) {
      return false
    }

    const date =
      value.length === 7
        ? `${value}-01`
        : value

    const timestamp = Date.parse(date)

    return (
      Number.isFinite(timestamp) &&
      new Date(timestamp)
        .toISOString()
        .slice(0, 10) === date
    )
  })
}

// Normalise numeric months for chronological sorting.

function normalizeDimension(
  value: CellValue,
  column: string,
  temporal: boolean,
): string {

  if (temporal && isMonthColumn(column)) {

    const month = parseNumeric(value)

    if (month !== null) {
      return String(month).padStart(2, '0')
    }

  }

  return String(value)
}

export function analyzeChart(
  execution: QueryExecution,
): ChartAnalysis | null {

  const { rows, columns } = execution

  // Scalar answers and large, dense result sets
  // are better displayed in the existing table.

  if (
    rows.length < 2 ||
    rows.length > 30 ||
    columns.length < 2
  ) {
    return null
  }

  const temporalColumns = columns.filter(
    (column) =>
      isTemporalColumn(
        column,
        rows.map((row) => row[column]),
      ),
  )

  // Identify complete numerical measures.

  const metrics = columns.filter((column) => {

    if (
      isIdentifier(column) ||
      temporalColumns.includes(column)
    ) {
      return false
    }

    return rows.every(
      (row) =>
        parseNumeric(row[column]) !== null,
    )
  })

  if (metrics.length === 0) {
    return null
  }

  // Identify unique categorical or temporal dimensions.

  const dimensions = columns.filter((column) => {

    if (metrics.includes(column)) {
      return false
    }

    const values = rows.map(
      (row) => row[column],
    )

    const temporal =
      temporalColumns.includes(column)

    if (
      !temporal &&
      !values.every(
        (value) =>
          typeof value === 'string' &&
          value.trim().length > 0 &&
          parseNumeric(value) === null,
      )
    ) {
      return false
    }

    // Reject duplicate category labels.
    // Normalise equivalent month values such as
    // 1, "01" and "1.0" before checking uniqueness.

    const labels = values.map((value) =>
      normalizeDimension(
        value,
        column,
        temporal,
      ),
    )

    return (
      new Set(labels).size === rows.length
    )
  })

  const dimension =
    dimensions.find((column) =>
      temporalColumns.includes(column),
    ) ?? dimensions[0]

  if (!dimension) {
    return null
  }

  const temporal =
    temporalColumns.includes(dimension)

  return {
    dimension,
    metrics,
    temporal,
    defaultKind: temporal ? 'line' : 'bar',
  }
}

export function buildChartData(
  execution: QueryExecution,
  analysis: ChartAnalysis,
  metric: string,
): ChartPoint[] {

  if (!analysis.metrics.includes(metric)) {
    return []
  }

  const points: ChartPoint[] = []

  for (const row of execution.rows) {

    const value = parseNumeric(row[metric])

    if (value === null) {
      continue
    }

    const label = normalizeDimension(
      row[analysis.dimension],
      analysis.dimension,
      analysis.temporal,
    )

    points.push({
      label,
      value,
    })
  }

  // Sort dates, years and normalised months.

  if (analysis.temporal) {

    points.sort((first, second) =>
      first.label.localeCompare(second.label),
    )

  }

  return points
}

export function canUsePie(
  points: ChartPoint[],
): boolean {

  return (
    points.length >= 2 &&
    points.length <= 8 &&
    points.every((point) => point.value >= 0) &&
    points.some((point) => point.value > 0)
  )
}

export function formatChartNumber(
  value: number,
): string {

  return new Intl.NumberFormat('en-IN', {
    notation: 'compact',
    maximumFractionDigits: 2,
  }).format(value)
}

export function formatColumnLabel(
  column: string,
): string {

  return column
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (letter) =>
      letter.toUpperCase(),
    )
}
