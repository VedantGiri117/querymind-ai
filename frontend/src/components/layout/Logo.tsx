
interface LogoProps {
  collapsed?: boolean
}

export function Logo({
  collapsed = false,
}: LogoProps) {
  return (
    <div
      className="flex items-center gap-2.5"
      aria-label="QueryMind AI"
    >
      <svg
        viewBox="0 0 48 48"
        fill="none"
        className="size-8 shrink-0 text-primary"
        aria-hidden="true"
      >
        <rect
          x="7"
          y="7"
          width="27"
          height="27"
          rx="4"
          stroke="currentColor"
          strokeWidth="3"
        />

        <path
          d="M15 16 H26 M15 23 H21 M29 29 L41 41"
          stroke="currentColor"
          strokeWidth="3"
          strokeLinecap="round"
        />
      </svg>

      {!collapsed && (
        <span className="whitespace-nowrap text-xl font-semibold tracking-tight">
          querymind
          <span className="text-primary">.</span>
        </span>
      )}
    </div>
  )
}
