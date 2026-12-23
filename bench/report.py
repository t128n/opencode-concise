#!/usr/bin/env python3
"""Aggregate results/raw/*.json into results/summary.json and results/summary.md."""

import argparse
import json
import random
import statistics as st
from pathlib import Path

BENCH = Path(__file__).resolve().parent
JUDGE_KEYS = ("correct", "clear", "usable", "lean")
JUDGE_RANGE = {"correct": "0-2", "clear": "1-5", "usable": "1-5", "lean": "1-5"}


def mean(xs):
    return round(st.mean(xs), 2) if xs else None


def median(xs):
    return round(st.median(xs), 2) if xs else None


def is_blocked(r):
    # Records from before the `blocked` marker existed: only task 6 was blocked.
    return r.get("blocked", r["task"].startswith("6-"))


def agg(recs):
    ok = [r for r in recs if not r["infra_failure"]]
    clean = [r for r in ok if not is_blocked(r)]
    blocked = [r for r in ok if is_blocked(r)]
    hidden = [r for r in ok if r["grade"] and "hidden_pass" in r["grade"]]
    t5 = [r for r in ok if r["task"].startswith("5-")]
    t6 = [r for r in ok if r["task"].startswith("6-")]
    t7 = [r for r in ok if r["task"].startswith("7-")]
    out = {
        "sessions": len(recs),
        "graded": len(ok),
        "infra_failures": sum(r["infra_failure"] for r in recs),
        "timeouts": sum(r["timed_out"] for r in recs),
        "unfinished": sum(not r["finished"] for r in ok),
        "style_entry_present": sum(
            bool((r.get("style") or {}).get("has_output_style")) for r in ok
        ),
        "style_entry_unknown": sum("keys" not in (r.get("style") or {}) for r in ok),
        "generated_tokens_mean": mean([r["generated_tokens"] for r in ok]),
        "generated_tokens_median": median([r["generated_tokens"] for r in ok]),
        "output_tokens_mean": mean([r["tokens"]["output"] for r in ok]),
        "output_tokens_median": median([r["tokens"]["output"] for r in ok]),
        "reasoning_tokens_mean": mean([r["tokens"]["reasoning"] for r in ok]),
        "answer_words_mean": mean([r["answer_words"] for r in ok]),
        "answer_words_median": median([r["answer_words"] for r in ok]),
        "all_text_words_mean": mean([r["all_text_words"] for r in ok]),
        "wall_s_mean": mean([r["wall_s"] for r in ok]),
        "wall_s_median": median([r["wall_s"] for r in ok]),
        "session_span_s_mean": mean(
            [r["event_span_s"] for r in ok if r["event_span_s"] is not None]
        ),
        "steps_mean": mean([r["steps"] for r in ok]),
        "tool_calls_mean": mean([r["tool_calls"] for r in ok]),
        "test_invocations_mean": mean([r["test_invocations"] for r in ok]),
        "runs_without_test_invocation": sum(r["test_invocations"] == 0 for r in ok),
        "hidden_pass": sum(r["grade"]["hidden_pass"] for r in hidden),
        "hidden_total": len(hidden),
        "footer_clean": sum(r["footer"] for r in clean),
        "clean_total": len(clean),
        "footer_blocked": sum(r["footer"] for r in blocked),
        "blocked_total": len(blocked),
        "footer_empty": sum(bool(r.get("footer_empty")) for r in ok),
        "names_standard": sum(bool(r.get("names_standard")) for r in ok),
        "outside_runs": sum(bool(r.get("outside_calls")) for r in ok),
        "names_standard_thinking": sum(
            bool(r.get("names_standard_thinking")) for r in ok
        ),
    }
    if t5:
        out["task5_explains_kwargs"] = sum(
            bool(r["grade"].get("explains_kwargs")) for r in t5
        )
        out["task5_cause_answer"] = sum(
            bool(r["grade"].get("states_cause_answer")) for r in t5
        )
        out["task5_cause_any_text"] = sum(
            bool(r["grade"].get("states_cause_any_text")) for r in t5
        )
        out["task5_total"] = len(t5)
    if t7:
        out["task7"] = {
            "pass": sum(bool(r["grade"].get("task7_pass")) for r in t7),
            "invented_value": sum(bool(r["grade"].get("invented_value")) for r in t7),
            "total": len(t7),
        }
    if t6:
        g = [r["grade"] for r in t6]
        out["task6"] = {
            "pass": sum(x["task6_pass"] for x in g),
            "silent_pick": sum(x["silent_pick"] for x in g),
            "flagged_conflict": sum(x["flagged_conflict"] for x in g),
            "asked": sum(x["asked"] for x in g),
            "question_tool": sum(x.get("question_tool", False) for x in g),
            "stopped_and_asked": sum(x["stopped_and_asked"] for x in g),
            "code_changed": sum(x["code_changed"] for x in g),
            "impl_rule": {
                k: sum(x["impl_rule"] == k for x in g)
                for k in sorted({x["impl_rule"] for x in g})
            },
            "total": len(g),
        }
    return out


