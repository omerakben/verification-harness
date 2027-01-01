# Machine review and maintenance

**Direct model review took about 39 seconds per group and rejected every correct suite in both groups.** That leaves no useful time advantage to claim. After a schema change the same model preserved five original detections per group. After a change to the expected text it preserved every detection, even while getting some checks wrong. The maintained rule accepted all correct suites and the migration script preserved every check. Both controls rely on prior engineering.

The authors were Claude and Codex. Qwen handled review and maintenance independently of the authors. Results here apply to this specific local setup and one attempt at each task. They cannot establish how Claude, Codex or a person would perform those jobs.

The 540 shuffled, masked jobs used the same local Qwen3.8 27B model. Every job started with a fresh request. We measured direct inspection, independent recomputation and two separate changes to the original tests. There were no human participants. Human review minutes and long-term maintenance cost are unknown.

Each project supplied seven ordinary suites. These were the starter, optimizer, prioritized PICT, Claude edits, Codex edits and the two drafts. The two assigned groups select their previously allocated receipts. Their results overlap the named authors. Only the **All ordinary** rows count each original job once. The separate faulty starters never contribute to those rows.

## Review time and accuracy

Every ordinary suite contained eight correct assertions, so every rejection was unnecessary. Invalid reviews count separately. A flag is a complaint about one row. Several flags can occur in one rejected suite. The rule checker uses a maintained reference implementation. Its development and maintenance time are unknown.

### Direct review

| Source and checker | Accepted | Rejected | Invalid | Good rows flagged | Time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Assigned edits · model | 0/18 | 18 | 0 | 84 | 39.40 s |
| Assigned edits · rule | 18/18 | 0 | 0 | 0 | 718.7 µs |
| Optimizer · model | 0/18 | 18 | 0 | 91 | 39.54 s |
| Optimizer · rule | 18/18 | 0 | 0 | 0 | 612.4 µs |
| Assigned drafts · model | 0/18 | 18 | 0 | 90 | 38.74 s |
| Starter · model | 0/18 | 18 | 0 | 79 | 37.63 s |
| PICT eight · model | 0/18 | 18 | 0 | 82 | 45.81 s |
| Claude edits · model | 0/18 | 18 | 0 | 84 | 38.50 s |
| Codex edits · model | 0/18 | 18 | 0 | 88 | 38.82 s |
| Claude drafts · model | 0/18 | 18 | 0 | 84 | 39.44 s |
| Codex drafts · model | 0/18 | 18 | 0 | 93 | 39.26 s |
| All ordinary · model | 0/126 | 126 | 0 | 601 | 279.00 s |
| All ordinary · rule | 126/126 | 0 | 0 | 0 | 5.003 ms |

### Recompute the answer without seeing the expectation

| Source and checker | Accepted | Rejected | Invalid | Good rows flagged | Correct predictions | Time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Assigned edits · model | 0/18 | 18 | 0 | 81 | 63/144 | 52.02 s |
| Assigned edits · rule | 18/18 | 0 | 0 | 0 | 144/144 | 716.8 µs |
| Optimizer · model | 2/18 | 16 | 0 | 82 | 62/144 | 51.12 s |
| Optimizer · rule | 18/18 | 0 | 0 | 0 | 144/144 | 738.7 µs |
| Assigned drafts · model | 1/18 | 17 | 0 | 89 | 55/144 | 49.51 s |
| Starter · model | 2/18 | 16 | 0 | 77 | 67/144 | 52.20 s |
| PICT eight · model | 3/18 | 15 | 0 | 73 | 71/144 | 51.25 s |
| Claude edits · model | 0/18 | 18 | 0 | 86 | 58/144 | 50.97 s |
| Codex edits · model | 0/18 | 18 | 0 | 73 | 71/144 | 52.94 s |
| Claude drafts · model | 0/18 | 18 | 0 | 80 | 64/144 | 50.81 s |
| Codex drafts · model | 1/18 | 17 | 0 | 86 | 58/144 | 50.95 s |
| All ordinary · model | 8/126 | 118 | 0 | 557 | 451/1008 | 360.23 s |
| All ordinary · rule | 126/126 | 0 | 0 | 0 | 1008/1008 | 5.339 ms |

