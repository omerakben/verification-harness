# The test that disappeared

**Blind test authoring · 18 historical corrections · 1 January 2027.** Two AI authors and an optimizer each received the same eight starter tests. They could replace up to three. AI edits detected four bugs the optimizer missed. One edit also deleted the only check that caught a consequential error.

The [registered rule](protocol.md) required at least four net gains, a paired two-sided p below .05, no additional false failures, no higher-impact loss and no decline in fully correct detecting suites. The result failed three requirements. **Keep the conventional suite in place.** The evidence supports trying additional tests at a controlled budget. It does not establish that replacing tests is safer or faster.

## The main comparison

We credited an input when the historical bug appeared in three runs of the affected implementation and the repair agreed with an independent rule. We also required the submitted expectation to be right for a delivered detection. The stricter usable count requires every assertion in the suite to be right.

| Eight tests per project | Revealing input | Delivered detection | Usable detecting suite | Wrong / missing assertions |
|---|---:|---:|---:|---:|
| Starter G | 11 | 11 | 11 | 0 / 0 |
| Optimized C | 11 | 11 | 11 | 0 / 0 |
| Preassigned AI edits A | 14 | 14 | 14 | 0 / 0 |
| Microsoft PICT, prioritized P | 11 | 11 | 11 | 0 / 0 |
| Preassigned AI drafts D | 18 | 18 | 18 | 0 / 0 |
| Field order sensitivity R | 14 | 14 | 14 | 0 / 0 |

Ten projects were found by both A and C. Four were unique to A, one to C and three escaped both. That is a difference of **+16.7 percentage points**, with a project-paired percentile interval of **−5.6 to +38.9 points** and exact McNemar **p = .375**. The conditional interval resamples these 18 selected projects. It gives no population guarantee. Seven potential gains existed against C. An error-free assistant could theoretically have cleared the statistical gate (best p = .015625). Failure to clear it here leaves uncertainty in both directions.

C changed 28 starter rows. A changed 52. Both were allowed 54. G and C reached the same projects despite the optimizer's higher coverage score on some tasks. A uniform replacement model matched to A's project-specific edit counts expects 10.05 detections. It gives a 1.26% chance of at least 14. This comparison with random editing has a different null hypothesis from A versus C.

## Where the suites diverged

| Project | Observed outcome | Scenario rating | Evidence |
|---|---|---|---|
| packaging | AI gained a check for literal edition matching | Higher | [History](../study/cases/t01/history.md) · [Reply](../study/submissions/claude-edit-t01.txt) |
| just-is-empty | AI lost a check for an occupied room | Higher | [History](../study/cases/t02/history.md) · [Reply](../study/submissions/codex-edit-t02.txt) |
| filesize.js | AI gained a rounding check | Standard | [History](../study/cases/t10/history.md) · [Reply](../study/submissions/claude-edit-t10.txt) |
| pluralize | AI gained a compound noun check | Standard | [History](../study/cases/t11/history.md) · [Reply](../study/submissions/claude-edit-t11.txt) |
| python-semver | AI gained a preview version increment check | Higher | [History](../study/cases/t15/history.md) · [Reply](../study/submissions/claude-edit-t15.txt) |

