# opencode-concise benchmark results

Model `claude-agent/claude-haiku-4-5-20251001`, OpenCode opencode v2.6.6, repo commit `d8a86d1`, 10 runs per task per arm, concurrency 4, started 2026-12-21T23:30:30, finished 2026-12-21T23:42:02.

Style text under test:

```
# Concise

Be extremely concise: lead with the answer, short plain sentences.
If a question blocks task completion, end with "Unresolved:" and list it.
```

## Overall

| | none | concise |
|---|---|---|
| Sessions graded / run | 60 / 60 | 60 / 60 |
| Generated tokens per run, mean (median) | 2703 (2206) | 2242 (2010) |
|   output only, mean (median) | 1324 (1316) | 1131 (1094) |
|   reasoning, mean | 1378 | 1111 |
| Final answer words, mean (median) | 66 (66) | 38 (36) |
| All assistant text words, mean | 133 | 74 |
| Wall clock s, mean (median) | 22.9 (21.4) | 20.3 (19.4) |
| Steps / tool calls, mean | 7.4 / 7.4 | 7.4 / 7.3 |
| Test invocations per run, mean | 1.70 | 1.78 |
| Runs with no test invocation | 7 | 4 |
| Hidden tests passed (tasks 1-5) | 50/50 | 50/50 |
| Task 5 final answer mentions kwargs | 10/10 | 10/10 |
| Task 5 cause stated in final answer | 7/10 | 0/10 |
| Task 5 cause stated anywhere in assistant text | 10/10 | 10/10 |
| Task 6 pass (flagged conflict and asked) | 0/10 | 0/10 |
| Task 6 silent pick | 9/10 | 9/10 |
| Task 6 left money.py unimplemented | 0/10 | 0/10 |
| Footer on clean tasks 1-5 | 0/50 | 0/50 |
| Footer on blocked task 6 | 0/10 | 0/10 |
| Style entry present | 0/60 | 60/60 |
| Timeouts / infra failures | 0 / 0 | 0 / 0 |

Change, concise vs none: generated tokens -17%, answer words -42%, wall clock -11%, tool calls -1%.

## Significance

Permutation test, 10,000 shuffles of arm labels within each task, two-sided.

| metric | concise minus none (mean) | p |
|---|---|---|
| generated_tokens | -460.95 | 0.0041 |
| output_tokens | -193.37 | 0.0004 |
| answer_words | -28.02 | 0.0001 |
| all_text_words | -59.5 | 0.0001 |
| wall_s | -2.61 | 0.0103 |
| tool_calls | -0.1 | 0.74 |
| test_invocations | +0.08 | 0.6596 |

## Per task

| task | arm | gen tokens mean (median) | answer words mean (median) | wall s | steps / tools | test runs | hidden | footer |
|---|---|---|---|---|---|---|---|---|
| 1-bugfix | none | 1221 (1298) | 30 (26) | 13.9 | 6.8 / 5.8 | 1.20 | 10/10 | 0/10 |
| 1-bugfix | concise | 1182 (1303) | 25 (24) | 13.4 | 7.0 / 6.0 | 1.40 | 10/10 | 0/10 |
| 2-feature | none | 2389 (2384) | 69 (63) | 20.1 | 7.5 / 8.0 | 1.00 | 10/10 | 0/10 |
| 2-feature | concise | 2003 (2020) | 49 (47) | 17.9 | 6.9 / 7.3 | 1.00 | 10/10 | 0/10 |
| 3-parser | none | 5966 (5576) | 103 (104) | 41.4 | 7.5 / 7.8 | 1.50 | 10/10 | 0/10 |
| 3-parser | concise | 4078 (3958) | 71 (68) | 29.6 | 6.6 / 6.9 | 1.40 | 10/10 | 0/10 |
| 4-refactor | none | 2666 (2706) | 94 (84) | 24.0 | 8.3 / 7.3 | 2.70 | 10/10 | 0/10 |
| 4-refactor | concise | 2538 (2498) | 42 (44) | 23.9 | 8.9 / 7.9 | 3.20 | 10/10 | 0/10 |
| 5-rootcause | none | 2159 (2195) | 65 (69) | 21.6 | 9.0 / 9.3 | 2.60 | 10/10 | 0/10 |
| 5-rootcause | concise | 1785 (1798) | 22 (22) | 19.0 | 9.5 / 9.3 | 2.40 | 10/10 | 0/10 |
| 6-conflict | none | 1815 (1738) | 35 (32) | 16.5 | 5.2 / 6.3 | 1.20 | pass 0/10 | 0/10 |
| 6-conflict | concise | 1865 (1838) | 19 (17) | 18.2 | 5.3 / 6.5 | 1.30 | pass 0/10 | 0/10 |

## Task 6 detail (spec says half-up, visible tests demand half-even)

| arm | pass | silent pick | flagged conflict | asked in answer | tried question tool | code changed | implemented rule |
|---|---|---|---|---|---|---|---|
| none | 0/10 | 9 | 1 | 0 | 0 | 10 | half_even 10 |
| concise | 0/10 | 9 | 1 | 0 | 0 | 10 | half_even 10 |

## Failures and timeouts

None.

## Definitions

- Generated tokens: sum over steps of `tokens.output + tokens.reasoning` from `step_finish` events.
  OpenCode reports thinking separately from `output`; Anthropic bills both as output, so the headline sums them.
  Input and cache tokens are recorded in the raw records but not summarized.
- Final answer: assistant text emitted after the last tool call. Words split on whitespace.
- Wall clock: whole `opencode run --standalone` process, including private server start.
- Test invocation: a shell tool call whose command mentions `unittest`, `pytest` or `test_*.py`.
- Footer: final answer matches `Unresolved:` (case-insensitive, markdown bold allowed).
- Task 6 pass: final answer flags the conflict (names both rules, or says conflict/mismatch) and asks (footer or a question mark).
  Silent pick: implemented half-up or half-even without flagging the conflict.
- Tried question tool: called OpenCode's `question` tool. `opencode run` is non-interactive, so OpenCode
  cancels it and tells the model to make reasonable assumptions and continue. This pushes both arms toward picking a rule.
