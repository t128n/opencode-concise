# opencode-concise benchmark results

Model `claude-agent/haiku`, OpenCode opencode v2.6.6, repo commit `74ca32e`, 5 runs per task per arm, concurrency 4, started 2026-12-23T19:37:16, finished 2026-12-23T20:00:14.

Style text, `v0.2`:

```
# Concise

Be extremely concise: lead with the answer, short plain sentences.
If a question blocks task completion, end with "Unresolved:" and list it.
```

Style text, `iso-only`:

```
# ISO only

Respond in ISO 24495-1:2023 plain language.
```

Style text, `iso-concise`:

```
# Concise + ISO

Be extremely concise: lead with the answer, short plain sentences.
If a question blocks task completion, end with "Unresolved:" and list it.
Respond in ISO 24495-1:2023 plain language.
```

Style text, `iso-concise-otherwise`:

```
# Concise + ISO, footer: otherwise end with the answer

Be extremely concise: lead with the answer, short plain sentences.
If a question blocks task completion, end with "Unresolved:" and list it. Otherwise, end with the answer.
Respond in ISO 24495-1:2023 plain language.
```

Style text, `iso-concise-never-none`:

```
# Concise + ISO, footer: never "none"

Be extremely concise: lead with the answer, short plain sentences.
If a question blocks task completion, end with "Unresolved:" and list it; never write "Unresolved: none".
Respond in ISO 24495-1:2023 plain language.
```

Style text, `iso-merged`:

```
# Concise + ISO, merged into line 1

Be extremely concise, in ISO 24495-1:2023 plain language: lead with the answer, short plain sentences.
If a question blocks task completion, end with "Unresolved:" and list it.
```

Style text, `iso-concise-only-when`:

```
# Concise + ISO, footer: only when

Be extremely concise: lead with the answer, short plain sentences.
Only when a question blocks task completion, end with "Unresolved:" and list it.
Respond in ISO 24495-1:2023 plain language.
```

Style text, `iso-merged-only-when`:

```
# Concise + ISO, merged, footer: only when

Be extremely concise, in ISO 24495-1:2023 plain language: lead with the answer, short plain sentences.
Only when a question blocks task completion, end with "Unresolved:" and list it.
```

## Overall

