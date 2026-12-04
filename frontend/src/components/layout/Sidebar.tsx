
import {
  BarChart3,
  Database,
  History,
  Network,
  Plus,
  RefreshCw,
  Terminal,
} from 'lucide-react'

import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import { Logo } from './Logo'

export type Page =
  | 'workspace'
  | 'history'
  | 'schema'
  | 'knowledge'
  | 'benchmarks'

export type BackendStatus =
  | 'checking'
  | 'healthy'
  | 'unavailable'

const navigation = [
  {
    id: 'workspace',
    label: 'Query workspace',
    icon: Terminal,
  },
  {
    id: 'history',
    label: 'Query history',
    icon: History,
  },
  {
    id: 'schema',
    label: 'Schema explorer',
    icon: Network,
  },
  {
    id: 'benchmarks',
    label: 'Benchmarks',
    icon: BarChart3,
  },
] as const

interface SidebarProps {
  collapsed?: boolean
  activePage: Page
  backendStatus: BackendStatus
  onNavigate: (page: Page) => void
  onNewQuery: () => void
  onRefreshHealth: () => void
}

export function Sidebar({
  collapsed = false,
  activePage,
  backendStatus,
  onNavigate,
  onNewQuery,
  onRefreshHealth,
}: SidebarProps) {

  const statusLabel = {
    checking: 'Checking backend',
    healthy: 'Backend healthy',
    unavailable: 'Backend unavailable',
  }[backendStatus]

  return (
    <div className="flex h-full min-h-0 flex-col bg-sidebar text-sidebar-foreground">

      {/* Brand */}

      <div
        className={cn(
          'flex h-14 shrink-0 items-center',
          collapsed ? 'justify-center' : 'px-4',
        )}
      >
        <Logo collapsed={collapsed} />
      </div>

      {/* New query */}

      <div className="px-3 pb-5 pt-3">

        <Button
          onClick={onNewQuery}
          aria-label="New query"
          title="New query"
          className={cn(
            'w-full gap-2',
            !collapsed && 'justify-start',
          )}
        >
          <Plus size={16} />

          {!collapsed && 'New query'}
        </Button>

      </div>

      {/* Navigation */}

      <nav
        aria-label="Workspace navigation"
        className="flex flex-1 flex-col gap-1 overflow-y-auto px-2"
      >

        {!collapsed && (
          <p className="mb-2 px-2 text-[10px] font-medium uppercase tracking-wider text-muted-foreground">
            Workspace
          </p>
        )}

        {navigation.map((item) => {

          const Icon = item.icon
          const active = activePage === item.id

          return (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              aria-label={item.label}
              aria-current={active ? 'page' : undefined}
              title={item.label}
              className={cn(
                'relative flex h-9 shrink-0 items-center gap-3 rounded-sm text-sm transition-colors duration-150',

                collapsed
                  ? 'justify-center'
                  : 'px-3',

                active
                  ? 'bg-sidebar-accent text-sidebar-foreground'
                  : 'text-muted-foreground hover:bg-surface-hover hover:text-foreground',
              )}
            >

              {active && (
                <span className="absolute bottom-2 left-0 top-2 w-0.5 rounded-full bg-primary" />
              )}

              <Icon
                size={16}
                strokeWidth={1.7}
                className={cn(
                  'shrink-0',
                  active && 'text-primary',
                )}
              />

              {!collapsed && item.label}

            </button>
          )
        })}

      </nav>

      {/* Data source */}

      <div className="border-t border-sidebar-border p-3">

        {!collapsed && (
          <p className="mb-3 text-[10px] font-medium uppercase tracking-wider text-muted-foreground">
            Data source
          </p>
        )}

        <div
          className={cn(
            'flex items-center gap-3',
            collapsed && 'justify-center',
          )}
          title="Indian retail — synthetic PostgreSQL dataset"
        >
          <Database
            size={18}
            className="shrink-0 text-muted-foreground"
          />

          {!collapsed && (
            <div>
              <p className="text-sm font-medium">
                Indian retail
              </p>

              <p className="mt-1 text-[11px] text-muted-foreground">
                PostgreSQL · Synthetic data
              </p>
            </div>
          )}

        </div>

      </div>

      {/* Real backend health */}

      <div className="border-t border-sidebar-border p-3">

        <button
          onClick={onRefreshHealth}
          title={`${statusLabel}. Click to refresh.`}
          aria-label={`${statusLabel}. Refresh backend health.`}
          className={cn(
            'flex w-full items-center gap-2 rounded-sm py-1 text-xs text-muted-foreground',

            collapsed && 'justify-center',
          )}
        >

          <span
            className={cn(
              'size-2 shrink-0 rounded-full',

              backendStatus === 'healthy'
                && 'bg-success',

              backendStatus === 'checking'
                && 'bg-warning',

              backendStatus === 'unavailable'
                && 'bg-error',
            )}
          />

          {!collapsed && (
            <>
              <span className="flex-1 text-left">
                {statusLabel}
              </span>

              <RefreshCw size={12} />
            </>
          )}

        </button>

      </div>

    </div>
  )
}
