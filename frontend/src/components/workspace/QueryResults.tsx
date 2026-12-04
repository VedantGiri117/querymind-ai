
import { lazy, Suspense } from 'react'

import {
  Activity,
  BarChart3,
  Code2,
  Network,
  Table2,
} from 'lucide-react'

import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from '@/components/ui/tabs'

import { ResultTable } from './ResultTable'
import { SQLViewer } from './SQLViewer'

import { AIInsights } from '@/components/explainability/AIInsights'
import { SchemaGraph } from '@/components/schema/SchemaGraph'

import { analyzeChart } from '@/lib/charts'

import type { QueryResponse } from '@/types/api'

const QueryChart = lazy(
  () => import('./QueryChart'),
)

interface QueryResultsProps {
  result: QueryResponse
}

export function QueryResults({
  result,
}: QueryResultsProps) {

  if (
    result.status !== 'success' ||
    !result.execution
  ) {
    return null
  }

  const chartAvailable =
    analyzeChart(result.execution) !== null

  const schema = result.schema_linking

  return (
    <section className="mt-8 min-w-0">

      <Tabs
        defaultValue="results"
        className="min-w-0"
      >

        <div className="mb-5 overflow-x-auto">

          <TabsList className="w-max">

            <TabsTrigger value="results" className="gap-2">
              <Table2 size={15} />
              Results
            </TabsTrigger>

            {chartAvailable && (
              <TabsTrigger value="chart" className="gap-2">
                <BarChart3 size={15} />
                Chart
              </TabsTrigger>
            )}

            <TabsTrigger value="sql" className="gap-2">
              <Code2 size={15} />
              SQL
            </TabsTrigger>

            {schema && (
              <TabsTrigger value="schema" className="gap-2">
                <Network size={15} />
                Schema
              </TabsTrigger>
            )}

            <TabsTrigger value="insights" className="gap-2">
              <Activity size={15} />
              AI insights
            </TabsTrigger>

          </TabsList>

        </div>

        <TabsContent value="results" className="min-w-0">

          <ResultTable execution={result.execution} />

        </TabsContent>

        {chartAvailable && (

          <TabsContent value="chart" className="min-w-0">

            <Suspense
              fallback={
                <div
                  role="status"
                  className="py-12 text-center text-sm text-muted-foreground"
                >
                  Loading visualisation...
                </div>
              }
            >

              <QueryChart execution={result.execution} />

            </Suspense>

          </TabsContent>

        )}

        <TabsContent value="sql" className="min-w-0">

          <SQLViewer result={result} />

        </TabsContent>

        {schema && (

          <TabsContent value="schema" className="min-w-0">

            <div className="space-y-5">

              <h3 className="text-sm font-medium">
                Selected schema
              </h3>

              <div className="grid grid-cols-2 gap-4 border-y border-border py-4 sm:grid-cols-3">

                {[
                  {
                    label: 'Selected tables',
                    value: `${schema.selected_table_count} / ${schema.original_table_count}`,
                  },
                  {
                    label: 'Table reduction',
                    value: `${schema.table_reduction_pct.toFixed(2)}%`,
                  },
                  {
                    label: 'Planned joins',
                    value: schema.joins.length,
                  },
                ].map((metric) => (

                  <div key={metric.label}>

                    <p className="text-xs text-muted-foreground">
                      {metric.label}
                    </p>

                    <p className="mt-2 text-xl font-medium tabular-nums">
                      {metric.value}
                    </p>

                  </div>

                ))}

              </div>

              <SchemaGraph
                tables={schema.selected_tables}
                joins={schema.joins}
                bridgeTables={schema.bridge_tables}
              />

              <p className="text-xs leading-relaxed text-muted-foreground">
                This graph represents the schema context
                and join plan supplied to SQL generation.
                Inspect validated SQL to see the actual
                executed query.
              </p>

            </div>

          </TabsContent>

        )}

        <TabsContent value="insights" className="min-w-0">

          <AIInsights result={result} />

        </TabsContent>

      </Tabs>

    </section>
  )
}