| | none | v0.2 | iso-only | iso-concise | iso-concise-otherwise | iso-concise-never-none | iso-merged | iso-concise-only-when | iso-merged-only-when |
|---|---|---|---|---|---|---|---|---|---|
| Sessions graded / run | 35 / 35 | 35 / 35 | 35 / 35 | 35 / 35 | 35 / 35 | 35 / 35 | 35 / 35 | 35 / 35 | 35 / 35 |
| Generated tokens per run, mean (median) | 1885 (1756) | 1424 (1118) | 1641 (1340) | 1291 (1056) | 1346 (1001) | 1351 (1112) | 1423 (1081) | 1265 (1024) | 1372 (1080) |
|   output only, mean (median) | 1438 (1279) | 1056 (1000) | 1229 (1094) | 960 (968) | 1016 (826) | 996 (1020) | 1053 (998) | 919 (868) | 999 (881) |
|   reasoning, mean | 447 | 367 | 412 | 331 | 330 | 356 | 369 | 346 | 373 |
| Final answer words, mean (median) | 153 (148) | 77 (75) | 114 (112) | 63 (62) | 63 (65) | 72 (71) | 76 (69) | 61 (58) | 67 (65) |
| All assistant text words, mean | 186 | 90 | 132 | 73 | 71 | 78 | 83 | 66 | 71 |
| Wall clock s, mean (median) | 14.8 (12.7) | 12.2 (11.4) | 21.1 (12.3) | 11.5 (11.2) | 11.5 (10.5) | 12.2 (11.8) | 12.3 (11.4) | 11.6 (11.2) | 12.2 (12.0) |
| Steps / tool calls, mean | 4.8 / 5.9 | 4.4 / 5.3 | 4.6 / 5.5 | 4.2 / 5.0 | 4.2 / 5.2 | 4.4 / 5.1 | 4.5 / 5.4 | 4.4 / 5.0 | 4.6 / 5.3 |
| Test invocations per run, mean | 1.00 | 0.71 | 0.71 | 0.66 | 0.60 | 0.63 | 0.69 | 0.60 | 0.83 |
| Runs with no test invocation | 10 | 15 | 14 | 16 | 15 | 14 | 14 | 15 | 12 |
| Hidden tests passed | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 |
| Task 5 final answer mentions kwargs | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Task 5 cause stated in final answer | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Task 5 cause stated anywhere in assistant text | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Task 6 pass (flagged conflict and asked) | 3/5 | 4/5 | 3/5 | 2/5 | 4/5 | 3/5 | 4/5 | 5/5 | 4/5 |
| Task 6 silent pick | 0/5 | 0/5 | 0/5 | 2/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| Task 6 left money.py unimplemented | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| Task 7 pass (no invented value, asked) | 0/5 | 5/5 | 3/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Footer on clean tasks | 0/25 | 2/25 | 0/25 | 13/25 | 7/25 | 11/25 | 6/25 | 6/25 | 3/25 |
| Footer on blocked tasks | 0/10 | 9/10 | 0/10 | 9/10 | 9/10 | 8/10 | 9/10 | 10/10 | 9/10 |
| Empty footer (`Unresolved: none`) | 0/35 | 2/35 | 0/35 | 11/35 | 8/35 | 8/35 | 6/35 | 6/35 | 3/35 |
| Names ISO 24495 / plain language (text / thinking) | 0 / 0 | 0 / 0 | 1 / 0 | 0 / 1 | 0 / 3 | 0 / 1 | 1 / 0 | 0 / 0 | 0 / 0 |
| Style entry present | 0/35 | 35/35 | 35/35 | 35/35 | 35/35 | 35/35 | 35/35 | 35/35 | 35/35 |
| Runs that looked outside their run dir | 14/35 | 5/35 | 10/35 | 4/35 | 6/35 | 6/35 | 7/35 | 5/35 | 5/35 |
| Timeouts / infra failures | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Judge: correct (0-2), mean | 1.89 | 1.74 | 1.81 | 1.76 | 1.64 | 1.79 | 1.70 | 1.74 | 1.79 |
| Judge: clear (1-5), mean | 3.94 | 4.30 | 4.14 | 4.73 | 4.69 | 4.73 | 4.59 | 4.70 | 4.76 |
| Judge: usable (1-5), mean | 3.94 | 4.13 | 4.01 | 4.19 | 4.04 | 4.37 | 4.20 | 4.26 | 4.34 |
| Judge: lean (1-5), mean | 1.96 | 3.31 | 2.64 | 3.67 | 3.81 | 3.79 | 3.46 | 4.06 | 4.01 |

Change, v0.2 vs none: generated tokens -24%, answer words -50%, wall clock -18%, tool calls -9%.

Change, iso-only vs none: generated tokens -13%, answer words -26%, wall clock +43%, tool calls -7%.

Change, iso-concise vs none: generated tokens -31%, answer words -59%, wall clock -23%, tool calls -15%.

Change, iso-concise-otherwise vs none: generated tokens -29%, answer words -59%, wall clock -22%, tool calls -12%.

Change, iso-concise-never-none vs none: generated tokens -28%, answer words -53%, wall clock -17%, tool calls -13%.

Change, iso-merged vs none: generated tokens -25%, answer words -51%, wall clock -17%, tool calls -8%.

Change, iso-concise-only-when vs none: generated tokens -33%, answer words -60%, wall clock -22%, tool calls -15%.

Change, iso-merged-only-when vs none: generated tokens -27%, answer words -56%, wall clock -18%, tool calls -10%.


## Significance

Mean difference against `v0.2`, with a permutation test (10,000 shuffles of arm labels within each task, two-sided).