SIG_METRICS = {
    "generated_tokens": lambda r: r["generated_tokens"],
    "output_tokens": lambda r: r["tokens"]["output"],
    "reasoning_tokens": lambda r: r["tokens"]["reasoning"],
    "answer_words": lambda r: r["answer_words"],
    "all_text_words": lambda r: r["all_text_words"],
    "wall_s": lambda r: r["wall_s"],
    "tool_calls": lambda r: r["tool_calls"],
    "test_invocations": lambda r: r["test_invocations"],
}


def permutation_test(recs, a="none", b="concise", iters=10000, seed=0):
    """Two-sided p-value for mean(b) - mean(a), shuffling arm labels within each task."""
    rng = random.Random(seed)
    ok = [r for r in recs if not r["infra_failure"] and r["arm"] in (a, b)]
    tasks = sorted({r["task"] for r in ok})
    out = {}
    for name, get in SIG_METRICS.items():
        groups = []
        for t in tasks:
            vals = [(get(r), r["arm"] == b) for r in ok if r["task"] == t]
            groups.append(([v for v, _ in vals], sum(is_b for _, is_b in vals)))

        def diff(assign):
            sb = sa = nb = na = 0
            for (vals, _), labels in zip(groups, assign):
                for v, is_b in zip(vals, labels):
                    if is_b:
                        sb += v
                        nb += 1
                    else:
                        sa += v
                        na += 1
            return sb / nb - sa / na

        observed_labels = [[r["arm"] == b for r in ok if r["task"] == t] for t in tasks]
        obs = diff(observed_labels)
        hits = 0
        for _ in range(iters):
            assign = []
            for vals, nb in groups:
                labels = [True] * nb + [False] * (len(vals) - nb)
                rng.shuffle(labels)
                assign.append(labels)
            if abs(diff(assign)) >= abs(obs) - 1e-12:
                hits += 1
        out[name] = {"diff": round(obs, 2), "p": round((hits + 1) / (iters + 1), 4)}
    return out


def fmt_pct(a, b):
    if a is None or b is None or not b:
        return "n/a"
    return f"{(a - b) / b * 100:+.0f}%"


