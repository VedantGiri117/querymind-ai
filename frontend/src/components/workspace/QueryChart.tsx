
import { useState } from 'react'

import {
  BarChart,
  Bar,
  CartesianGrid,
  LineChart,
  Line,
  PieChart,
  Pie,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { BarChart3 } from 'lucide-react'

import {
  analyzeChart,
  buildChartData,
  canUsePie,
  formatChartNumber,
  formatColumnLabel,
} from '@/lib/charts'

import type {
  ChartKind,
} from '@/lib/charts'

import type {
  QueryExecution,
} from '@/types/api'

interface QueryChartProps {
  execution: QueryExecution
}

const PIE_COLORS = [
  'var(--chart-1)',
  'var(--chart-2)',
  'var(--chart-3)',
  'var(--chart-4)',
  'var(--chart-5)',
  '#B8A89A',
  '#648B9C',
  '#AA796F',
]

const axisStyle = {
  fill: 'var(--muted-foreground)',
  fontSize: 11,
}

export default function QueryChart({
  execution,
}: QueryChartProps) {

  const analysis = analyzeChart(execution)

  const [selectedMetric, setSelectedMetric] =
    useState('')

  const [selectedKind, setSelectedKind] =
    useState<ChartKind | null>(null)

  if (!analysis) {

    return (
      <div className="border border-border py-16 text-center">

        <BarChart3
          size={30}
          strokeWidth={1.5}
          className="mx-auto mb-4 text-muted-foreground"
        />

        <h3 className="text-sm font-medium">
          No suitable chart
        </h3>

        <p className="mx-auto mt-2 max-w-sm px-4 text-xs leading-relaxed text-muted-foreground">
          Charts require between 2 and 30 rows,
          a distinct category or date column,
          and a complete numerical measure.
          Your original results remain available
          in the Results tab.
        </p>

      </div>
    )
  }

  const metric =
    analysis.metrics.includes(selectedMetric)
      ? selectedMetric
      : analysis.metrics[0]

  const data = buildChartData(
    execution,
    analysis,
    metric,
  )

  const pieAvailable =
    !analysis.temporal &&
    canUsePie(data)

  const availableKinds: ChartKind[] = ['bar']

  if (analysis.temporal) {
    availableKinds.push('line')
  }

  if (pieAvailable) {
    availableKinds.push('pie')
  }

  const kind =
    selectedKind &&
    availableKinds.includes(selectedKind)
      ? selectedKind
      : analysis.defaultKind

  const metricLabel = formatColumnLabel(metric)

  const chartHeight =
    kind === 'bar'
      ? Math.max(300, data.length * 36 + 60)
      : 340

  const pieData = data.map((point, index) => ({
    ...point,
    fill: PIE_COLORS[index % PIE_COLORS.length],
  }))

  const tooltip = (
    <Tooltip
      contentStyle={{
        backgroundColor: 'var(--popover)',
        border: '1px solid var(--border)',
        borderRadius: '6px',
        fontSize: '12px',
      }}
      labelStyle={{
        color: 'var(--foreground)',
      }}
      itemStyle={{
        color: 'var(--foreground)',
      }}
      formatter={(value) =>
        typeof value === 'number'
          ? value.toLocaleString('en-IN', {
              maximumFractionDigits: 6,
            })
          : String(value ?? '')
      }
    />
  )

  return (
    <section className="space-y-5">

      {/* Chart heading and controls */}

      <div className="flex flex-wrap items-start justify-between gap-4">

        <div>

          <h3 className="text-sm font-medium">
            {metricLabel}
            {' by '}
            {formatColumnLabel(analysis.dimension)}
          </h3>

          <p className="mt-1 text-xs text-muted-foreground">
            {data.length} data points
            {' · '}
            Database query results
          </p>

        </div>

        <div className="flex flex-wrap items-center gap-2">

          {analysis.metrics.length > 1 && (

            <select
              aria-label="Chart metric"
              value={metric}
              onChange={(event) => {
                setSelectedMetric(event.target.value)
              }}
              className="max-w-48 rounded-sm border border-input bg-background px-3 py-2 text-xs"
            >

              {analysis.metrics.map((column) => (

                <option key={column} value={column}>
                  {formatColumnLabel(column)}
                </option>

              ))}

            </select>

          )}

          <select
            aria-label="Chart type"
            value={kind}
            onChange={(event) => {
              setSelectedKind(
                event.target.value as ChartKind,
              )
            }}
            className="rounded-sm border border-input bg-background px-3 py-2 text-xs"
          >

            <option value="bar">
              Bar chart
            </option>

            {analysis.temporal && (

              <option value="line">
                Line chart
              </option>

            )}

            {pieAvailable && (

              <option value="pie">
                Pie chart
              </option>

            )}

          </select>

        </div>

      </div>

      {/* Responsive visualisation */}

      <div
        className="min-w-0 rounded-md border border-border bg-background p-3 sm:p-5"
      >

        <div
          className="w-full min-w-0"
          style={{ height: chartHeight }}
        >

          <ResponsiveContainer
            width="100%"
            height="100%"
          >

            {kind === 'bar' ? (

              <BarChart
                data={data}
                layout="vertical"
                margin={{
                  top: 12,
                  right: 15,
                  bottom: 10,
                  left: 5,
                }}
              >

                <CartesianGrid
                  horizontal={false}
                  stroke="var(--border)"
                  strokeDasharray="3 4"
                />

                <XAxis
                  type="number"
                  tick={axisStyle}
                  tickFormatter={formatChartNumber}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  type="category"
                  dataKey="label"
                  width={115}
                  tick={axisStyle}
                  axisLine={false}
                  tickLine={false}
                  interval={0}
                  tickFormatter={(value) =>
                    String(value).length > 18
                      ? `${String(value).slice(0, 15)}...`
                      : String(value)
                  }
                />

                {tooltip}

                <Bar
                  dataKey="value"
                  name={metricLabel}
                  fill="var(--chart-1)"
                  radius={[0, 3, 3, 0]}
                  maxBarSize={26}
                  isAnimationActive={false}
                />

              </BarChart>

            ) : kind === 'line' ? (

              <LineChart
                data={data}
                margin={{
                  top: 15,
                  right: 20,
                  bottom: 15,
                  left: 5,
                }}
              >

                <CartesianGrid
                  vertical={false}
                  stroke="var(--border)"
                  strokeDasharray="3 4"
                />

                <XAxis
                  dataKey="label"
                  tick={axisStyle}
                  axisLine={false}
                  tickLine={false}
                  minTickGap={20}
                />

                <YAxis
                  tick={axisStyle}
                  tickFormatter={formatChartNumber}
                  axisLine={false}
                  tickLine={false}
                  width={65}
                />

                {tooltip}

                <Line
                  type="linear"
                  dataKey="value"
                  name={metricLabel}
                  stroke="var(--chart-1)"
                  strokeWidth={2}
                  dot={{
                    r: 3,
                    fill: 'var(--chart-1)',
                  }}
                  activeDot={{ r: 5 }}
                  isAnimationActive={false}
                />

              </LineChart>

            ) : (

              <PieChart>

                <Pie
                  data={pieData}
                  dataKey="value"
                  nameKey="label"
                  cx="50%"
                  cy="50%"
                  outerRadius="75%"
                  stroke="var(--background)"
                  strokeWidth={2}
                  isAnimationActive={false}
                />

                {tooltip}

              </PieChart>

            )}

          </ResponsiveContainer>

        </div>

        {kind === 'pie' && (

          <div className="flex flex-wrap justify-center gap-x-5 gap-y-3 border-t border-border pt-4">

            {pieData.map((point) => (

              <div
                key={point.label}
                className="flex items-center gap-2 text-xs text-muted-foreground"
              >

                <span
                  className="size-2.5 rounded-sm"
                  style={{ backgroundColor: point.fill }}
                />

                {point.label}

              </div>

            ))}

          </div>

        )}

      </div>

      {/* Honest chart limitations */}

      <p className="text-xs leading-relaxed text-muted-foreground">
        Visualisation uses returned database rows.
        For exact numerical values, use the Results tab.
      </p>

      {kind === 'pie' && (

        <p className="text-xs leading-relaxed text-warning">
          This chart shows proportions of the returned
          values, not necessarily the complete dataset.
          Use it only when the categories form a meaningful
          part-to-whole comparison.
        </p>

      )}

      {kind === 'line' && (

        <p className="text-xs text-muted-foreground">
          Dates are displayed in chronological order.
          Observation spacing is categorical.
        </p>

      )}

    </section>
  )
}