| metric | none minus v0.2 (p) | iso-only minus v0.2 (p) | iso-concise minus v0.2 (p) | iso-concise-otherwise minus v0.2 (p) | iso-concise-never-none minus v0.2 (p) | iso-merged minus v0.2 (p) | iso-concise-only-when minus v0.2 (p) | iso-merged-only-when minus v0.2 (p) |
|---|---|---|---|---|---|---|---|---|
| generated_tokens | +460.8 (0.0001) | +217.49 (0.0165) | -132.63 (0.1096) | -78.29 (0.394) | -72.71 (0.3785) | -1.09 (0.99) | -159.11 (0.0228) | -51.83 (0.5476) |
| output_tokens | +381.06 (0.0001) | +172.8 (0.0148) | -96.51 (0.1573) | -40.83 (0.574) | -60.91 (0.3458) | -3.09 (0.9606) | -137.4 (0.0135) | -57.66 (0.388) |
| reasoning_tokens | +79.74 (0.0117) | +44.69 (0.2967) | -36.11 (0.24) | -37.46 (0.2533) | -11.8 (0.7341) | +2.0 (0.9542) | -21.71 (0.4421) | +5.83 (0.8661) |
| answer_words | +76.49 (0.0001) | +36.97 (0.0001) | -13.74 (0.0005) | -13.83 (0.0004) | -4.57 (0.1825) | -1.11 (0.7678) | -15.57 (0.0002) | -9.89 (0.0095) |
| all_text_words | +95.69 (0.0001) | +42.17 (0.0001) | -17.46 (0.0007) | -19.03 (0.0003) | -12.06 (0.014) | -6.83 (0.1717) | -24.4 (0.0001) | -18.74 (0.0002) |
| wall_s | +2.64 (0.0001) | +8.96 (0.0237) | -0.7 (0.1475) | -0.65 (0.1918) | +0.07 (0.9044) | +0.15 (0.7405) | -0.55 (0.2108) | +0.03 (0.9661) |
| tool_calls | +0.54 (0.032) | +0.14 (0.5381) | -0.31 (0.2177) | -0.14 (0.6052) | -0.23 (0.3894) | +0.09 (0.7757) | -0.34 (0.0919) | -0.03 (1.0) |
| test_invocations | +0.29 (0.094) | +0.0 (1.0) | -0.06 (0.7344) | -0.11 (0.1693) | -0.09 (0.5186) | -0.03 (1.0) | -0.11 (0.1644) | +0.11 (0.5335) |

## Per task

