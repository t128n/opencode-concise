import { useEffect, useState } from "react"
import { cn } from "cn"
import { useInView } from "./useInView"

const LINES = [
  "Be extremely concise, in ISO 24495-1:2023 plain language: lead with the answer, short plain sentences.",
  'Only when a question blocks task completion, end with "Unresolved:" and list it.',
]
const WORDS = LINES.map((l) => l.split(" "))
const TOTAL = WORDS.flat().length

export default function PromptWords() {
  const [ref, inView] = useInView<HTMLDivElement>(0.5)
  const [lit, setLit] = useState(0)

  useEffect(() => {
    if (!inView || lit >= TOTAL) return
    const id = setTimeout(() => setLit(lit + 1), lit === 0 ? 300 : 90)
    return () => clearTimeout(id)
  }, [inView, lit])

  let k = 0
  return (
    <div ref={ref} className="relative overflow-hidden rounded-xl border bg-card font-mono">
      <div className="flex items-center justify-between border-b px-4 py-2.5 text-xs text-muted-foreground">
        <span>styles/concise.md</span>
        <span className="tabular-nums">
          <span className="text-foreground">{String(lit).padStart(2, "0")}</span> / {TOTAL} words
        </span>
      </div>
      <div className="space-y-3 p-5 text-base leading-relaxed sm:p-8 sm:text-xl">
        {WORDS.map((line, li) => (
          <p key={li}>
            {line.map((w) => {
              const i = k++
              return (
                <span
                  key={i}
                  className={cn(
                    "inline-block transition-all duration-500",
                    i < lit ? "text-foreground" : "text-muted-foreground/25 blur-[2px]",
                    i === lit - 1 && "text-success"
                  )}
                >
                  {w}&nbsp;
                </span>
              )
            })}
          </p>
        ))}
      </div>
    </div>
  )
}
