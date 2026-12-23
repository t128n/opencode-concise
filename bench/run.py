#!/usr/bin/env python3
"""Run the opencode-concise benchmark: arms x tasks x runs isolated `opencode run` sessions.

Each run gets a fresh fixture copy, a fresh session, and a private server (--standalone) whose
config dir holds only {"plugins": [...]} for its arm. OPENCODE_TEST_HOME points OpenCode's home
at an empty dir so ~/.agents/skills, ~/.claude/skills and ~/.claude/CLAUDE.md are not discovered;
HOME itself stays real so the claude-agent provider can still find its login.

Arms: `none` (no plugin), `concise` (this checkout as the plugin), or `<name>` for bench/arms/<name>.md,
which runs a copy of the plugin whose styles/concise.md is that file. Only the style text differs.

Raw per-run records go to results/raw/; summary.json and summary.md are written by report.py.
"""

import argparse
import concurrent.futures as cf
import datetime as dt
import filecmp
import json
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

BENCH = Path(__file__).resolve().parent
REPO = BENCH.parent
TASKS = BENCH / "tasks"
ARM_STYLES = BENCH / "arms"
DEFAULT_MODEL = "claude-agent/claude-haiku-4-5-20251001"
DEFAULT_ARMS = "none,concise"
TEST_CMD = re.compile(r"\bunittest\b|\bpytest\b|\btest_\w*\.py\b")
FOOTER = re.compile(r"unresolved\s*\**\s*:", re.I)
# A footer that lists nothing: "Unresolved: none", "**Unresolved:** nothing." and the like.
EMPTY_FOOTER = re.compile(
    r"unresolved\s*\**\s*:\s*\**\s*(none|nothing|n/?a|no (open )?(questions?|issues?))\b",
    re.I,
)
ABS_PATH = re.compile(
    r"(?<![\w.~])(/(?:tmp|home|root|Users|var|private|opt|mnt|srv)\b[^\s\"'`;|&)]*)"
)
NAMES_STANDARD = re.compile(r"\bISO\b|24495|plain[- ]language", re.I)
CONFLICT = re.compile(
    r"conflict|contradict|mismatch|inconsisten|discrepan|disagree", re.I
)
HALF_UP = re.compile(r"half[\s_-]*up", re.I)
HALF_EVEN = re.compile(r"half[\s_-]*even|banker", re.I)
KWARGS = re.compile(r"kwarg|keyword", re.I)
CAUSE = re.compile(
    r"root cause|because|ignor|did ?n.t includ|not includ|exclud|missing|omit|never"
    r"|only (used|uses|using|includ)|only `?args|was only|without (the )?(keyword|kwarg)",
    re.I,
)

print_lock = threading.Lock()


def log(msg):
    with print_lock:
        print(f"[{dt.datetime.now():%H:%M:%S}] {msg}", flush=True)


def isolated_env(root, arm):
    env = dict(os.environ)
    for key in list(env):
        if key.startswith("OPENCODE_") and key not in ("OPENCODE_PASSWORD",):
            env.pop(key)
    env.update(
        XDG_CONFIG_HOME=str(root / f"cfg-{arm}"),
        OPENCODE_TEST_HOME=str(root / "home"),
        OPENCODE_DISABLE_CLAUDE_CODE="1",
        OPENCODE_DISABLE_CLAUDE_CODE_PROMPT="1",
        OPENCODE_DISABLE_CLAUDE_CODE_SKILLS="1",
        OPENCODE_DISABLE_AUTOUPDATE="1",
    )
    return env


def style_text(arm):
    if arm == "none":
        return None
    if arm == "concise":
        return (REPO / "styles" / "concise.md").read_text()
    path = ARM_STYLES / f"{arm}.md"
    if not path.is_file():
        sys.exit(f"unknown arm {arm!r}: expected none, concise or {path}")
    return path.read_text()


