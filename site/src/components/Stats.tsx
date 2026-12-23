import { cn } from "cn"
import { useCountUp, useInView } from "./useInView"

const ROWS = [
  { label: "answer words", before: 66, after: 38, unit: "", decimals: 0 },
  { label: "generated tokens / run", before: 2703, after: 2242, unit: "", decimals: 0 },
  { label: "wall clock", before: 22.9, after: 20.3, unit: "s", decimals: 1 },
]

function Row({ r, run, i }: { r: (typeof ROWS)[number]; run: boolean; i: number }) {
  const before = useCountUp(r.before, run, 1200, r.decimals)
  const after = useCountUp(r.after, run, 1800, r.decimals)
  const pct = Math.round((1 - r.after / r.before) * 100)
  return (
    <div className="grid gap-2 border-b py-5 last:border-b-0 sm:grid-cols-[11rem_1fr_5rem] sm:items-center sm:gap-6">
      <div className="font-mono text-xs tracking-wide text-muted-foreground uppercase">{r.label}</div>
      <div className="space-y-1.5">
        <Bar width={100} run={run} delay={i * 120} tone="muted" value={`${before}${r.unit}`} />
        <Bar width={(r.after / r.before) * 100} run={run} delay={i * 120 + 300} tone="fg" value={`${after}${r.unit}`} />
      </div>
      <div className="font-mono text-2xl font-medium tabular-nums sm:text-right">−{run ? pct : 0}%</div>
    </div>
  )
}

function Bar({ width, run, delay, tone, value }: { width: number; run: boolean; delay: number; tone: "muted" | "fg"; value: string }) {
  return (
    <div className="flex items-center gap-3">
      <div className="h-5 flex-1">
        <div
          className={cn(
            "flex h-full items-center rounded-[3px] px-2 font-mono text-[11px] tabular-nums transition-[width] duration-[1400ms] ease-[cubic-bezier(.2,.7,.1,1)]",
            tone === "fg" ? "bg-foreground text-background" : "bg-muted text-muted-foreground"
          )}
          style={{ width: run ? `${width}%` : "0%", transitionDelay: `${delay}ms` }}
        >
          {value}
        </div>
      </div>
    </div>
  )
}

export default function Stats() {
  const [ref, inView] = useInView<HTMLDivElement>(0.25)
  return (
    <div ref={ref} className="rounded-xl border bg-card px-5 sm:px-8">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2 border-b py-4 font-mono text-xs text-muted-foreground">
        <span className="flex items-center gap-2"><span className="size-2.5 rounded-[2px] bg-muted ring-1 ring-border" /> no style</span>
        <span className="flex items-center gap-2"><span className="size-2.5 rounded-[2px] bg-foreground" /> concise</span>
        <span className="sm:ml-auto">Haiku 4.5 · 6 tasks · 10 runs/task/arm</span>
      </div>
      {ROWS.map((r, i) => (
        <Row key={r.label} r={r} run={inView} i={i} />
      ))}
      <div className="grid gap-2 border-t py-5 sm:grid-cols-[11rem_1fr_5rem] sm:items-center sm:gap-6">
        <div className="font-mono text-xs tracking-wide text-muted-foreground uppercase">hidden tests (tasks 1–5), both arms</div>
        <div className="flex gap-[2px]">
          {Array.from({ length: 50 }).map((_, i) => (
            <span
              key={i}
              className={cn(
                "h-5 flex-1 rounded-[2px] bg-success/80 transition-all duration-500",
                inView ? "scale-100 opacity-100" : "scale-50 opacity-0"
              )}
              style={{ transitionDelay: `${900 + i * 20}ms` }}
            />
          ))}
        </div>
        <div className="font-mono text-2xl font-medium tabular-nums text-success sm:text-right">50/50</div>
      </div>
    </div>
  )
}