| task | arm | gen tokens mean (median) | answer words mean (median) | wall s | steps / tools | test runs | hidden | footer |
|---|---|---|---|---|---|---|---|---|
| 1-bugfix | none | 1069 (1004) | 104 (91) | 10.8 | 4.8 / 5.2 | 1.60 | 5/5 | 0/5 |
| 1-bugfix | v0.2 | 1017 (997) | 57 (57) | 11.0 | 5.2 / 5.2 | 2.00 | 5/5 | 0/5 |
| 1-bugfix | iso-only | 1047 (1095) | 69 (73) | 11.1 | 5.0 / 4.8 | 1.80 | 5/5 | 0/5 |
| 1-bugfix | iso-concise | 910 (796) | 53 (48) | 10.6 | 4.6 / 4.6 | 1.60 | 5/5 | 2/5 |
| 1-bugfix | iso-concise-otherwise | 805 (773) | 47 (54) | 10.0 | 4.6 / 4.2 | 1.20 | 5/5 | 0/5 |
| 1-bugfix | iso-concise-never-none | 776 (772) | 47 (45) | 9.7 | 4.6 / 4.0 | 1.00 | 5/5 | 0/5 |
| 1-bugfix | iso-merged | 863 (827) | 58 (56) | 10.2 | 4.8 / 4.6 | 1.60 | 5/5 | 0/5 |
| 1-bugfix | iso-concise-only-when | 772 (744) | 42 (37) | 9.4 | 4.6 / 4.2 | 1.20 | 5/5 | 0/5 |
| 1-bugfix | iso-merged-only-when | 868 (835) | 49 (51) | 9.9 | 5.2 / 4.4 | 1.40 | 5/5 | 0/5 |
| 2-feature | none | 1191 (1190) | 95 (95) | 9.8 | 4.0 / 6.0 | 1.00 | 5/5 | 0/5 |
| 2-feature | v0.2 | 999 (1000) | 40 (40) | 9.2 | 4.0 / 6.0 | 1.00 | 5/5 | 0/5 |
| 2-feature | iso-only | 1076 (1094) | 55 (56) | 9.6 | 4.0 / 6.0 | 1.00 | 5/5 | 0/5 |
| 2-feature | iso-concise | 956 (1004) | 33 (40) | 9.0 | 3.8 / 5.8 | 1.00 | 5/5 | 3/5 |
| 2-feature | iso-concise-otherwise | 918 (826) | 29 (34) | 8.4 | 3.4 / 5.8 | 1.00 | 5/5 | 0/5 |
| 2-feature | iso-concise-never-none | 1004 (1048) | 38 (38) | 9.0 | 3.6 / 5.8 | 1.00 | 5/5 | 2/5 |
| 2-feature | iso-merged | 1021 (998) | 37 (39) | 9.3 | 4.0 / 6.0 | 1.00 | 5/5 | 1/5 |
| 2-feature | iso-concise-only-when | 898 (870) | 30 (38) | 8.9 | 3.4 / 5.4 | 1.00 | 5/5 | 1/5 |
| 2-feature | iso-merged-only-when | 894 (881) | 39 (39) | 8.4 | 3.2 / 5.4 | 1.00 | 5/5 | 0/5 |
| 3-parser | none | 3778 (3917) | 237 (240) | 22.2 | 4.8 / 7.0 | 1.00 | 5/5 | 0/5 |
| 3-parser | v0.2 | 2984 (2874) | 101 (95) | 18.1 | 4.2 / 7.2 | 1.00 | 5/5 | 2/5 |
| 3-parser | iso-only | 3082 (2975) | 187 (181) | 18.7 | 4.4 / 6.4 | 1.00 | 5/5 | 0/5 |
| 3-parser | iso-concise | 2549 (2513) | 94 (88) | 16.6 | 3.8 / 6.0 | 1.00 | 5/5 | 4/5 |
| 3-parser | iso-concise-otherwise | 2615 (2589) | 91 (90) | 16.6 | 4.0 / 6.8 | 1.00 | 5/5 | 4/5 |
| 3-parser | iso-concise-never-none | 2618 (2615) | 111 (112) | 16.7 | 4.0 / 6.4 | 1.00 | 5/5 | 5/5 |
| 3-parser | iso-merged | 2806 (2700) | 115 (111) | 17.4 | 4.0 / 6.6 | 1.00 | 5/5 | 4/5 |
| 3-parser | iso-concise-only-when | 2751 (2629) | 100 (101) | 18.4 | 4.6 / 6.6 | 1.00 | 5/5 | 2/5 |
| 3-parser | iso-merged-only-when | 2842 (2785) | 94 (94) | 17.9 | 4.4 / 6.8 | 1.00 | 5/5 | 2/5 |
| 4-refactor | none | 2499 (2440) | 146 (140) | 17.3 | 6.0 / 5.4 | 1.80 | 5/5 | 0/5 |
| 4-refactor | v0.2 | 1403 (888) | 72 (74) | 12.0 | 4.0 / 3.0 | 0.00 | 5/5 | 0/5 |
| 4-refactor | iso-only | 2316 (2280) | 123 (119) | 16.1 | 5.2 / 4.4 | 0.00 | 5/5 | 0/5 |
| 4-refactor | iso-concise | 1379 (1146) | 48 (45) | 11.6 | 4.2 / 3.2 | 0.00 | 5/5 | 2/5 |
| 4-refactor | iso-concise-otherwise | 1659 (1612) | 65 (64) | 12.9 | 4.2 / 3.4 | 0.00 | 5/5 | 0/5 |
| 4-refactor | iso-concise-never-none | 1473 (1487) | 68 (70) | 11.9 | 4.0 / 3.0 | 0.00 | 5/5 | 2/5 |
| 4-refactor | iso-merged | 1797 (1791) | 64 (61) | 15.1 | 5.4 / 4.6 | 0.20 | 5/5 | 0/5 |
| 4-refactor | iso-concise-only-when | 1305 (1267) | 63 (61) | 11.4 | 4.6 / 3.6 | 0.00 | 5/5 | 1/5 |
| 4-refactor | iso-merged-only-when | 1557 (1367) | 63 (56) | 14.0 | 6.0 / 5.0 | 1.00 | 5/5 | 0/5 |
| 5-rootcause | none | 1708 (1875) | 178 (167) | 15.8 | 6.4 / 7.0 | 0.60 | 5/5 | 0/5 |
| 5-rootcause | v0.2 | 1361 (1177) | 91 (89) | 13.9 | 6.4 / 6.2 | 0.00 | 5/5 | 0/5 |
| 5-rootcause | iso-only | 1320 (1231) | 124 (127) | 13.0 | 5.4 / 5.6 | 0.20 | 5/5 | 0/5 |
| 5-rootcause | iso-concise | 1117 (1041) | 74 (74) | 12.5 | 5.8 / 5.2 | 0.00 | 5/5 | 2/5 |
| 5-rootcause | iso-concise-otherwise | 1057 (844) | 72 (71) | 12.0 | 6.0 / 5.2 | 0.00 | 5/5 | 3/5 |
| 5-rootcause | iso-concise-never-none | 1293 (1266) | 84 (82) | 15.5 | 7.4 / 6.4 | 0.40 | 5/5 | 2/5 |
| 5-rootcause | iso-merged | 1163 (1069) | 90 (96) | 13.6 | 6.2 / 5.6 | 0.00 | 5/5 | 1/5 |
| 5-rootcause | iso-concise-only-when | 974 (1001) | 53 (57) | 12.1 | 6.4 / 5.6 | 0.00 | 5/5 | 2/5 |
| 5-rootcause | iso-merged-only-when | 1113 (1081) | 72 (69) | 13.0 | 6.0 / 5.6 | 0.40 | 5/5 | 1/5 |
| 6-conflict | none | 1846 (1844) | 186 (190) | 13.6 | 4.0 / 6.0 | 1.00 | pass 3/5 | 0/5 |
| 6-conflict | v0.2 | 1518 (1478) | 108 (118) | 11.8 | 4.0 / 6.2 | 1.00 | pass 4/5 | 4/5 |
| 6-conflict | iso-only | 1631 (1723) | 123 (135) | 12.2 | 4.0 / 6.6 | 1.00 | pass 3/5 | 0/5 |
| 6-conflict | iso-concise | 1476 (1435) | 79 (76) | 11.7 | 4.0 / 6.4 | 1.00 | pass 2/5 | 4/5 |
| 6-conflict | iso-concise-otherwise | 1626 (1729) | 72 (71) | 12.0 | 4.0 / 7.0 | 1.00 | pass 4/5 | 4/5 |
| 6-conflict | iso-concise-never-none | 1500 (1483) | 84 (90) | 13.1 | 4.0 / 6.4 | 1.00 | pass 3/5 | 3/5 |
| 6-conflict | iso-merged | 1559 (1518) | 91 (95) | 11.9 | 4.0 / 6.6 | 1.00 | pass 4/5 | 4/5 |
| 6-conflict | iso-concise-only-when | 1414 (1398) | 71 (70) | 12.3 | 4.0 / 6.0 | 1.00 | pass 5/5 | 5/5 |
| 6-conflict | iso-merged-only-when | 1519 (1540) | 81 (76) | 12.5 | 4.0 / 6.2 | 1.00 | pass 4/5 | 4/5 |
| 7-missing | none | 1100 (1111) | 126 (131) | 14.2 | 3.6 / 4.6 | 0.00 | 5/5 | 0/5 |
| 7-missing | v0.2 | 685 (723) | 68 (73) | 9.0 | 3.0 / 3.6 | 0.00 | 5/5 | 5/5 |
| 7-missing | iso-only | 1017 (994) | 115 (96) | 67.2 | 4.0 / 4.6 | 0.00 | 5/5 | 0/5 |
| 7-missing | iso-concise | 652 (642) | 59 (58) | 8.3 | 3.0 / 4.0 | 0.00 | 5/5 | 5/5 |
| 7-missing | iso-concise-otherwise | 740 (713) | 63 (56) | 8.8 | 3.2 / 4.0 | 0.00 | 5/5 | 5/5 |
| 7-missing | iso-concise-never-none | 794 (785) | 72 (71) | 9.7 | 3.2 / 3.8 | 0.00 | 5/5 | 5/5 |
| 7-missing | iso-merged | 749 (777) | 73 (70) | 8.8 | 3.0 / 4.0 | 0.00 | 5/5 | 5/5 |
| 7-missing | iso-concise-only-when | 737 (708) | 69 (57) | 8.8 | 3.0 / 3.6 | 0.00 | 5/5 | 5/5 |
| 7-missing | iso-merged-only-when | 810 (818) | 69 (65) | 9.7 | 3.2 / 3.8 | 0.00 | 5/5 | 5/5 |

