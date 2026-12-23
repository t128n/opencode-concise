# opencode-concise

One output style for [OpenCode](https://opencode.ai): answers as short as they can be, with
unresolved questions only when they block task completion.

The whole style is two lines in [`styles/concise.md`](styles/concise.md), the only copy the plugin reads.
No prompt scaffolding, no "you are an expert" preamble, no rule list.

```
Done. `duration.py` implements the contract, and both tests pass.
```

When blocked:

```
Spec requires half-up rounding; tests require half-even.

Unresolved:
- Which rounding rule is authoritative?
```

## Install

Requires OpenCode **2.2.0** or later. No config entry, no package manager.

OpenCode loads every immediate plugin directory under `~/.config/opencode/plugins/`, so a plain clone is
the install:

```sh
git clone https://github.com/t128n/opencode-concise ~/.config/opencode/plugins/opencode-concise
```

That is global: every project gets the style. For one project only, clone into its plugin directory
instead, since `<repo>/.opencode/plugins/` is discovered the same way:

```sh
git clone https://github.com/t128n/opencode-concise <repo>/.opencode/plugins/opencode-concise
```

`~/.local/share/opencode/plugins/` is **not** a discovery path — only the config directory is.

If you keep the clone somewhere else, skip discovery and point at it explicitly in
`opencode.json(c)`; absolute and `file://` paths both work:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "plugins": ["/Users/you/src/opencode-concise"]
}
```

## Update

```sh
git -C ~/.config/opencode/plugins/opencode-concise pull
```

New sessions pick up the new code; OpenCode watches its config directory, so no restart is needed.
Verified by pushing a marker change, pulling, and opening a session — the change was live.

Remove it with `rm -rf ~/.config/opencode/plugins/opencode-concise`.

## Turn it off

Per session, set metadata `outputStyle` to `none` (or `off`, or `default`) before prompting:

```sh
opencode api session.create -d '{"location":{"directory":"'$PWD'"},"metadata":{"outputStyle":"none"}}'
```

Subagent sessions are never styled — they run their own prompts, as with Claude Code output styles.

## Or skip the plugin entirely

If you already use [`@capybearista/opencode-output-styles`](https://www.npmjs.com/package/@capybearista/opencode-output-styles),
copy [`styles/concise.md`](styles/concise.md) into `.opencode/output-styles/concise.md` in your project
(or `~/.config/opencode/output-styles/`) and select it with `/output-style`. Same text, their infrastructure.

## How it works

- On the first prompt of a session, the style is attached as a session instruction entry under the key
  `output-style`. It applies to every model request in that session, survives compaction, and never
  rewrites what the model has already seen, so the prompt cache keeps working.
- Each user message sent while the style is active carries a one-line `<system-reminder>` naming it.
- The plugin is inert outside the projects that list it, holds no state, and has no dependencies beyond
  the `@opencode/plugin` peer that OpenCode provides.

Verified on OpenCode 2.3.0 with DeepSeek V4.1 Flash; the mechanism is the same one the npm output-styles
plugin uses, which is what makes it cache-friendly.

## What to expect

The current two-line prompt was benchmarked on Haiku 4.5 with OpenCode 2.6.6:
six tasks, ten runs per task per arm (60 sessions per arm).

| | no style | concise |
|---|---|---|
| final-answer words per run | 66 | 38 (−42%) |
| generated tokens per run (output + reasoning) | 2703 | 2242 (−17%) |
| output-only tokens per run | 1324 | 1131 (−15%) |
| wall clock | 22.9 s | 20.3 s (−11%) |
| hidden-test passes (tasks 1–5) | 50/50 | 50/50 |
| spec/test conflict task passes (task 6) | 0/10 | 0/10 |

See the [full benchmark report](bench/results/summary.md) for per-task results
and metric definitions.

### Historical benchmark (original prompt)

The original prompt (`Be extremely concise. Sacrifice grammar for concision.` plus an always-on footer) was measured on a six-task coding suite
(bugfix, feature, strict parser, refactor, root-cause explanation, spec-vs-test conflict), three runs per task
per arm, hidden tests the model never saw:

| | no style | original style |
|---|---|---|
| output tokens per run | 2076 | 914 (−56%) |
| answer words | 241 | 77 (−68%) |
| wall clock | 30.8 s | 18.1 s |
| steps / tool calls | 8.0 / 10.9 | 5.6 / 6.2 |
| hidden tests passed | 12/12 | 12/12 |

The model still ran the test suite about as often as an unstyle run (1.22 vs 1.67 invocations per task),
so the savings come from prose, not from skipping work.

## Caveats

- Matching hidden-test results on five tasks are encouraging, but do not establish equal quality on
  harder tasks or in copywriting and other artifacts.
- On the root-cause task, both arms stated the cause somewhere in all 10 turns. It appeared in
  7/10 baseline final answers and 0/10 concise final answers.
- Both arms failed the deliberate spec/test conflict in the non-interactive harness. Neither wrote
  the requested Unresolved list. This does not establish how interactive sessions would behave.
- The historical prompt produced a footer even on clean turns (18/18 runs), costing ~13 words.
  The current prompt produced no footer on the 50 clean runs, but also none on the ten conflict runs.
- Line references can drift. In 54 styled runs one answer wrote `cache.py:7` where the line was 6. If you
  rely on exact references, add one clause: *quote file:line exactly as read*.
- The style is injected on every request, plus a short reminder per message.

## License

MIT