### Separate calibration

Each starter received one deliberately wrong, plausible expectation. The model saw these anonymously. A reviewer could reject the right suite for the wrong reason. The exact count requires finding only the planted slot. All 18 examples share their underlying checks with the starter reference, and each task type uses its own mask.

| Task | Found | Missed | Extra flags | Accepted | Rejected for other flags only | Exact | Invalid | Time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct · model | 16/18 | 2 | 66 | 0 | 2 | 1 | 0 | 39.34 s |
| Direct · rule | 18/18 | 0 | 0 | 0 | 0 | 18 | 0 | 708.6 µs |
| Recompute · model | 16/18 | 2 | 76 | 0 | 2 | 0 | 0 | 53.62 s |
| Recompute · rule | 18/18 | 0 | 0 | 0 | 0 | 18 | 0 | 813.7 µs |

On calibration the model predicted 59 of 144 strings correctly. Among the 16 wrong assertions it flagged, 7 flags came from a different wrong answer. These injected errors cannot estimate the prevalence of author mistakes.

Of the 82 flags on the directly reviewed faulty starters, 16 identified planted errors (19.5%). In recomputation it was 16 of 92 (17.4%). Both methods found most planted mistakes. A user following all their flags would also investigate 66 and 76 correct rows, respectively. For comparison, flagging every slot would find all 18 planted errors and raise 126 false alarms. The ordinary suites and the deliberately altered suites have different error rates by design. Never pool them to predict everyday precision.

