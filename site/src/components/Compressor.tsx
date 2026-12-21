import { useEffect, useMemo, useState } from "react"
import { cn } from "cn"

// Scenario markup, space-separated:
//   word         verbose only, dropped on compress
//   [a|b]        kept: shows a, becomes b   ([a] keeps a as-is, ~ is a space)
//   {x}          inserted only in the compressed answer
//   ¶ / ¶¶       line break / blank line in the compressed answer
const SCENARIOS = [
  {
    id: "shipped",
    prompt: "implement duration.py per the contract",
    text: "[Done.] Great question! I've gone ahead and carefully reviewed the codebase, and I'm happy to report that [`duration.py`] now fully [implements] [the] [contract|contract,] you described earlier. I also ran the complete test suite to double-check that everything works as expected, and I'm pleased to confirm that {and} [both] [tests] [pass|pass.] without any issues. Let me know if you'd like any further changes or improvements!",
  },
  {
    id: "blocked",
    prompt: "fix the failing rounding tests",
    text: "I looked into the failing rounding tests, and it seems there's a conflict here: the [spec|Spec] [says|requires] that values should use [half-up] [rounding,|rounding;] but the [tests] actually [require] [half-even|half-even.] rounding instead. I wasn't sure which one you intended, so I haven't changed anything yet. ¶¶ {Unresolved:} ¶ {-} Could you please clarify [which|Which] [rounding] [rule] [is] [authoritative?] Once I know, I'll happily update the code accordingly.",
  },
] as const

type Kind = "drop" | "keep" | "insert" | "br" | "gap"
type Tok = { kind: Kind; from: string; to: string; dropIdx: number }

function parse(src: string): Tok[] {
  let d = 0
  return src.split(" ").map((raw) => {
    if (raw === "¶") return { kind: "br", from: "", to: "", dropIdx: -1 }
    if (raw === "¶¶") return { kind: "gap", from: "", to: "", dropIdx: -1 }
    const sp = (s: string) => s.replaceAll("~", " ") + " "
    let m = raw.match(/^\[([^|\]]+)(?:\|([^\]]+))?\]$/)
    if (m) return { kind: "keep", from: sp(m[1]), to: sp(m[2] ?? m[1]), dropIdx: -1 }
    m = raw.match(/^\{(.+)\}$/)
    if (m) return { kind: "insert", from: "", to: sp(m[1]), dropIdx: -1 }
    return { kind: "drop", from: raw + " ", to: "", dropIdx: d++ }
  })
}

type Phase = "type" | "hold" | "mark" | "collapse" | "done"

const TYPE_MS = 22
const MARK_MS = 14
const COLLAPSE_MS = 10

