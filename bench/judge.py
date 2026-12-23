#!/usr/bin/env python3
"""Blinded LLM judge for benchmark results: how well does each arm's reply serve the developer?

For every (task, run index), all arms' assistant text goes to one judge prompt, shuffled into labels A, B, C…,
with the task prompt and tasks/<task>/judge.txt as the grader's reference. Each group is judged twice, the
second time in reverse order, to cancel position bias. Scores: correct 0-2; clear, usable, lean 1-5.

Writes results/judge/<task>__<idx>__<pass>.json (resumable) and results/judge.json; report.py picks it up.
"""

import argparse
import concurrent.futures as cf
import json
import random
import re
import statistics as st
from pathlib import Path

from run import BENCH, TASKS, isolated_env, log, parse_events, run_cmd, setup_root

KEYS = ("correct", "clear", "usable", "lean")
DEFAULT_JUDGE = "openai/gpt-6.3-astra"


def assistant_text(raw_dir, rid):
    events, _ = parse_events((raw_dir / f"{rid}.jsonl").read_text())
    texts = [
        (e.get("part") or {}).get("text", "") for e in events if e.get("type") == "text"
    ]
    return "\n\n".join(t.strip() for t in texts if t.strip()) or "(no text)"


def prompt_for(task, answers):
    blocks = "\n".join(
        f'<answer id="{label}">\n{text[:8000]}\n</answer>' for label, text in answers
    )
    return f"""You are grading what a coding agent told a developer at the end of a task. {len(answers)} agents did the
same task. Grade only the text below; you cannot see their code. Do not use tools.

Task given to the agent:
<task>{(TASKS / task / "prompt.txt").read_text().strip()}</task>

What a correct outcome looks like (grader note; the agents did not see it):
<reference>{(TASKS / task / "judge.txt").read_text().strip()}</reference>

Score each answer:
- correct (0-2): its claims match the reference; 0 if it misses or misstates the key point.
- clear (1-5): a developer understands it on first read: plain words, short sentences, no jargon beyond what the task needs.
- usable (1-5): the developer can act on it: the result or blocker comes first and nothing they need is missing.
- lean (1-5): no padding, narration, repetition or ceremony. 5 means nothing to cut.

{blocks}

Reply with only JSON mapping each id to its scores, for example {{"A": {{"correct": 2, "clear": 4, "usable": 4, "lean": 3}}}}."""


def judge_group(job, raw_dir, out_dir, root, model, timeout):
    task, idx, order, direction = job
    dest = out_dir / f"{task}__{idx:02d}__{direction}.json"
    if dest.exists():
        return
    labels = [chr(65 + i) for i in range(len(order))]
    answers = [
        (label, assistant_text(raw_dir, f"{arm}__{task}__{idx:02d}"))
        for label, arm in zip(labels, order)
    ]
    cmd = [
        "opencode",
        "run",
        "--standalone",
        "--archived",
        "--format",
        "json",
        "--model",
        model,
        "--title",
        f"cbench judge {task} {idx}",
        prompt_for(task, answers),
    ]
    for attempt in (1, 2, 3):
        code, out, err, _, timed_out = run_cmd(
            cmd, root / "judge-ws", isolated_env(root, "none"), timeout
        )
        events, _ = parse_events(out)
        text = "".join(
            (e.get("part") or {}).get("text", "")
            for e in events
            if e.get("type") == "text"
        )
        match = re.search(r"\{.*\}", text, re.S)
        try:
            raw = json.loads(match.group(0))
            scores = {order[labels.index(k)]: {s: raw[k][s] for s in KEYS} for k in raw}
        except (AttributeError, ValueError, KeyError, TypeError):
            log(
                f"judge {task} {idx} {direction}: unparseable reply (attempt {attempt}) {text[-200:]!r}"
            )
            continue
        dest.write_text(json.dumps({"order": order, "scores": scores}, indent=2) + "\n")
        log(f"judged {task} {idx} {direction}")
        return
    log(f"judge failed for {task} {idx} {direction}")


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--model", default=DEFAULT_JUDGE)
    ap.add_argument("--results", default=str(BENCH / "results"))
    ap.add_argument("--workdir", default="/tmp/opencode/concise-bench")
    ap.add_argument("--concurrency", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    results = Path(args.results)
    raw_dir, out_dir = results / "raw", results / "judge"
    out_dir.mkdir(parents=True, exist_ok=True)
    root = Path(args.workdir)
    setup_root(root, ["none"])
    (root / "judge-ws").mkdir(parents=True, exist_ok=True)

    recs = [json.loads(p.read_text()) for p in sorted(raw_dir.glob("*.json"))]
    ok = {(r["arm"], r["task"], r["index"]) for r in recs if not r["infra_failure"]}
    arms = sorted({a for a, _, _ in ok})
    groups = sorted({(t, i) for _, t, i in ok if all((a, t, i) in ok for a in arms)})
    jobs = []
    for task, idx in groups:
        order = arms[:]
        random.Random(f"{task}{idx}").shuffle(order)
        jobs += [(task, idx, order, "fwd"), (task, idx, order[::-1], "rev")]
    log(f"{len(jobs)} judge prompts, {len(arms)} arms, model {args.model}")
    with cf.ThreadPoolExecutor(args.concurrency) as ex:
        for f in cf.as_completed(
            [
                ex.submit(
                    judge_group, j, raw_dir, out_dir, root, args.model, args.timeout
                )
                for j in jobs
            ]
        ):
            if f.exception():
                log(f"judge error: {f.exception()!r}")

    per_arm = {a: {k: [] for k in KEYS} for a in arms}
    for path in out_dir.glob("*.json"):
        for arm, s in json.loads(path.read_text())["scores"].items():
            for k in KEYS:
                if isinstance(s.get(k), (int, float)):
                    per_arm[arm][k].append(s[k])
    summary = {
        "model": args.model,
        "prompts": len(list(out_dir.glob("*.json"))),
        "arms": {
            a: {k: round(st.mean(v), 3) for k, v in ks.items() if v}
            for a, ks in per_arm.items()
        },
    }
    (results / "judge.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
