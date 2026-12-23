# opencode-concise

One output style for [OpenCode](https://opencode.ai): answers as short as they can be, with
unresolved questions only when they block task completion.

The whole style is two lines in [`styles/concise.md`](styles/concise.md), the only copy the plugin reads.
No prompt scaffolding, no "you are an expert" preamble, no rule list.

See the demo and the benchmark at [opencode-concise.t128n.dev](https://opencode-concise.t128n.dev/).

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

The current style was picked from nine arms on Haiku 5.5. The arms were seven tasks run 5 times each, with
hidden tests and a blinded judge (GPT-6.3 Astra). See [`bench/results-haiku-5-5`](bench/results-haiku-5-5/summary.md):

| | no style | v0.2 (two lines, no ISO) | current |
|---|---|---|---|
| generated tokens per run (reasoning) | 1885 (447) | 1424 (367) | 1372 (373) |
| final answer words | 153 | 77 | 67 |
| wall clock | 14.8 s | 12.2 s | 12.2 s |
| hidden tests passed | 30/30 | 30/30 | 30/30 |
| footer when blocked / when not | 0/10 / 0/25 | 9/10 / 2/25 | 9/10 / 3/25 |
| judge: clear / usable / lean (1–5) | 3.94 / 3.94 / 1.96 | 4.30 / 4.13 / 3.31 | 4.76 / 4.34 / 4.01 |

Naming ISO 24495-1 costs no measurable reasoning. Reasoning tokens changed by +6 per run against v0.2 (p=0.87),
and its thinking never mentioned the standard. The standard alone, without the concise lines, made
answers longer than v0.2 and wrote no footer. Adding it as a separate last line pushed the footer to the end
of the prompt, and that version wrote `Unresolved: none` on 13 of 25 clean runs. Folding it into line 1 and
writing "Only when" fixed that.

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

- A six-task suite with a strong model is a ceiling: it cannot prove the style is safe on harder work.
  What it did show is that removing narration did not cost a single hidden-test failure.
- The original prompt produced a footer reliably on real work (18/18 in the benchmark), costing ~13 words
  on clean turns. The current prompt adds the footer only when blocked, drops "sacrifice grammar" (newer models
  such as [Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/) get hard to read with it),
  shortens the reminder to a pointer, and asks for ISO 24495-1:2023 plain language. Its numbers are above.
- The Haiku 5.5 comparison has 5 runs per task per arm. Differences between the ISO variants other than
  footer behaviour are mostly within noise. Rerun with `python3 bench/run.py --arms ...` (see
  [`bench/`](bench/README.md)).
- Line references can drift. In 54 styled runs one answer wrote `cache.py:7` where the line was 6. If you
  rely on exact references, add one clause: *quote file:line exactly as read*.
- The style is injected on every request, plus a short reminder per message.

## License

MIT