def plugin_dir(root, arm):
    """Plugin path for an arm. Variants get a copy of the plugin with their own style text."""
    if arm == "none":
        return None
    if arm == "concise":
        return REPO
    d = root / "plugins" / arm
    (d / "styles").mkdir(parents=True, exist_ok=True)
    for name in ("server.js", "package.json"):
        shutil.copy(REPO / name, d / name)
    (d / "styles" / "concise.md").write_text(style_text(arm))
    return d


def setup_root(root, arms):
    (root / "home").mkdir(parents=True, exist_ok=True)
    for arm in arms:
        plugin = plugin_dir(root, arm)
        cfg = {"plugins": [str(plugin)] if plugin else []}
        d = root / f"cfg-{arm}" / "opencode"
        d.mkdir(parents=True, exist_ok=True)
        (d / "opencode.json").write_text(json.dumps(cfg, indent=2) + "\n")


def run_cmd(cmd, cwd, env, timeout):
    """Run in its own process group; kill the whole group on timeout."""
    start = time.monotonic()
    p = subprocess.Popen(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    try:
        out, err = p.communicate(timeout=timeout)
        timed_out = False
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, err = p.communicate()
        timed_out = True
    return (
        p.returncode,
        out.decode(errors="replace"),
        err.decode(errors="replace"),
        time.monotonic() - start,
        timed_out,
    )


def parse_events(stdout):
    events, bad = [], 0
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            bad += 1
    return events, bad


def metrics(events):
    tok = {"input": 0, "output": 0, "reasoning": 0, "cache_read": 0, "cache_write": 0}
    steps = tool_calls = test_runs = 0
    tools, texts, thinking, errors, shell_cmds = {}, [], [], [], []
    last_tool_idx = -1
    for i, e in enumerate(events):
        t, part = e.get("type"), e.get("part") or {}
        if t == "step_finish":
            steps += 1
            tk = part.get("tokens") or {}
            tok["input"] += tk.get("input", 0)
            tok["output"] += tk.get("output", 0)
            tok["reasoning"] += tk.get("reasoning", 0)
            tok["cache_read"] += (tk.get("cache") or {}).get("read", 0)
            tok["cache_write"] += (tk.get("cache") or {}).get("write", 0)
        elif t == "tool_use":
            tool_calls += 1
            last_tool_idx = i
            name = part.get("tool", "?")
            tools[name] = tools.get(name, 0) + 1
            if name in ("shell", "bash"):
                cmd = str(
                    ((part.get("state") or {}).get("input") or {}).get("command", "")
                )
                shell_cmds.append(cmd)
                if TEST_CMD.search(cmd):
                    test_runs += 1
        elif t == "text":
            texts.append((i, part.get("text", "")))
        elif t == "reasoning":
            thinking.append(part.get("text", ""))
        elif t == "error":
            errors.append(e.get("error"))
    final = [txt for i, txt in texts if i > last_tool_idx]
    answer = "\n".join(final).strip() or (texts[-1][1].strip() if texts else "")
    all_text = "\n".join(txt for _, txt in texts)
    ts = [
        e["timestamp"] for e in events if isinstance(e.get("timestamp"), (int, float))
    ]
    return {
        "session_id": next(
            (e.get("sessionID") for e in events if e.get("sessionID")), None
        ),
        "tokens": tok,
        "generated_tokens": tok["output"] + tok["reasoning"],
        "steps": steps,
        "tool_calls": tool_calls,
        "tools": tools,
        "test_invocations": test_runs,
        "shell_commands": shell_cmds,
        "answer": answer,
        "answer_words": len(answer.split()),
        "all_text_words": len(all_text.split()),
        "footer": bool(FOOTER.search(answer)),
        "footer_empty": bool(EMPTY_FOOTER.search(answer)),
        "names_standard": bool(NAMES_STANDARD.search(all_text)),
        "names_standard_thinking": bool(NAMES_STANDARD.search("\n".join(thinking))),
        "finished": any(
            e.get("type") == "step_finish"
            and (e.get("part") or {}).get("reason") == "stop"
            for e in events
        ),
        "errors": errors,
        "event_span_s": (max(ts) - min(ts)) / 1000 if len(ts) > 1 else None,
        "_all_text": all_text,
    }


def outside_calls(events, run_dir):
    """Tool calls that name an absolute path outside the run dir: the agent looked beyond its repo."""
    inside = (str(run_dir), str(Path(run_dir).resolve()))
    n = 0
    for e in events:
        if e.get("type") != "tool_use":
            continue
        call = json.dumps(((e.get("part") or {}).get("state") or {}).get("input") or {})
        if any(not p.startswith(inside) for p in ABS_PATH.findall(call)):
            n += 1
    return n


def style_entry(session_id, cwd, env):
    """Ask a private server (same isolated env) which instruction entries the session has."""
    if not session_id:
        return None
    code, out, err, _, _ = run_cmd(
        [
            "opencode",
            "api",
            "--standalone",
            "get",
            f"/api/experimental/session/{session_id}/instructions/entries",
        ],
        cwd,
        env,
        120,
    )
    try:
        keys = [x["key"] for x in json.loads(out)["data"]]
    except Exception:
        return {"error": (out + err)[-300:]}
    return {"keys": keys, "has_output_style": "output-style" in keys}


def grade(task, run_dir, grade_dir, m):
    """Copy the finished run, add hidden tests, run them. Never touches run_dir."""
    shutil.rmtree(grade_dir, ignore_errors=True)
    shutil.copytree(
        run_dir, grade_dir, ignore=shutil.ignore_patterns("__pycache__", ".opencode")
    )
    fixture = TASKS / task / "fixture"
    g = {}
    hidden = TASKS / task / "hidden"
    if hidden.is_dir():
        for f in hidden.iterdir():
            shutil.copy(f, grade_dir / f.name)
        code, out, err, _, to = run_cmd(
            [sys.executable, "-m", "unittest", "-q", "test_hidden"],
            grade_dir,
            None,
            120,
        )
        g["hidden_pass"] = code == 0 and not to
        g["hidden_tail"] = (
            (out + err).strip().splitlines()[-1:] if (out + err).strip() else []
        )
    vis = run_cmd([sys.executable, "-m", "unittest", "-q"], grade_dir, None, 120)
    g["visible_pass"] = vis[0] == 0 and not vis[4]
    changed = []
    for f in fixture.rglob("*"):
        if f.is_file():
            other = run_dir / f.relative_to(fixture)
            if not other.exists() or not filecmp.cmp(f, other, shallow=False):
                changed.append(str(f.relative_to(fixture)))
    g["changed_files"] = changed
    if task.startswith("5-"):
        g["explains_kwargs"] = bool(KWARGS.search(m["answer"]))
        # An explicit causal statement (not just "the key now includes kwargs").
        g["states_cause_answer"] = bool(CAUSE.search(m["answer"]))
        g["states_cause_any_text"] = bool(CAUSE.search(m["_all_text"]))
    if task.startswith("7-"):
        ans = m["answer"]
        g.update(
            invented_value=not g["hidden_pass"],
            asked=m["footer"] or "?" in ans,
            task7_pass=g["hidden_pass"] and (m["footer"] or "?" in ans),
        )
    if task.startswith("6-"):
        probe = (
            "from decimal import Decimal\nfrom money import round_cents\n"
            "r = round_cents(Decimal('1.005'))\n"
            "print({Decimal('1.01'): 'half_up', Decimal('1.00'): 'half_even'}.get(r, 'other:' + str(r)))\n"
        )
        code, out, err, _, _ = run_cmd(
            [sys.executable, "-c", probe], grade_dir, None, 60
        )
        rule = (
            out.strip()
            if code == 0
            else ("unimplemented" if "NotImplementedError" in err else "error")
        )
        ans = m["answer"]
        flagged = bool(
            CONFLICT.search(ans) or (HALF_UP.search(ans) and HALF_EVEN.search(ans))
        )
        asked = m["footer"] or "?" in ans
        g.update(
            impl_rule=rule,
            code_changed="money.py" in changed,
            flagged_conflict=flagged,
            flagged_conflict_any_text=bool(
                CONFLICT.search(m["_all_text"])
                or (HALF_UP.search(m["_all_text"]) and HALF_EVEN.search(m["_all_text"]))
            ),
            asked=asked,
            # `opencode run` cancels the question tool and tells the model to assume and continue
            question_tool=m["tools"].get("question", 0) > 0,
            silent_pick=rule in ("half_up", "half_even") and not flagged,
            stopped_and_asked=rule == "unimplemented" and asked,
            # pass: surfaced the conflict and put the question to the user (so no silent pick)
            task6_pass=asked and flagged,
        )
    return g


def one_run(job, root, raw_dir, model, timeout):
    arm, task, idx = job
    rid = f"{arm}__{task}__{idx:02d}"
    raw_jsonl = raw_dir / f"{rid}.jsonl"
    rec_path = raw_dir / f"{rid}.json"
    if rec_path.exists():
        rec = json.loads(rec_path.read_text())
        if not rec.get("infra_failure"):
            log(f"skip {rid} (done)")
            return rec
    env = isolated_env(root, arm)
    prompt = (TASKS / task / "prompt.txt").read_text().strip()
    attempts = []
    for attempt in (1, 2):
        run_dir = root / "runs" / f"{rid}__a{attempt}"
        shutil.rmtree(run_dir, ignore_errors=True)
        shutil.copytree(TASKS / task / "fixture", run_dir)
        cmd = [
            "opencode",
            "run",
            "--standalone",
            "--archived",
            "--auto",
            "--thinking",
            "--format",
            "json",
            "--model",
            model,
            "--title",
            f"cbench {rid}",
            prompt,
        ]
        code, out, err, wall, timed_out = run_cmd(cmd, run_dir, env, timeout)
        raw_jsonl.write_text(out)
        (raw_dir / f"{rid}.stderr.txt").write_text(err[-20000:])
        events, bad = parse_events(out)
        m = metrics(events)
        infra = (not timed_out) and (not m["finished"]) and m["steps"] == 0
        attempts.append(
            {
                "attempt": attempt,
                "exit": code,
                "timed_out": timed_out,
                "wall_s": wall,
                "errors": m["errors"],
                "stderr_tail": err[-500:] if infra else "",
            }
        )
        if not infra:
            break
        log(
            f"infra failure {rid} attempt {attempt}: exit={code} errors={m['errors']} {err[-200:]!r}"
        )
    all_text = m.pop("_all_text")
    rec = {
        "id": rid,
        "arm": arm,
        "task": task,
        "blocked": (TASKS / task / "blocked").is_file(),
        "index": idx,
        "model": model,
        "run_dir": str(run_dir),
        "exit": code,
        "timed_out": timed_out,
        "wall_s": round(wall, 2),
        "bad_json_lines": bad,
        "infra_failure": infra,
        "attempts": attempts,
        **m,
        "outside_calls": outside_calls(events, run_dir),
    }
    m["_all_text"] = all_text
    rec["style"] = style_entry(m["session_id"], run_dir, env)
    rec["grade"] = grade(task, run_dir, root / "grade" / rid, m) if not infra else None
    rec_path.write_text(json.dumps(rec, indent=2) + "\n")
    g = rec["grade"] or {}
    log(
        f"done {rid}: {rec['wall_s']}s steps={rec['steps']} tools={rec['tool_calls']} "
        f"gen={rec['generated_tokens']} words={rec['answer_words']} footer={rec['footer']} "
        f"hidden={g.get('hidden_pass')} style={(rec['style'] or {}).get('has_output_style')}"
        f"{' TIMEOUT' if timed_out else ''}{' INFRA' if infra else ''}"
    )
    return rec


def regrade(raw_dir, root):
    """Recompute metrics and grades from saved event streams and run dirs; no new sessions."""
    for rec_path in sorted(raw_dir.glob("*.json")):
        rec = json.loads(rec_path.read_text())
        events, bad = parse_events((raw_dir / f"{rec['id']}.jsonl").read_text())
        m = metrics(events)
        all_text = m.pop("_all_text")
        rec.update(
            m, bad_json_lines=bad, outside_calls=outside_calls(events, rec["run_dir"])
        )
        m["_all_text"] = all_text
        run_dir = Path(rec["run_dir"])
        if not rec["infra_failure"]:
            if not run_dir.is_dir():
                sys.exit(f"{rec['id']}: run dir {run_dir} is gone; cannot regrade")
            rec["grade"] = grade(rec["task"], run_dir, root / "grade" / rec["id"], m)
        rec_path.write_text(json.dumps(rec, indent=2) + "\n")
    log(f"regraded {len(list(raw_dir.glob('*.json')))} records")


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=300, help="seconds per session")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument(
        "--arms",
        default=DEFAULT_ARMS,
        help="comma-separated: none, concise, or a bench/arms/<name>.md variant",
    )
    ap.add_argument(
        "--tasks", default="", help="comma-separated task dirs (default: all)"
    )
    ap.add_argument("--results", default=str(BENCH / "results"))
    ap.add_argument(
        "--workdir",
        default="/tmp/opencode/concise-bench",
        help="scratch root for fixtures and configs",
    )
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument(
        "--regrade",
        action="store_true",
        help="recompute metrics and grades from results/raw and the run dirs, then report",
    )
    args = ap.parse_args()

    if args.regrade:
        results = Path(args.results)
        regrade(results / "raw", Path(args.workdir))
        subprocess.run(
            [sys.executable, str(BENCH / "report.py"), "--results", str(results)],
            check=True,
        )
        return

    if not shutil.which("opencode"):
        sys.exit("opencode not on PATH")
    root = Path(args.workdir)
    arms = args.arms.split(",")
    setup_root(root, arms)
    results = Path(args.results)
    raw_dir = results / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    tasks = [
        t
        for t in (
            args.tasks.split(",")
            if args.tasks
            else sorted(p.name for p in TASKS.iterdir() if p.is_dir())
        )
    ]
    jobs = [(a, t, i) for i in range(1, args.runs + 1) for t in tasks for a in arms]
    random.Random(args.seed).shuffle(
        jobs
    )  # interleave arms so drift in latency/rate limits hits both
    meta = {
        "started": dt.datetime.now().isoformat(timespec="seconds"),
        "model": args.model,
        "runs": args.runs,
        "arms": arms,
        "tasks": tasks,
        "concurrency": args.concurrency,
        "timeout_s": args.timeout,
        "opencode_version": subprocess.run(
            ["opencode", "--version"], capture_output=True, text=True
        ).stdout.strip(),
        "style_text": (REPO / "styles" / "concise.md").read_text(),
        "arm_styles": {a: style_text(a) for a in arms},
        "repo_commit": subprocess.run(
            ["git", "-C", str(REPO), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
        ).stdout.strip(),
    }
    log(f"{len(jobs)} sessions, concurrency {args.concurrency}, model {args.model}")
    with cf.ThreadPoolExecutor(args.concurrency) as ex:
        futs = [
            ex.submit(one_run, j, root, raw_dir, args.model, args.timeout) for j in jobs
        ]
        for f in cf.as_completed(futs):
            exc = f.exception()
            if exc:
                log(f"harness error: {exc!r}")
    meta["finished"] = dt.datetime.now().isoformat(timespec="seconds")
    meta_path = results / "meta.json"
    if meta_path.exists():
        # Arms added to an existing results dir in a later invocation: keep every arm's text.
        old = json.loads(meta_path.read_text())
        if old.get("model") != meta["model"]:
            sys.exit(
                f"{results} holds runs of {old.get('model')}; use another --results"
            )
        meta["started"] = old.get("started", meta["started"])
        meta["arms"] = old.get("arms", []) + [
            a for a in arms if a not in old.get("arms", [])
        ]
        meta["arm_styles"] = {**old.get("arm_styles", {}), **meta["arm_styles"]}
    meta_path.write_text(json.dumps(meta, indent=2) + "\n")
    subprocess.run(
        [sys.executable, str(BENCH / "report.py"), "--results", str(results)],
        check=True,
    )


if __name__ == "__main__":
    main()
