
import { useState } from 'react'

import {
  ChevronLeft,
  ChevronRight,
  Database,
  Download,
} from 'lucide-react'

import { Button } from '@/components/ui/button'

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

import {
  downloadResultsCsv,
  formatCell,
} from '@/lib/results'

import type {
  QueryExecution,
} from '@/types/api'

interface ResultTableProps {
  execution: QueryExecution
}

const PAGE_SIZE = 10

export function ResultTable({
  execution,
}: ResultTableProps) {

  const [page, setPage] = useState(1)

  const { columns, rows } = execution

  const totalPages = Math.max(
    1,
    Math.ceil(rows.length / PAGE_SIZE),
  )

  const currentPage = Math.min(page, totalPages)

  const startIndex =
    (currentPage - 1) * PAGE_SIZE

  const endIndex = Math.min(
    startIndex + PAGE_SIZE,
    rows.length,
  )

  const visibleRows = rows.slice(
    startIndex,
    endIndex,
  )

  return (
    <section className="space-y-4">

      {/* Table toolbar */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div>

          <h3 className="text-sm font-medium">
            Query results
          </h3>

          <p className="mt-1 text-xs text-muted-foreground">

            {rows.length.toLocaleString('en-IN')}
            {' '}
            {rows.length === 1 ? 'row' : 'rows'}

            {' · '}

            {columns.length}
            {' '}
            {columns.length === 1 ? 'column' : 'columns'}

          </p>

        </div>

        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={rows.length === 0}
          onClick={() => downloadResultsCsv(execution)}
        >

          <Download size={14} />

          Export CSV

        </Button>

      </div>

      {/* Results table */}

      <div className="overflow-hidden rounded-md border border-border">

        <Table className="min-w-full">

          <TableHeader className="bg-card">

            <TableRow className="hover:bg-transparent">

              <TableHead className="w-12 text-xs text-muted-foreground">
                #
              </TableHead>

              {columns.map((column) => (

                <TableHead
                  key={column}
                  title={column}
                  className="whitespace-nowrap font-mono text-xs"
                >

                  {column}

                </TableHead>

              ))}

            </TableRow>

          </TableHeader>

          <TableBody>

            {visibleRows.map((row, index) => (

              <TableRow
                key={startIndex + index}
                className="hover:bg-surface-hover"
              >

                <TableCell className="text-xs tabular-nums text-muted-foreground">

                  {startIndex + index + 1}

                </TableCell>

                {columns.map((column) => {

                  const value = row[column]

                  const isNull =
                    value === null ||
                    value === undefined

                  return (

                    <TableCell
                      key={column}
                      className="whitespace-nowrap font-mono text-xs tabular-nums"
                    >

                      <span
                        title={isNull ? 'NULL' : String(value)}
                        className={
                          isNull
                            ? 'italic text-muted-foreground'
                            : undefined
                        }
                      >

                        {formatCell(value)}

                      </span>

                    </TableCell>

                  )

                })}

              </TableRow>

            ))}

            {rows.length === 0 && (

              <TableRow className="hover:bg-transparent">

                <TableCell
                  colSpan={columns.length + 1}
                  className="py-12 text-center"
                >

                  <Database
                    size={24}
                    className="mx-auto mb-3 text-muted-foreground"
                  />

                  <p className="text-sm">
                    No matching records
                  </p>

                  <p className="mt-1 text-xs text-muted-foreground">
                    Try changing your query filters.
                  </p>

                </TableCell>

              </TableRow>

            )}

          </TableBody>

        </Table>

      </div>

      {/* Pagination */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <p className="text-xs text-muted-foreground">

          Showing {rows.length === 0 ? 0 : startIndex + 1}
          {'–'}
          {endIndex}
          {' of '}
          {rows.length} rows

        </p>

        <div className="flex items-center gap-2">

          <Button
            type="button"
            variant="outline"
            size="icon"
            aria-label="Previous page"
            disabled={currentPage <= 1}
            onClick={() => {
              setPage(currentPage - 1)
            }}
          >

            <ChevronLeft size={16} />

          </Button>

          <span className="px-2 text-xs tabular-nums text-muted-foreground">

            {currentPage} / {totalPages}

          </span>

          <Button
            type="button"
            variant="outline"
            size="icon"
            aria-label="Next page"
            disabled={currentPage >= totalPages}
            onClick={() => {
              setPage(currentPage + 1)
            }}
          >

            <ChevronRight size={16} />

          </Button>

        </div>

      </div>

      {execution.row_count >= execution.row_limit && (

        <p className="text-xs leading-relaxed text-warning">

          The result reached the server's
          {' '}
          {execution.row_limit}
          {' '}
          row limit. Additional matching records may exist.

        </p>

      )}

    </section>
  )
}
