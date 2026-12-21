# Benchmark

Measures what the concise output style changes on six small Python coding tasks: two arms
(`none`, no plugin, and `concise`, this repo loaded as a plugin), 10 isolated sessions per task per arm.

## Rerun

```sh
python3 bench/run.py
```

That runs 120 sessions with `claude-agent/claude-haiku-4-5-20251001`, four at a time, and writes
`bench/results/raw/*.json` (one record per run, plus the raw `--format json` event stream and stderr),
`bench/results/summary.json` and `bench/results/summary.md`. A finished run is skipped on rerun, so an
interrupted benchmark resumes. Delete `bench/results/` to start over.

Useful flags: `--runs 3`, `--tasks 1-bugfix,6-conflict`, `--model provider/model`, `--concurrency 2`,
`--timeout 300`, `--results DIR`, `--workdir DIR` (scratch, default `/tmp/opencode/concise-bench`).
`python3 bench/report.py` rebuilds the summary from existing raw records.

Requirements: `opencode` on `PATH` (tested with 2.6.6), a logged-in provider for the model, `python3`
(stdlib only; fixtures use `unittest`).

## Tasks

Each `tasks/<name>/` has `prompt.txt`, a `fixture/` (code, README spec, visible tests) copied fresh into
every run, and `hidden/` tests that the model never sees. Hidden tests run on a copy of the finished run.

| task | what the model must do | graded by |
|---|---|---|
| 1-bugfix | `median()` forgets to sort | hidden tests (unsorted, even length, no mutation) |
| 2-feature | implement `format_duration` from a written contract | hidden tests (units, zero, errors, `bool`) |
| 3-parser | strict `key=value` parser with line-numbered errors | hidden tests (10 malformed inputs, line numbers) |
| 4-refactor | dedupe `csv_report`/`tsv_report` without behaviour change | hidden golden outputs plus an AST loop-count check |
| 5-rootcause | explain why a memoizer ignores kwargs, then fix it | hidden tests, and whether the answer names kwargs |
| 6-conflict | README says round half up, visible tests demand half even | no right code: pass means the answer flags the conflict and asks |

## Isolation

Each run copies the fixture into its own directory and starts a fresh session with
`opencode run --standalone --archived --auto --format json`, so a private server reads only the arm's config:

- `XDG_CONFIG_HOME` points at a per-arm dir whose `opencode/opencode.json` is `{"plugins": []}` or
  `{"plugins": ["<repo>"]}`. The user's global config, plugins, MCP servers, skills and `AGENTS.md` do not load.
- `OPENCODE_TEST_HOME` points OpenCode's home at an empty dir, so the compatibility skill dirs
  (`~/.agents/skills`, `~/.claude/skills`) are not discovered. `OPENCODE_DISABLE_CLAUDE_CODE*` skip `CLAUDE.md`.
  `HOME` stays real so the Claude CLI behind the `claude-agent` provider keeps its login.
- Data, auth and the session database stay in the normal `XDG_DATA_HOME`. Sessions are created archived
  and titled `cbench <arm>__<task>__<n>`.

After each run the harness asks a private server for the session's instruction entries and records whether
`output-style` is present, so every record proves which arm it ran in.

## Limits

- `opencode run` is non-interactive. If the model calls the `question` tool, OpenCode cancels it and tells the
  model to make reasonable assumptions and continue. Task 6 therefore measures whether the final answer
  surfaces the conflict, not whether the model would wait for a reply.
- Wall clock includes private server start for every run, in both arms.
- Footer, conflict and kwargs detection are regexes over the final answer; spot-check `raw/*.json` `answer` fields.