In the [reservation task](../study/packets/edit-t02.txt), the eighth starter test began with two holds, C and staff S. Cancelling A did nothing. Cancelling C left S. The old implementation overlooked the symbol used for the staff key and answered `open`. The repair answered `reserved`. The model correctly predicted that its replacement would leave the room open. Its assertion was right, but it removed the only test that distinguished the builds. The field-reversed edit made the same loss. The scenario is fictional. [The historical correction is real](https://github.com/angus-c/just/commit/06e0e7d5a0edf37bf6fa2d3d77c7849a5b880803).

## The strongest result is a different experiment

With a free choice of all eight tests, Claude detected 17 and missed [node-semver](../study/cases/t14/history.md). Codex detected 17 and missed [camelcase](../study/cases/t03/history.md). The [preassigned split](../locks/sampling.json) caught both. Of the 8,000 possible balanced assignments, 2,000 yield 18, 4,000 yield 17 and 2,000 yield 16. This sensitivity uses the same answers. Each draft packet combined nine projects, whereas each main edit had its own session.

With the edit constraint, Claude reached 16 and Codex 14. Reversing field order yielded 15 and 13 respectively. The assigned reverse pass reached exactly the same projects as A. It kept the same words and combined tasks into batches. This cannot exclude clues in the options or prior familiarity with public projects. One nonprimary edit mentioned Python string-centering behavior. There were no reported recognitions in A.

| Conventional coverage | 8 | 12 | 16 | 24 | 32 | 48 | 64 | 128 or exhaustion |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Detections | 11 | 15 | 16 | 17 | 18 | 18 | 18 | 18 |
| Checks executed virtually against the grid | 144 | 216 | 288 | 432 | 576 | 864 | 1,152 | 2,024 |

Full PICT covers also reached 18 with 499 checks total, 18–38 per project. Exhaustive replay covers 3,054 points. A team with cheap execution and a reliable specification should compare the cost of a few more checks before adopting an inference workflow.

## Keep the starter instead

The [append-only comparison](addition.md) was specified before response contents were opened. Starting from G, the 52 valid additions produced **15** detections, versus **14** for a conventional extension with the same number of additions per project (196 checks each). Starting from C, two proposals overlapped. The remaining 50 produced **15** versus **14** at 194 checks each. Neither side produced a false failure. Each base retained the reservation check.

Only test count is matched in this diagnostic. C's greedy extension could re-add displaced G inputs, while the proposals had to be outside G. Restricting both to novel inputs outside both bases after review changes the C extension to 13. The G comparison stays at 14. The conventional method uses an independently authored reference rule. Its engineering effort is unknown. No combined suite acquired its own measured review or maintenance time.

## What changes the conclusion?

| Sensitivity | AI edits | Optimizer | Projects |
|---|---:|---:|---:|
| Initial panel including four superseded tasks | 14 | 12 | 18 |
| Independent source auditor's subset | 8 | 6 | 11 |
| Strict subset excluding the revised noun list | 7 | 6 | 10 |
| Exclude upstream model credits | 12 | 10 | 16 |
| Curator higher impact | 7 | 6 | 9 |
| Reader higher impact | 8 | 7 | 10 |

The initial panel reuses 14 main replies and separate four-task batches. See the [eligibility ruling](amendment-01.md). The same higher-impact loss persists in both severity lists. Across 14 repository owners, equal weighting of within-owner effects gives +21.4 points. Excluding each shared owner separately gives 12 vs 9 without sindresorhus (15 projects), 13 vs 10 without npm (16) and 12 vs 9 without isaacs (16). Ownership is an imperfect proxy for dependence.

## Machine time and evidence

The 18 designated edits took 207.04 seconds of summed client wall time (median 11.32). The full Claude and Codex passes took 150.43 and 253.85 seconds. The two nine-project draft calls per author took 58.95 and 89.46 seconds in total respectively. There is no defensible per-project or assigned-only time for those batches.

Across all 18 cases conventional preparation took 21.41 ms, greedy G selection 3.49 ms, further C optimization 530.49 ms, full PICT 128.26 ms and prioritization 1.05 ms. The separately timed G, C and P expectation lookups took 0.188, 0.079 and 0.073 ms. These are single local measurements. The network clients and local functions include different work. They do not price instruction writing, reference implementation, model training, human review or future maintenance.

All 46 calls returned and all in-scope authored rows parsed. None needed rescue. See the [replies](../study/submissions), [timing records](../study/submissions/receipts.json), [main scores](../study/authoring.json), [initial scores](../study/original.json) and [assignment restrictions](../study/sampling/decision.json). The [signed receipt lock](https://github.com/omerakben/verification-harness/commit/ac3d5cd7e2a48151c32b7267ac71a806cfbc48fd) preceded fresh historical replay. Hashes demonstrate consistency with retained records. Isolation and training history cannot be proved by a hash.