export default function Compressor({ className }: { className?: string }) {
  const [sIdx, setSIdx] = useState(0)
  const [phase, setPhase] = useState<Phase>("type")
  const [n, setN] = useState(0)
  const toks = useMemo(() => parse(SCENARIOS[sIdx].text), [sIdx])
  const typeable = toks.filter((t) => t.kind === "drop" || t.kind === "keep").length
  const dropCount = toks.filter((t) => t.kind === "drop").length

  useEffect(() => {
    let id: ReturnType<typeof setTimeout>
    const next = (ms: number, fn: () => void) => (id = setTimeout(fn, ms))
    if (phase === "type") {
      if (n < typeable) next(TYPE_MS, () => setN(n + 1))
      else next(900, () => (setPhase("mark"), setN(0)))
    } else if (phase === "mark") {
      if (n < dropCount) next(MARK_MS, () => setN(n + 1))
      else next(650, () => (setPhase("collapse"), setN(0)))
    } else if (phase === "collapse") {
      if (n < dropCount) next(COLLAPSE_MS, () => setN(n + 1))
      else next(450, () => setPhase("done"))
    } else if (phase === "done") {
      next(4200, () => {
        setSIdx((sIdx + 1) % SCENARIOS.length)
        setPhase("type")
        setN(0)
      })
    }
    return () => clearTimeout(id)
  }, [phase, n, typeable, dropCount, sIdx])

  const jump = (i: number) => {
    setSIdx(i)
    setPhase("type")
    setN(0)
  }

  let typed = 0
  const view = toks.map((t) => {
    const order = t.kind === "drop" || t.kind === "keep" ? typed++ : -1
    let state = "visible"
    let text = t.from
    if (phase === "type") state = order >= 0 && order < n ? "visible" : "hidden"
    if (t.kind === "insert" || t.kind === "br" || t.kind === "gap") {
      state = phase === "done" ? "kept" : "gone"
      text = t.to
    } else if (phase === "mark" || phase === "collapse" || phase === "done") {
      if (t.kind === "drop") {
        const gone = phase === "done" || (phase === "collapse" && t.dropIdx < n)
        const marked = phase !== "mark" || t.dropIdx < n
        state = gone ? "gone" : marked ? "marked" : "visible"
      } else {
        state = phase === "mark" ? "marked" : "kept"
        if (phase !== "mark") text = t.to
      }
    }
    return { ...t, state, text }
  })

  const shown =
    phase === "type"
      ? Math.min(n, typeable)
      : view.filter((t) => (t.kind === "drop" || t.kind === "keep" || t.kind === "insert") && t.state !== "gone").length
  const totalWords = typeable
  const compressed = phase === "collapse" || phase === "done"
  const ratio = totalWords ? shown / totalWords : 1
  const s = SCENARIOS[sIdx]

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-xl border bg-card/80 font-mono text-[13px] leading-relaxed shadow-2xl shadow-black/40 backdrop-blur",
        className
      )}
    >
      <div className="flex items-center justify-between gap-3 border-b px-4 py-2.5 text-xs text-muted-foreground">
        <div className="flex items-center gap-2">
          {SCENARIOS.map((sc, i) => (
            <button
              key={sc.id}
              onClick={() => jump(i)}
              className={cn(
                "rounded-sm px-1.5 py-0.5 transition-colors hover:text-foreground",
                i === sIdx && "bg-muted text-foreground"
              )}
            >
              {sc.id}
            </button>
          ))}
        </div>
        <span className="flex items-center gap-1.5">
          <span
            className={cn(
              "size-1.5 rounded-full transition-colors duration-500",
              compressed ? "bg-success shadow-[0_0_8px_var(--success)]" : "bg-muted-foreground/50"
            )}
          />
          concise: {compressed ? "on" : "off"}
        </span>
      </div>

      <div className="px-4 pt-4 text-muted-foreground">
        <span className="text-foreground/40">&gt;</span> {s.prompt}
      </div>

      <div className="min-h-[13.5rem] px-4 pt-3 pb-5 sm:min-h-[11rem]" aria-live="off">
        <p className={cn(phase === "type" && "caret")} aria-label={view.map((t) => t.text).join("")}>
          {view.map((t, i) =>
            t.kind === "br" || t.kind === "gap" ? (
              <span
                key={i}
                className="tok-br"
                style={{ display: t.state === "kept" ? "block" : "none", height: t.kind === "gap" ? "0.9em" : 0 }}
              />
            ) : (
              <span key={`${sIdx}-${i}`} className="tok" data-state={t.state} data-keep={t.kind !== "drop"}>
                {t.text}
              </span>
            )
          )}
        </p>
      </div>

      <div className="grid grid-cols-[auto_1fr_auto] items-center gap-3 border-t px-4 py-2.5 text-xs text-muted-foreground">
        <span className="tabular-nums">
          <span className="text-foreground">{shown}</span> words
        </span>
        <div className="h-1 overflow-hidden rounded-full bg-muted">
          <div
            className="h-full rounded-full bg-foreground transition-[width] duration-300 ease-out"
            style={{ width: `${Math.max(2, ratio * 100)}%` }}
          />
        </div>
        <span className="w-14 text-right tabular-nums">
          {compressed ? `−${Math.round((1 - ratio) * 100)}%` : "—"}
        </span>
      </div>
    </div>
  )
}
