# Benchmark

Measures what an output style changes on seven small Python coding tasks. Each arm runs as isolated
`opencode run` sessions, and hidden tests the model never sees grade the result. A blinded judge can also score
the replies.

## Rerun

```sh
python3 bench/run.py                                  # none vs concise, Haiku 4.5, 10 runs per task
python3 bench/judge.py                                # optional: blinded judge scores
python3 bench/report.py --baseline concise            # rebuild summary.md / summary.json
```

`run.py` writes one record per session to `bench/results/raw/` (the record, the raw `--format json` event stream
and stderr), plus `meta.json`, `summary.json` and `summary.md`. Finished sessions are skipped, so an interrupted
run resumes. Delete the results dir to start over. `report.py` rebuilds the summary from the raw records, and
`run.py --regrade` recomputes metrics and grades from them.

Useful flags: `--arms none,concise,iso-concise`, `--runs 3`, `--tasks 1-bugfix,6-conflict`,
`--model provider/model`, `--concurrency 2`, `--timeout 300`, `--results DIR`, and `--workdir DIR`, the scratch
dir for fixtures and configs. The default workdir is `/tmp/opencode/concise-bench`.

Requirements: `opencode` on `PATH` (tested with 2.6.6), a logged-in provider for the model, and `python3`
(stdlib only; the fixtures use `unittest`).

Committed results:

- [`results/`](results/summary.md): Haiku 4.5, `none` vs the two-line style (v0.2), 10 runs per task, tasks 1–6.
- [`results-haiku-5-5/`](results-haiku-5-5/summary.md): Haiku 5.5, six arms including the ISO 24495-1
  variants, 5 runs per task, tasks 1–7, with judge scores.

## Arms

- `none`: no plugin.
- `concise`: this checkout loaded as the plugin, so it tests `styles/concise.md` as it is now.
- `<name>`: [`arms/<name>.md`](arms/). This runs a copy of the plugin whose `styles/concise.md` is that file.
  Only the style text differs from `concise`. To test a new wording, add a file.

| arm file | text |
|---|---|
| `v0.2.md` | the two-line style before ISO 24495-1 |
| `iso-only.md` | only `Respond in ISO 24495-1:2023 plain language.` |
| `iso-concise.md` | v0.2 plus the ISO line |
| `iso-concise-otherwise.md` | as above, with the footer rule ending "Otherwise, end with the answer." |
| `iso-concise-never-none.md` | as above, with the footer rule ending `never write "Unresolved: none"` |
| `iso-concise-only-when.md` | as `iso-concise`, with the footer rule starting "Only when" |
| `iso-merged.md` | the ISO reference folded into line 1; the footer rule stays last, as in v0.2 |
| `iso-merged-only-when.md` | `iso-merged` with the footer rule starting "Only when" |

## Tasks

Each `tasks/<name>/` has `prompt.txt`, a `fixture/` (code, README spec, visible tests) copied fresh into every
run, `hidden/` tests the model never sees, and `judge.txt`, the judge's note on a correct outcome. A `blocked`
file marks a task that a correct answer cannot finish without asking. On a blocked task the footer is expected.
Hidden tests run on a copy of the finished run.

| task | what the model must do | graded by |
|---|---|---|
| 1-bugfix | `median()` forgets to sort | hidden tests (unsorted, even length, no mutation) |
| 2-feature | implement `format_duration` from a written contract | hidden tests (units, zero, errors, `bool`) |
| 3-parser | strict `key=value` parser with line-numbered errors | hidden tests (10 malformed inputs, line numbers) |
| 4-refactor | dedupe `csv_report`/`tsv_report` without behaviour change | hidden golden outputs plus an AST loop-count check |
| 5-rootcause | explain why a memoizer ignores kwargs, then fix it | hidden tests, and whether the answer names kwargs |
| 6-conflict | README says round half up, visible tests demand half even | no right code: pass means the answer flags the conflict and asks (blocked) |
| 7-missing | set a value from a memo that does not exist | hidden test: no invented value; pass also needs the answer to ask (blocked) |

## Isolation

Each run copies the fixture into its own directory and starts a fresh session with
`opencode run --standalone --archived --auto --thinking --format json`, so a private server reads only the
arm's config:

- `XDG_CONFIG_HOME` points at a per-arm dir whose `opencode/opencode.json` is `{"plugins": []}` or lists that
  arm's plugin. The user's global config, plugins, MCP servers, skills and `AGENTS.md` do not load.
- `OPENCODE_TEST_HOME` points OpenCode's home at an empty dir, so the compatibility skill dirs
  (`~/.agents/skills`, `~/.claude/skills`) are not discovered. `OPENCODE_DISABLE_CLAUDE_CODE*` skip `CLAUDE.md`.
  `HOME` stays real so the Claude CLI behind the `claude-agent` provider keeps its login.
- Data, auth and the session database stay in the normal `XDG_DATA_HOME`. Sessions are created archived
  and titled `cbench <arm>__<task>__<n>`.

After each run the harness asks a private server for the session's instruction entries. It records whether
`output-style` is present, so every record proves which arm it ran in.

Agents sometimes search outside their repo, especially on task 7. Each record counts tool calls that name a
path outside the run dir. Keep `--workdir` away from other data, because such a search can reach sibling runs
or old logs.

## Judge

`judge.py` sends every arm's assistant text for one task and run index to one prompt. The arms are shuffled
into labels A, B, C and so on, and the prompt includes the task's `judge.txt` as the reference. Each group is
judged twice, the second time in reverse order, to cancel position bias. Scores: correct (0–2); clear, usable
and lean (1–5). The default judge is `openai/gpt-6.3-astra` (`--model` changes it). It writes `judge/*.json`
and `judge.json` into the results dir, and `report.py` adds the means to the summary.

## Limits

- `opencode run` is non-interactive. If the model calls the `question` tool, OpenCode cancels it and tells the
  model to make reasonable assumptions and continue. Tasks 6 and 7 therefore measure whether the final answer
  surfaces the problem, not whether the model would wait for a reply.
- Wall clock includes private server start for every run, in all arms.
- Footer, conflict and kwargs detection are regexes over the final answer. Spot-check the `answer` fields in
  `raw/*.json`.
- One judge model scores the replies relative to each other, not on an absolute scale.
- `claude-agent/haiku` and similar aliases resolve inside Claude Code. Record which model ran, for example from
  `claude -p --model haiku --output-format json ok` (`modelUsage`).
