
import test from 'node:test'
import assert from 'node:assert/strict'

import {
  formatCell,
  buildResultsCsv,
} from '../src/lib/results.ts'

import {
  analyzeChart,
  buildChartData,
  canUsePie,
  parseNumeric,
} from '../src/lib/charts.ts'

function execution(columns, rows) {
  return {
    columns,
    rows,
    row_count: rows.length,
    row_limit: 200,
    execution_seconds: 0,
    validated_sql: '',
  }
}

test('Indian number formatting', () => {
  assert.equal(formatCell(2000), '2,000')
})

test('Decimal precision is preserved', () => {
  assert.equal(
    formatCell('116008349.20'),
    '11,60,08,349.20',
  )
})

test('Negative decimal formatting', () => {
  assert.equal(
    formatCell('-123456.7800'),
    '-1,23,456.7800',
  )
})

test('NULL formatting', () => {
  assert.equal(formatCell(null), 'NULL')
})

test('CSV escapes commas and quotes', () => {
  const csv = buildResultsCsv(
    execution(
      ['name'],
      [{ name: 'Product, "A"' }],
    ),
  )

  assert.equal(
    csv,
    '"name"\r\n"Product, ""A"""',
  )
})

test('CSV mitigates common formula injection', () => {
  const csv = buildResultsCsv(
    execution(
      ['name'],
      [{ name: '=1+1' }],
    ),
  )

  assert.ok(csv.includes(`"'=1+1"`))
})

test('Numeric string parsing', () => {
  assert.equal(parseNumeric('1234.50'), 1234.5)
  assert.equal(parseNumeric(null), null)
})

test('Scalar results do not require charts', () => {
  const result = execution(
    ['value'],
    [{ value: 2000 }],
  )

  assert.equal(analyzeChart(result), null)
})

test('Categorical results select bar charts', () => {
  const result = execution(
    ['state_name', 'revenue'],
    [
      { state_name: 'Delhi', revenue: '200.00' },
      { state_name: 'Uttar Pradesh', revenue: '500.00' },
    ],
  )

  const analysis = analyzeChart(result)

  assert.equal(analysis.defaultKind, 'bar')
  assert.equal(analysis.dimension, 'state_name')
})

test('Numeric months select line charts', () => {
  const result = execution(
    ['month_number', 'revenue'],
    [
      { month_number: '10', revenue: '300' },
      { month_number: '2', revenue: '200' },
      { month_number: '1', revenue: '100' },
    ],
  )

  const analysis = analyzeChart(result)

  assert.equal(analysis.defaultKind, 'line')

  assert.deepEqual(
    buildChartData(result, analysis, 'revenue'),
    [
      { label: '01', value: 100 },
      { label: '02', value: 200 },
      { label: '10', value: 300 },
    ],
  )
})

test('Duplicate month labels are rejected', () => {
  const result = execution(
    ['month_number', 'revenue'],
    [
      { month_number: '1', revenue: '100' },
      { month_number: '01', revenue: '200' },
    ],
  )

  assert.equal(analyzeChart(result), null)
})

test('Pie charts reject negative values', () => {
  assert.equal(
    canUsePie([
      { label: 'A', value: -10 },
      { label: 'B', value: 20 },
    ]),
    false,
  )
})
