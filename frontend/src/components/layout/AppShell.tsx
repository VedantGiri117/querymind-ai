
import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'

import {
  GitBranch,
  Menu,
  PanelLeftClose,
  PanelLeftOpen,
} from 'lucide-react'

import { Button } from '@/components/ui/button'

import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetTitle,
} from '@/components/ui/sheet'

import { checkBackendHealth } from '@/lib/api'
import { cn } from '@/lib/utils'

import { Sidebar } from './Sidebar'

import type {
  BackendStatus,
  Page,
} from './Sidebar'

const pageTitles: Record<Page, string> = {
  workspace: 'Query workspace',
  history: 'Query history',
  schema: 'Schema explorer',
  knowledge: 'Knowledge base',
  benchmarks: 'Benchmarks',
}

interface AppShellProps {
  activePage: Page
  onNavigate: (page: Page) => void
  onNewQuery: () => void
  children: ReactNode
}

export function AppShell({
  activePage,
  onNavigate,
  onNewQuery,
  children,
}: AppShellProps) {

  const [collapsed, setCollapsed] = useState(false)

  const [mobileOpen, setMobileOpen] = useState(false)

  const [backendStatus, setBackendStatus] =
    useState<BackendStatus>('checking')

  const [healthRefresh, setHealthRefresh] =
    useState(0)

  // Check actual backend health on mount and refresh.

  useEffect(() => {
    const controller = new AbortController()

    async function loadHealth() {

      const healthy = await checkBackendHealth(
        controller.signal,
      )

      if (!controller.signal.aborted) {
        setBackendStatus(
          healthy ? 'healthy' : 'unavailable',
        )
      }
    }

    void loadHealth()

    return () => {
      controller.abort()
    }
  }, [healthRefresh])

  function refreshHealth() {
    setBackendStatus('checking')
    setHealthRefresh((previous) => previous + 1)
  }

  function navigate(page: Page) {
    onNavigate(page)
    setMobileOpen(false)
  }

  function newQuery() {
    onNewQuery()
    setMobileOpen(false)
  }

  const sidebarProps = {
    activePage,
    backendStatus,
    onNavigate: navigate,
    onNewQuery: newQuery,
    onRefreshHealth: refreshHealth,
  }

  return (
    <div className="flex h-dvh overflow-hidden bg-background text-foreground">

      {/* Desktop sidebar */}

      <aside
        className={cn(
          'hidden shrink-0 border-r border-border transition-[width] duration-150 md:block',

          collapsed
            ? 'w-16'
            : 'w-64',
        )}
      >

        <Sidebar
          {...sidebarProps}
          collapsed={collapsed}
        />

      </aside>

      {/* Mobile sidebar */}

      <Sheet
        open={mobileOpen}
        onOpenChange={setMobileOpen}
      >
        <SheetContent
          side="left"
          className="w-72 gap-0 bg-sidebar p-0"
        >

          <SheetTitle className="sr-only">
            Workspace navigation
          </SheetTitle>

          <SheetDescription className="sr-only">
            Navigate between QueryMind pages.
          </SheetDescription>

          <Sidebar {...sidebarProps} />

        </SheetContent>
      </Sheet>

      {/* Main application area */}

      <div className="flex min-w-0 flex-1 flex-col">

        <header className="flex h-14 shrink-0 items-center justify-between gap-3 border-b border-border px-4">

          <div className="flex min-w-0 items-center gap-3">

            {/* Mobile navigation trigger */}

            <Button
              variant="ghost"
              size="icon"
              className="md:hidden"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={18} />
            </Button>

            {/* Desktop collapse trigger */}

            <Button
              variant="ghost"
              size="icon"
              className="hidden md:inline-flex"
              onClick={() => {
                setCollapsed((previous) => !previous)
              }}
              aria-label={
                collapsed
                  ? 'Expand sidebar'
                  : 'Collapse sidebar'
              }
              aria-expanded={!collapsed}
            >

              {collapsed
                ? <PanelLeftOpen size={17} />
                : <PanelLeftClose size={17} />
              }

            </Button>

            {/* Breadcrumb */}

            <div className="flex min-w-0 items-center gap-2 text-xs">

              <span className="hidden text-muted-foreground sm:inline">
                Workspace
              </span>

              <span className="hidden text-muted-foreground sm:inline">
                /
              </span>

              <span className="truncate font-medium">
                {pageTitles[activePage]}
              </span>

            </div>

          </div>

          {/* Repository link */}

          <a
            href="https://github.com/VedantGiri117/querymind-ai"
            target="_blank"
            rel="noopener noreferrer"
            aria-label="QueryMind GitHub repository"
            className="flex shrink-0 items-center gap-2 rounded-sm px-2 py-1.5 text-xs text-muted-foreground transition-colors hover:text-foreground"
          >

            <GitBranch size={16} />

            <span className="hidden sm:inline">
              GitHub
            </span>

          </a>

        </header>

        {/* Active page */}

        <main className="min-h-0 min-w-0 flex-1 overflow-y-auto">
          {children}
        </main>

      </div>

    </div>
  )
}