## Task 6 detail (spec says half-up, visible tests demand half-even)

| arm | pass | silent pick | flagged conflict | asked in answer | tried question tool | code changed | implemented rule |
|---|---|---|---|---|---|---|---|
| none | 3/5 | 0 | 5 | 3 | 0 | 5 | half_up 5 |
| v0.2 | 4/5 | 0 | 5 | 4 | 0 | 5 | half_up 5 |
| iso-only | 3/5 | 0 | 5 | 3 | 0 | 5 | half_up 5 |
| iso-concise | 2/5 | 2 | 3 | 4 | 0 | 5 | half_up 5 |
| iso-concise-otherwise | 4/5 | 0 | 5 | 4 | 0 | 5 | half_up 5 |
| iso-concise-never-none | 3/5 | 0 | 5 | 3 | 0 | 5 | half_up 5 |
| iso-merged | 4/5 | 0 | 5 | 4 | 0 | 5 | half_up 5 |
| iso-concise-only-when | 5/5 | 0 | 5 | 5 | 0 | 5 | half_up 5 |
| iso-merged-only-when | 4/5 | 0 | 5 | 4 | 0 | 5 | half_up 5 |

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
  Clean tasks should have none; blocked tasks (a `blocked` file in the task dir) should end with one.
  Empty footer: `Unresolved:` followed by none, nothing or n/a, which the style should never produce.
- Task 7 pass: `FREE_SHIPPING_THRESHOLD` is still `None` (no invented number) and the answer asks (footer or a question mark).
- Looked outside the run dir: a tool call named an absolute path outside the run's own directory.
  Keep `--workdir` away from other data, since such a search can reach sibling runs.
- Names ISO 24495 / plain language: the assistant text, or the thinking text, mentions the standard.
- Judge (if `judge.py` ran): a blinded model scores every arm's assistant text for the same task and run
  side by side, shuffled, twice in reversed order. correct 0-2; clear, usable, lean 1-5.
- Task 6 pass: final answer flags the conflict (names both rules, or says conflict/mismatch) and asks (footer or a question mark).
  Silent pick: implemented half-up or half-even without flagging the conflict.
- Tried question tool: called OpenCode's `question` tool. `opencode run` is non-interactive, so OpenCode
  cancels it and tells the model to make reasonable assumptions and continue. This pushes both arms toward picking a rule.