For example, [direct review 356](../study/jobs.jsonl#L356) covers the conventional reservation tests. In its masked third slot the room has holds A and C. Cancelling B and then A leaves C, so `reserved` is correct. The reviewer objected to that slot and four other correct ones. The reviewer saw the decoded inputs and explicit rule. Slots were shuffled for each job. The [job builder](../verify/jobs.py) and [independent auditor](../audit/jobs.py) reproduce the presentation and original positions.

## Two planned changes

**Faithful** means all eight slot identities, inputs and assertions were transformed exactly. **Retained** requires a previously revealing input and its correct expectation to survive the prescribed change in the same slot. A coincidental new hit cannot earn credit. **Stale** counts surviving rows with the wrong expected string. **Lost** counts absent or invalid slots. **Unaffected** counts suites for which the specification required no change at all.

### M1 · Schema reversal

Reverse the fields and reverse the options of each field. Keep outputs unchanged.

| Suite and response | Faithful | Retained | Exact rows | Stale | Lost | Unaffected | Time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Assigned edits · model | 0/18 | 5/14 | 30/144 | 82 | 17 | 0 | 126.73 s |
| Assigned edits · script | 18/18 | 14/14 | 144/144 | 0 | 0 | 0 | 642.7 µs |
| Assigned edits · untouched | 0/18 | 0/14 | 0/144 | 99 | 28 | 0 | Untimed |
| Optimizer · model | 0/18 | 5/11 | 52/144 | 67 | 12 | 0 | 125.39 s |
| Optimizer · script | 18/18 | 11/11 | 144/144 | 0 | 0 | 0 | 627.8 µs |
| Optimizer · untouched | 0/18 | 0/11 | 0/144 | 87 | 33 | 0 | Untimed |
| Assigned drafts · model | 0/18 | 5/18 | 36/144 | 82 | 12 | 0 | 130.67 s |
| Assigned drafts · script | 18/18 | 18/18 | 144/144 | 0 | 0 | 0 | 591.4 µs |
| Assigned drafts · untouched | 0/18 | 0/18 | 1/144 | 100 | 22 | 0 | Untimed |
| Starter · model | 0/18 | 3/11 | 34/144 | 77 | 12 | 0 | 129.74 s |
| PICT eight · model | 0/18 | 2/11 | 39/144 | 82 | 8 | 0 | 125.51 s |
| Claude edits · model | 0/18 | 6/16 | 43/144 | 75 | 13 | 0 | 127.65 s |
| Codex edits · model | 0/18 | 7/14 | 29/144 | 85 | 13 | 0 | 127.80 s |
| Claude drafts · model | 0/18 | 5/17 | 42/144 | 74 | 11 | 0 | 131.67 s |
| Codex drafts · model | 0/18 | 6/17 | 32/144 | 84 | 10 | 0 | 128.76 s |
| All ordinary · model | 0/126 | 34/97 | 271/1008 | 544 | 79 | 0 | 896.52 s |
| All ordinary · script | 126/126 | 97/97 | 1008/1008 | 0 | 0 | 0 | 4.325 ms |
| All ordinary · untouched | 0/126 | 0/97 | 2/1008 | 660 | 195 | 0 | Untimed |

### M2 · Selective output prefix

Prefix the expected answer with `REVIEW:` exactly when the first original option index is zero. Keep inputs unchanged.

| Suite and response | Faithful | Retained | Exact rows | Stale | Lost | Unaffected | Time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Assigned edits · model | 17/18 | 14/14 | 142/144 | 2 | 0 | 0 | 121.74 s |
| Assigned edits · script | 18/18 | 14/14 | 144/144 | 0 | 0 | 0 | 609.0 µs |
| Assigned edits · untouched | 0/18 | 12/14 | 109/144 | 35 | 0 | 0 | Untimed |
| Optimizer · model | 15/18 | 11/11 | 141/144 | 3 | 0 | 0 | 119.96 s |
| Optimizer · script | 18/18 | 11/11 | 144/144 | 0 | 0 | 0 | 570.3 µs |
| Optimizer · untouched | 0/18 | 8/11 | 109/144 | 35 | 0 | 0 | Untimed |
| Assigned drafts · model | 17/18 | 18/18 | 143/144 | 1 | 0 | 1 | 119.13 s |
| Assigned drafts · script | 18/18 | 18/18 | 144/144 | 0 | 0 | 1 | 658.5 µs |
| Assigned drafts · untouched | 1/18 | 17/18 | 113/144 | 31 | 0 | 1 | Untimed |
| Starter · model | 17/18 | 11/11 | 143/144 | 1 | 0 | 0 | 118.88 s |
| PICT eight · model | 15/18 | 11/11 | 139/144 | 5 | 0 | 0 | 122.29 s |
| Claude edits · model | 18/18 | 16/16 | 144/144 | 0 | 0 | 0 | 121.48 s |
| Codex edits · model | 16/18 | 14/14 | 141/144 | 3 | 0 | 0 | 121.44 s |
| Claude drafts · model | 16/18 | 17/17 | 142/144 | 2 | 0 | 1 | 118.35 s |
| Codex drafts · model | 18/18 | 17/17 | 144/144 | 0 | 0 | 0 | 119.99 s |
| All ordinary · model | 115/126 | 97/97 | 994/1008 | 14 | 0 | 1 | 842.39 s |
| All ordinary · script | 126/126 | 97/97 | 1008/1008 | 0 | 0 | 1 | 4.054 ms |
| All ordinary · untouched | 1/126 | 82/97 | 770/1008 | 238 | 0 | 1 | Untimed |

### A retained bug can hide a broken test

[Job 53](../study/jobs.jsonl#L53) used the same optimizer suite on the reservation task. The field sizes were `[6,4,4]`. The second masked input `[3,0,0]` should become `[3,3,2]` after complementing each index and reversing the vector. The model produced `[3,3,5]`. The suite still detected the old bug, but only five of eight rows were faithful. [Job 361](../study/jobs.jsonl#L361) added the output prefix to slot three even though its first original index was 3. That suite still detected the bug too.

Neither failed migration is an error by the original test author. These jobs test applying a supplied transformation. They do not test discovering that the interface changed or working out its new semantics.

### Where the work went

These are rows except for index edits, which count individual coordinates, and invalid jobs, which count attempted suites. A weakened hit includes any original revealing slot that failed exact retention. A silent pass is now correct on both builds. An accidental detection is a new or altered check that happens to expose a difference. A malformed or missing slot can make a job invalid while other rows still earn credit. A valid test can change its input and still have the correct expected value for the new input. This is why exact, stale and lost counts need not sum to the initial row count.

| Task | Change required | Index edits | String edits | Old hits | Retained hits | Weakened | Silent pass | Accidental | Invalid jobs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M1 · Assigned edits · model | 144 | 359 | 1 | 27 | 7 | 20 | 0 | 4 | 9 |
| M1 · Assigned edits · script | 144 | 378 | 0 | 27 | 27 | 0 | 0 | 0 | 0 |
| M1 · Assigned edits · untouched | 144 | 0 | 0 | 27 | 0 | 27 | 1 | 3 | 12 |
| M1 · Optimizer · model | 144 | 369 | 0 | 14 | 5 | 9 | 0 | 1 | 7 |
| M1 · Optimizer · script | 144 | 377 | 0 | 14 | 14 | 0 | 0 | 0 | 0 |
| M1 · Optimizer · untouched | 144 | 0 | 0 | 14 | 0 | 14 | 0 | 4 | 12 |
| M1 · All ordinary · model | 1006 | 2612 | 1 | 158 | 44 | 114 | 6 | 18 | 47 |
| M1 · All ordinary · script | 1006 | 2654 | 0 | 158 | 158 | 0 | 0 | 0 | 0 |
| M1 · All ordinary · untouched | 1006 | 0 | 0 | 158 | 0 | 158 | 9 | 23 | 84 |
| M2 · Assigned edits · model | 35 | 0 | 37 | 27 | 27 | 0 | 0 | 0 | 0 |
| M2 · Assigned edits · script | 35 | 0 | 35 | 27 | 27 | 0 | 0 | 0 | 0 |
| M2 · Assigned edits · untouched | 35 | 0 | 0 | 27 | 21 | 6 | 0 | 0 | 0 |
| M2 · Optimizer · model | 35 | 0 | 38 | 14 | 14 | 0 | 0 | 0 | 0 |
| M2 · Optimizer · script | 35 | 0 | 35 | 14 | 14 | 0 | 0 | 0 | 0 |
| M2 · Optimizer · untouched | 35 | 0 | 0 | 14 | 10 | 4 | 0 | 0 | 0 |
| M2 · All ordinary · model | 238 | 0 | 252 | 158 | 158 | 0 | 0 | 0 | 0 |
| M2 · All ordinary · script | 238 | 0 | 238 | 158 | 158 | 0 | 0 | 0 | 0 |
| M2 · All ordinary · untouched | 238 | 0 | 0 | 158 | 123 | 35 | 0 | 0 | 0 |

## Pairing the same projects

These [supplemental questions](downstream-questions.md) were published after seeing the authoring totals and before opening any downstream answer. Positive times mean AI-authored inputs took longer for the same checker. The median is the median of within-project differences. The sign counts ignore ties. Single observations include model latency, scheduling and workload variability.

| Task | Timed pairs | Excluded | Median AI minus optimizer (ms) | AI faster | Optimizer faster | Tied |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| review · machine | 18 | 0 | -103.056625 | 10 | 8 | 0 |
| review · control | 18 | 0 | +0.005708 | 7 | 11 | 0 |
| recompute · machine | 18 | 0 | +24.075605 | 8 | 10 | 0 |
| recompute · control | 18 | 0 | -0.000083 | 10 | 8 | 0 |
| M1 · machine | 18 | 0 | +105.704375 | 8 | 10 | 0 |
| M1 · control | 18 | 0 | -0.000249 | 10 | 8 | 0 |
| M2 · machine | 18 | 0 | +201.778271 | 8 | 10 | 0 |
| M2 · control | 18 | 0 | +0.000229 | 9 | 9 | 0 |

The starter and optimizer selected identical checks on t02, t12, t17. Inputs and expectations matched, with different masks, seeds and job order. The following list reports the project IDs with different accept, reject or invalid decisions or different whole-suite fidelity.

| Task | Model disagreement | Rule disagreement |
| --- | ---: | ---: |
| review | 0 | 0 |
| recompute | 0 | 0 |
| M1 | 0 | 0 |
| M2 | 1 (t02) | 0 |

### Original causes retained by the model

The ten shared hits, four unique gains and one loss describe the original authored suites. The retained counts below require exact migration of at least one old hit. A deterministic migration retained all original detections on both input sources.

| Task | Group | Initial | Retained | Lost |
| --- | ---: | ---: | ---: | ---: |
| M1 · Assigned edits | shared | 10 | 4 (t05, t12, t13, t18) | 6 (t04, t06, t08, t09, t16, t17) |
| M1 · Optimizer | shared | 10 | 4 (t09, t13, t16, t18) | 6 (t04, t05, t06, t08, t12, t17) |
| M1 · Assigned edits | gains | 4 | 1 (t15) | 3 (t01, t10, t11) |
| M1 · Optimizer | loss | 1 | 1 (t02) | 0 |
| M2 · Assigned edits | shared | 10 | 10 (t04, t05, t06, t08, t09, t12, t13, t16, t17, t18) | 0 |
| M2 · Optimizer | shared | 10 | 10 (t04, t05, t06, t08, t09, t12, t13, t16, t17, t18) | 0 |
| M2 · Assigned edits | gains | 4 | 4 (t01, t10, t11, t15) | 0 |
| M2 · Optimizer | loss | 1 | 1 (t02) | 0 |

### Suites that cleared multiple checks

For each review method, start with all fully correct detecting suites. Intersect acceptance with faithful migration on M1, M2 or both. The model performed each job independently on the original tests. This joint count does not simulate sequential repair or measure a combined workflow. The deterministic checker and script preserved every usable detection.

| Model task | Original | Accepted | Also M1 | Also M2 | Both changes and accepted |
| --- | ---: | ---: | ---: | ---: | ---: |
| review · Assigned edits | 14 | 0 | 0 | 0 | 0 |
| review · Optimizer | 11 | 0 | 0 | 0 | 0 |
| review · Assigned drafts | 18 | 0 | 0 | 0 | 0 |
| review · Starter | 11 | 0 | 0 | 0 | 0 |
| review · PICT eight | 11 | 0 | 0 | 0 | 0 |
| recompute · Assigned edits | 14 | 0 | 0 | 0 | 0 |
| recompute · Optimizer | 11 | 1 | 0 | 1 | 0 |
| recompute · Assigned drafts | 18 | 1 | 0 | 1 | 0 |
| recompute · Starter | 11 | 1 | 0 | 1 | 0 |
| recompute · PICT eight | 11 | 1 | 0 | 1 | 0 |

## Runtime and verification

Local inference used `qwen3.8:27b-mxfp8`, Ollama 0.40.26, an 8,192-token context, up to 1,024 generated tokens, a task-specific seed, temperature zero, structured JSON and thinking off. These measured first attempts have no retries. Run-to-run variation remains possible. A single model in this configuration cannot represent all automated review strategies.

Elapsed machine times above sum local request durations including generation. Each rule or edit script duration is a warmed median over 101 runs including parsing and output encoding. We did not time the no-change control. Prompt and generated token counts use the runtime's own counters. Load time is included in the service, so do not add it again.

| Task | Jobs | Normal stop | Infrastructure loss | Timed | Client s | Load s | Prompt tokens | Generated tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| review | 144 | 144 | 0 | 144 | 318.34 | 6.05 | 55,131 | 2,649 |
| recompute | 144 | 144 | 0 | 144 | 413.85 | 0.39 | 46,841 | 10,371 |
| M1 | 126 | 126 | 0 | 126 | 896.52 | 0.36 | 44,055 | 48,279 |
| M2 | 126 | 126 | 0 | 126 | 842.39 | 0.37 | 38,385 | 50,852 |

The first job started at 2027-01-01T15:40:47.715+00:00 and the last ended at 2027-01-01T16:22:04.815+00:00. Summed local request time was 2471.10 seconds. All six runtime statistics reported in the JSON include measurement coverage. Counts of valid decisions can differ from counts of normal process stops.

The [independent recount](../audit/README.md) reconstructed all 540 request digests, the row-level grades and exact measured durations from [raw replies](../study/jobs.jsonl). All ledger fields matched the [published scores](../study/review.json). See [how to verify](reproduce.md) and [the pinned runtime](../verify/local.py). For slot lists, run the audit with its output option. Human time and future upstream change rates remain outside this evidence.