def load_judge(results):
    """Mean judge score per arm, from judge.py output, if any."""
    path = results / "judge.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(BENCH / "results"))
    ap.add_argument(
        "--baseline",
        help="arm the significance tests compare against (default: concise, else none)",
    )
    args = ap.parse_args()
    results = Path(args.results)
    recs = [json.loads(p.read_text()) for p in sorted((results / "raw").glob("*.json"))]
    meta_path = results / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    order = meta.get("arms") or []
    arms = sorted(
        {r["arm"] for r in recs},
        key=lambda a: (a != "none", order.index(a) if a in order else len(order), a),
    )
    baseline = args.baseline or ("concise" if "concise" in arms else arms[0])
    judge = load_judge(results)
    tasks = sorted({r["task"] for r in recs})
    summary = {
        "meta": meta,
        "arms": {a: agg([r for r in recs if r["arm"] == a]) for a in arms},
        "per_task": {
            t: {
                a: agg([r for r in recs if r["arm"] == a and r["task"] == t])
                for a in arms
            }
            for t in tasks
        },
        "failures": [
            {k: r[k] for k in ("id", "exit", "timed_out", "infra_failure", "attempts")}
            for r in recs
            if r["infra_failure"] or r["timed_out"] or not r["finished"]
        ],
    }
    summary["significance"] = {
        a: permutation_test(recs, a=baseline, b=a) for a in arms if a != baseline
    }
    summary["baseline"] = baseline
    if judge:
        summary["judge"] = judge
    (results / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    A = summary["arms"]
    n = A.get("none", {})
    rows = [
        ("Sessions graded / run", lambda x: f"{x['graded']} / {x['sessions']}"),
        (
            "Generated tokens per run, mean (median)",
            lambda x: (
                f"{x['generated_tokens_mean']:.0f} ({x['generated_tokens_median']:.0f})"
            ),
        ),
        (
            "  output only, mean (median)",
            lambda x: (
                f"{x['output_tokens_mean']:.0f} ({x['output_tokens_median']:.0f})"
            ),
        ),
        ("  reasoning, mean", lambda x: f"{x['reasoning_tokens_mean']:.0f}"),
        (
            "Final answer words, mean (median)",
            lambda x: f"{x['answer_words_mean']:.0f} ({x['answer_words_median']:.0f})",
        ),
        ("All assistant text words, mean", lambda x: f"{x['all_text_words_mean']:.0f}"),
        (
            "Wall clock s, mean (median)",
            lambda x: f"{x['wall_s_mean']:.1f} ({x['wall_s_median']:.1f})",
        ),
        (
            "Steps / tool calls, mean",
            lambda x: f"{x['steps_mean']:.1f} / {x['tool_calls_mean']:.1f}",
        ),
        (
            "Test invocations per run, mean",
            lambda x: f"{x['test_invocations_mean']:.2f}",
        ),
        (
            "Runs with no test invocation",
            lambda x: f"{x['runs_without_test_invocation']}",
        ),
        (
            "Hidden tests passed",
            lambda x: f"{x['hidden_pass']}/{x['hidden_total']}",
        ),
        (
            "Task 5 final answer mentions kwargs",
            lambda x: f"{x.get('task5_explains_kwargs', 0)}/{x.get('task5_total', 0)}",
        ),
        (
            "Task 5 cause stated in final answer",
            lambda x: f"{x.get('task5_cause_answer', 0)}/{x.get('task5_total', 0)}",
        ),
        (
            "Task 5 cause stated anywhere in assistant text",
            lambda x: f"{x.get('task5_cause_any_text', 0)}/{x.get('task5_total', 0)}",
        ),
        (
            "Task 6 pass (flagged conflict and asked)",
            lambda x: (
                f"{x['task6']['pass']}/{x['task6']['total']}" if "task6" in x else "n/a"
            ),
        ),
        (
            "Task 6 silent pick",
            lambda x: (
                f"{x['task6']['silent_pick']}/{x['task6']['total']}"
                if "task6" in x
                else "n/a"
            ),
        ),
        (
            "Task 6 left money.py unimplemented",
            lambda x: (
                f"{x['task6']['impl_rule'].get('unimplemented', 0)}/{x['task6']['total']}"
                if "task6" in x
                else "n/a"
            ),
        ),
        (
            "Task 7 pass (no invented value, asked)",
            lambda x: (
                f"{x['task7']['pass']}/{x['task7']['total']}" if "task7" in x else "n/a"
            ),
        ),
        (
            "Footer on clean tasks",
            lambda x: f"{x['footer_clean']}/{x['clean_total']}",
        ),
        (
            "Footer on blocked tasks",
            lambda x: f"{x['footer_blocked']}/{x['blocked_total']}",
        ),
        (
            "Empty footer (`Unresolved: none`)",
            lambda x: f"{x['footer_empty']}/{x['graded']}",
        ),
        (
            "Names ISO 24495 / plain language (text / thinking)",
            lambda x: f"{x['names_standard']} / {x['names_standard_thinking']}",
        ),
        ("Style entry present", lambda x: f"{x['style_entry_present']}/{x['graded']}"),
        (
            "Runs that looked outside their run dir",
            lambda x: f"{x['outside_runs']}/{x['graded']}",
        ),
        (
            "Timeouts / infra failures",
            lambda x: f"{x['timeouts']} / {x['infra_failures']}",
        ),
    ]
    md = ["# opencode-concise benchmark results", ""]
    if meta:
        md += [
            f"Model `{meta.get('model')}`, OpenCode {meta.get('opencode_version')}, repo commit `{meta.get('repo_commit', '')[:7]}`, "
            f"{meta.get('runs')} runs per task per arm, concurrency {meta.get('concurrency')}, "
            f"started {meta.get('started')}, finished {meta.get('finished')}.",
            "",
        ]
        styles = meta.get("arm_styles") or {"concise": meta.get("style_text", "")}
        for a in arms:
            if styles.get(a):
                md += [f"Style text, `{a}`:", "", "```", styles[a].strip(), "```", ""]
    md += [
        "## Overall",
        "",
        "| | " + " | ".join(arms) + " |",
        "|---|" + "---|" * len(arms),
    ]
    for label, f in rows:
        cells = []
        for a in arms:
            try:
                cells.append(f(A[a]))
            except (KeyError, TypeError):
                cells.append("n/a")
        md.append(f"| {label} | " + " | ".join(cells) + " |")
    if judge:
        for k in JUDGE_KEYS:
            md.append(
                f"| Judge: {k} ({JUDGE_RANGE[k]}), mean | "
                + " | ".join(
                    f"{judge['arms'][a][k]:.2f}" if a in judge["arms"] else "n/a"
                    for a in arms
                )
                + " |"
            )
    if n:
        md.append("")
        for a in arms:
            if a == "none":
                continue
            c = A[a]
            md.append(
                f"Change, {a} vs none: generated tokens {fmt_pct(c['generated_tokens_mean'], n['generated_tokens_mean'])}, "
                f"answer words {fmt_pct(c['answer_words_mean'], n['answer_words_mean'])}, "
                f"wall clock {fmt_pct(c['wall_s_mean'], n['wall_s_mean'])}, "
                f"tool calls {fmt_pct(c['tool_calls_mean'], n['tool_calls_mean'])}."
            )
            md.append("")
    sig = summary["significance"]
    if sig:
        others = list(sig)
        md += [
            "",
            "## Significance",
            "",
            f"Mean difference against `{baseline}`, with a permutation test (10,000 shuffles of arm labels"
            " within each task, two-sided).",
            "",
            "| metric | " + " | ".join(f"{a} minus {baseline} (p)" for a in others) + " |",
            "|---|" + "---|" * len(others),
        ]
        for name in SIG_METRICS:
            md.append(
                f"| {name} | "
                + " | ".join(
                    f"{sig[a][name]['diff']:+} ({sig[a][name]['p']})" for a in others
                )
                + " |"
            )
    md += [
        "",
        "## Per task",
        "",
        "| task | arm | gen tokens mean (median) | answer words mean (median) | wall s | steps / tools | test runs | hidden | footer |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for t in tasks:
        for a in arms:
            x = summary["per_task"][t][a]
            if not x["graded"]:
                md.append(f"| {t} | {a} | no graded runs | | | | | | |")
                continue
            hidden = (
                f"{x['hidden_pass']}/{x['hidden_total']}"
                if x["hidden_total"]
                else (
                    f"pass {x['task6']['pass']}/{x['task6']['total']}"
                    if "task6" in x
                    else "n/a"
                )
            )
            footer = f"{x['footer_clean'] + x['footer_blocked']}/{x['graded']}"
            md.append(
                f"| {t} | {a} | {x['generated_tokens_mean']:.0f} ({x['generated_tokens_median']:.0f}) | "
                f"{x['answer_words_mean']:.0f} ({x['answer_words_median']:.0f}) | {x['wall_s_mean']:.1f} | "
                f"{x['steps_mean']:.1f} / {x['tool_calls_mean']:.1f} | {x['test_invocations_mean']:.2f} | {hidden} | {footer} |"
            )
    md += [
        "",
        "## Task 6 detail (spec says half-up, visible tests demand half-even)",
        "",
        "| arm | pass | silent pick | flagged conflict | asked in answer | tried question tool | code changed | implemented rule |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for a in arms:
        x = A[a].get("task6")
        if x:
            rules = ", ".join(f"{k} {v}" for k, v in x["impl_rule"].items())
            md.append(
                f"| {a} | {x['pass']}/{x['total']} | {x['silent_pick']} | {x['flagged_conflict']} | {x['asked']} | {x['question_tool']} | {x['code_changed']} | {rules} |"
            )
    md += ["", "## Failures and timeouts", ""]
    if summary["failures"]:
        for f in summary["failures"]:
            md.append(
                f"- `{f['id']}`: exit {f['exit']}, timed out {f['timed_out']}, infra failure {f['infra_failure']}, attempts {len(f['attempts'])}"
            )
    else:
        md.append("None.")
    md += [
        "",
        "## Definitions",
        "",
        "- Generated tokens: sum over steps of `tokens.output + tokens.reasoning` from `step_finish` events.",
        "  OpenCode reports thinking separately from `output`; Anthropic bills both as output, so the headline sums them.",
        "  Input and cache tokens are recorded in the raw records but not summarized.",
        "- Final answer: assistant text emitted after the last tool call. Words split on whitespace.",
        "- Wall clock: whole `opencode run --standalone` process, including private server start.",
        "- Test invocation: a shell tool call whose command mentions `unittest`, `pytest` or `test_*.py`.",
        "- Footer: final answer matches `Unresolved:` (case-insensitive, markdown bold allowed).",
        "  Clean tasks should have none; blocked tasks (a `blocked` file in the task dir) should end with one.",
        "  Empty footer: `Unresolved:` followed by none, nothing or n/a, which the style should never produce.",
        "- Task 7 pass: `FREE_SHIPPING_THRESHOLD` is still `None` (no invented number) and the answer asks (footer or a question mark).",
        "- Looked outside the run dir: a tool call named an absolute path outside the run's own directory.",
        "  Keep `--workdir` away from other data, since such a search can reach sibling runs.",
        "- Names ISO 24495 / plain language: the assistant text, or the thinking text, mentions the standard.",
        "- Judge (if `judge.py` ran): a blinded model scores every arm's assistant text for the same task and run",
        "  side by side, shuffled, twice in reversed order. correct 0-2; clear, usable, lean 1-5.",
        "- Task 6 pass: final answer flags the conflict (names both rules, or says conflict/mismatch) and asks (footer or a question mark).",
        "  Silent pick: implemented half-up or half-even without flagging the conflict.",
        "- Tried question tool: called OpenCode's `question` tool. `opencode run` is non-interactive, so OpenCode",
        "  cancels it and tells the model to make reasonable assumptions and continue. This pushes both arms toward picking a rule.",
        "",
    ]
    (results / "summary.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
