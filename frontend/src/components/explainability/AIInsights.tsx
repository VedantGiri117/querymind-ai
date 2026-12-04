
import type { QueryResponse } from '@/types/api'

interface AIInsightsProps {
  result: QueryResponse
}

function formatSeconds(
  value: number | null | undefined,
): string {
  return typeof value === 'number'
    ? `${value.toFixed(3)} s`
    : 'Unavailable'
}

function formatTokens(
  value: number | null | undefined,
): string {
  return typeof value === 'number'
    ? value.toLocaleString('en-IN')
    : 'Unavailable'
}

export function AIInsights({
  result,
}: AIInsightsProps) {

  const entities = result.entity_linking
  const retrieval = result.retrieval
  const correction = result.correction
  const schema = result.schema_linking

  const tokenMetrics = [
    {
      label: 'Input tokens',
      value: formatTokens(result.input_tokens),
    },
    {
      label: 'Output tokens',
      value: formatTokens(result.output_tokens),
    },
    {
      label: 'Total generation tokens',
      value: formatTokens(result.total_tokens),
    },
  ]

  const timings = [
    {
      label: 'Total pipeline',
      value: result.total_seconds,
    },
    {
      label: 'SQL generation and correction',
      value: result.latency_seconds,
    },
    {
      label: 'Database execution',
      value: result.execution?.execution_seconds,
    },
    {
      label: 'Context preparation',
      value: result.context_seconds,
    },
    {
      label: 'Entity linking',
      value: entities?.elapsed_seconds,
    },
    {
      label: 'Embedding generation',
      value: retrieval?.embedding_seconds,
    },
    {
      label: 'Vector retrieval',
      value: retrieval?.retrieval_seconds,
    },
  ].filter((item) =>
    typeof item.value === 'number',
  )

  return (
    <section className="space-y-8">

      {/* Architecture and model */}

      <div>

        <h3 className="text-sm font-medium">
          Execution insights
        </h3>

        <p className="mt-1 text-xs text-muted-foreground">
          Actual execution metadata reported by the backend.
        </p>

        <div className="mt-5 grid gap-5 border-y border-border py-5 sm:grid-cols-2">

          <div>
            <p className="text-xs text-muted-foreground">
              Architecture
            </p>

            <p className="mt-2 text-sm capitalize">
              {result.mode}
            </p>
          </div>

          <div>
            <p className="text-xs text-muted-foreground">
              Initial generation model
            </p>

            <p className="mt-2 break-all font-mono text-xs">
              {result.model}
            </p>
          </div>

          <div>
            <p className="text-xs text-muted-foreground">
              Model fallback
            </p>

            <p className="mt-2 text-sm">
              {result.fallback_used ? 'Used' : 'Not used'}
            </p>
          </div>

          <div>
            <p className="text-xs text-muted-foreground">
              Prompt characters
            </p>

            <p className="mt-2 text-sm tabular-nums">
              {result.prompt_characters?.toLocaleString('en-IN')
                ?? 'Unavailable'}
            </p>
          </div>

        </div>

      </div>

      {/* Schema optimisation — no visual graph */}

      {schema && (

        <div className="border-b border-border pb-6">

          <h4 className="text-sm font-medium">
            Schema optimisation
          </h4>

          <p className="mt-2 text-xs text-muted-foreground">
            Tables selected for the SQL generation context.
          </p>

          <div className="mt-5 grid grid-cols-2 gap-5 sm:grid-cols-3">

            <div>
              <p className="text-xs text-muted-foreground">
                Selected tables
              </p>

              <p className="mt-2 text-xl font-medium tabular-nums">
                {schema.selected_table_count}
                {' / '}
                {schema.original_table_count}
              </p>
            </div>

            <div>
              <p className="text-xs text-muted-foreground">
                Table reduction
              </p>

              <p className="mt-2 text-xl font-medium tabular-nums">
                {schema.table_reduction_pct.toFixed(2)}%
              </p>
            </div>

            <div>
              <p className="text-xs text-muted-foreground">
                Planned joins
              </p>

              <p className="mt-2 text-xl font-medium tabular-nums">
                {schema.joins.length}
              </p>
            </div>

            <div>
              <p className="text-xs text-muted-foreground">
                Selected columns
              </p>

              <p className="mt-2 text-xl font-medium tabular-nums">
                {schema.selected_column_count}
                {' / '}
                {schema.original_column_count}
              </p>
            </div>

          </div>

          <div className="mt-5 flex flex-wrap gap-2">

            {schema.selected_tables.map((table) => (

              <span
                key={table}
                className="rounded-sm border border-border bg-card px-2 py-1 font-mono text-xs text-muted-foreground"
              >
                {table}
              </span>

            ))}

          </div>

          {schema.used_full_schema_fallback && (

            <p className="mt-4 text-xs text-warning">
              Full-schema fallback was used.
              {' '}
              {schema.fallback_reason}
            </p>

          )}

          <p className="mt-4 text-xs text-muted-foreground">
            These tables and joins represent the context
            provided to SQL generation, not necessarily
            the exact executed query.
          </p>

        </div>

      )}

      {/* Token consumption */}

      <div>

        <h4 className="text-sm font-medium">
          Token consumption
        </h4>

        <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-3">

          {tokenMetrics.map((metric) => (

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

        <p className="mt-3 text-xs text-muted-foreground">
          Generation token counts exclude embedding
          requests and unreported failed requests.
        </p>

      </div>

      {/* Performance breakdown */}

      <div className="border-t border-border pt-6">

        <h4 className="text-sm font-medium">
          Performance breakdown
        </h4>

        <div className="mt-4 space-y-4">

          {timings.map((item) => {

            const percentage =
              result.total_seconds > 0
                ? Math.max(
                    0,
                    Math.min(
                      100,
                      Number(item.value) /
                      result.total_seconds * 100,
                    ),
                  )
                : 0

            return (

              <div key={item.label}>

                <div className="flex justify-between gap-3 text-xs">

                  <span className="text-muted-foreground">
                    {item.label}
                  </span>

                  <span className="tabular-nums">
                    {formatSeconds(item.value)}
                  </span>

                </div>

                <div className="mt-2 h-1.5 overflow-hidden rounded-sm bg-secondary">

                  <div
                    className="h-full rounded-sm bg-primary"
                    style={{ width: `${percentage}%` }}
                  />

                </div>

              </div>

            )
          })}

        </div>

        <p className="mt-4 text-xs text-muted-foreground">
          Some timings include other stages.
          These measurements are not additive.
        </p>

      </div>

      {/* Entity resolution */}

      <div className="border-t border-border pt-6">

        <h4 className="text-sm font-medium">
          Entity resolution
        </h4>

        {!entities ? (

          <p className="mt-3 text-xs text-muted-foreground">
            Deterministic entity linking is not enabled
            in this architecture.
          </p>

        ) : (

          <>

            <p className="mt-2 text-xs text-muted-foreground">
              {entities.entity_count} resolved entities
              {' · '}
              {entities.catalog_size} catalogue entries
            </p>

            <div className="mt-4 space-y-3">

              {entities.entities.map((entity) => (

                <div
                  key={`${entity.entity_type}-${entity.entity_id}`}
                  className="rounded-sm border border-border p-4"
                >

                  <div className="flex flex-wrap items-center gap-3">

                    <span className="text-sm text-muted-foreground">
                      {entity.mention}
                    </span>

                    <span className="text-primary">
                      →
                    </span>

                    <span className="text-sm font-medium">
                      {entity.canonical_name}
                    </span>

                  </div>

                  <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-xs text-muted-foreground">

                    <span>
                      Type: {entity.entity_type}
                    </span>

                    <span>
                      ID: {entity.entity_id}
                    </span>

                    <span>
                      Match: {entity.match_type}
                    </span>

                  </div>

                  <p className="mt-3 break-all font-mono text-xs">
                    {entity.table}.{entity.column}
                    {' = '}
                    {entity.entity_id}
                  </p>

                  {entity.parent_name && (

                    <p className="mt-2 text-xs text-muted-foreground">
                      Parent: {entity.parent_name}
                    </p>

                  )}

                </div>

              ))}

              {entities.entities.length === 0 && (

                <p className="text-xs text-muted-foreground">
                  No explicit database entities were resolved.
                </p>

              )}

            </div>

            {entities.requires_disambiguation && (

              <p className="mt-4 text-sm text-warning">
                Ambiguous entity mentions were detected.
              </p>

            )}

            {entities.ambiguous_entities?.length > 0 && (

              <pre className="mt-3 max-h-48 overflow-auto whitespace-pre-wrap break-all rounded-sm bg-card p-3 font-mono text-xs">
                {JSON.stringify(
                  entities.ambiguous_entities,
                  null,
                  2,
                )}
              </pre>

            )}

          </>

        )}

      </div>

      {/* Vector retrieval */}

      <div className="border-t border-border pt-6">

        <h4 className="text-sm font-medium">
          Retrieved knowledge
        </h4>

        {!retrieval ? (

          <p className="mt-3 text-xs text-muted-foreground">
            Vector retrieval metadata is unavailable
            for this query.
          </p>

        ) : (

          <>

            <p className="mt-2 break-all font-mono text-xs text-muted-foreground">
              {retrieval.embedding_model}
              {' · '}
              {retrieval.embedding_dimensions} dimensions
            </p>

            <p className="mt-2 text-xs text-muted-foreground">
              {retrieval.knowledge_count} knowledge documents
              {' · '}
              {retrieval.examples_count} SQL examples
            </p>

            {retrieval.excluded_document_count !== undefined && (

              <p className="mt-2 text-xs text-muted-foreground">
                {retrieval.excluded_document_count} incompatible
                documents excluded from the enhanced context.
              </p>

            )}

            <div className="mt-5 space-y-3">

              {(retrieval.documents ?? []).map((document) => {

                const similarity = document.similarity

                const validScore =
                  typeof similarity === 'number' &&
                  Number.isFinite(similarity)

                const percentage = validScore
                  ? Math.max(
                      0,
                      Math.min(100, similarity * 100),
                    )
                  : 0

                return (

                  <div
                    key={document.document_key}
                    className="rounded-sm border border-border p-4"
                  >

                    <div className="flex items-start justify-between gap-3">

                      <div>

                        <p className="text-sm font-medium">
                          {document.title}
                        </p>

                        <p className="mt-1 text-[11px] text-muted-foreground">
                          {document.document_type.replace(/_/g, ' ')}
                        </p>

                      </div>

                      <span className="font-mono text-xs tabular-nums text-primary">
                        {validScore
                          ? similarity.toFixed(3)
                          : 'N/A'}
                      </span>

                    </div>

                    <div className="mt-3 h-1.5 overflow-hidden rounded-sm bg-secondary">

                      <div
                        className="h-full rounded-sm bg-primary"
                        style={{ width: `${percentage}%` }}
                      />

                    </div>

                    <p className="mt-3 break-all font-mono text-[10px] text-muted-foreground">
                      {document.document_key}
                    </p>

                  </div>

                )
              })}

              {(retrieval.documents ?? []).length === 0 && (

                <p className="text-xs text-muted-foreground">
                  No retrieved documents are available.
                </p>

              )}

            </div>

            <p className="mt-3 text-xs text-muted-foreground">
              Scores represent cosine similarity,
              not confidence or answer accuracy.
            </p>

          </>

        )}

      </div>

      {/* SQL correction */}

      <div className="border-t border-border pt-6">

        <h4 className="text-sm font-medium">
          Execution-guided SQL correction
        </h4>

        {!correction ? (

          <p className="mt-3 text-xs text-muted-foreground">
            Automatic SQL correction is not enabled
            in this architecture.
          </p>

        ) : !correction.attempted ? (

          <p className="mt-3 text-sm text-success">
            No correction was required.
          </p>

        ) : (

          <div className="mt-4 space-y-3 rounded-sm border border-border p-4">

            <p className={
              correction.successful
                ? 'text-sm text-success'
                : 'text-sm text-warning'
            }>

              {correction.successful
                ? 'SQL correction successful'
                : 'SQL correction unsuccessful'}

            </p>

            <p className="text-xs text-muted-foreground">
              Attempts: {correction.attempts}
            </p>

            <p className="font-mono text-xs">
              SQLSTATE: {correction.sqlstate ?? 'Unavailable'}
            </p>

            <p className="text-xs text-muted-foreground">
              {correction.reason}
            </p>

            <p className="text-xs text-muted-foreground">
              Model: {correction.model ?? 'Unavailable'}
            </p>

            <p className="text-xs text-muted-foreground">
              Generation tokens: {formatTokens(correction.total_tokens)}
            </p>

            <p className="text-xs text-muted-foreground">
              Correction latency: {formatSeconds(correction.latency_seconds)}
            </p>

          </div>

        )}

      </div>

    </section>
  )
}
