# What did eight tests catch?

**Verification Harness · Study 03 · 1 January 2027**

[Four-page PDF](brief.pdf) · [Project comparison](../results.html) · [Reproduce the findings](reproduce.md) · [Human replication kit](../kit/README.md)

**Protect the existing regression suite. Test AI suggestions as additions.** With the same starting checks and the same edit limit, AI authors exposed 14 of 18 historical defects. An optimizer exposed 11. AI gained four detections and lost one higher-impact check. The increase fell short of the [decision rule published before selection](protocol.md). We have evidence for specific useful suggestions. The result does not justify automatic replacement.

## The cost of one deleted test

A room has two holds, one for club C and one for staff. Cancelling club A changes nothing. Cancelling C leaves the staff hold. An old version of [just-is-empty](../study/cases/t02/history.md) overlooked an object key stored as a JavaScript symbol. In the fictional booking scenario, it would display an occupied slot as open.

| Slot eight | Initial holds | Cancellations | Correct | Old build | Fix |
|---|---|---|---|---|---|
| Starter and optimizer | Club C, staff | A then C | Reserved | Open | Reserved |
| Assigned AI edit | Club A, staff | A then staff | Open | Open | Open |

Both assertions are right. Only the original distinguished the builds. No other selected check caught the defect. The same loss recurred with the fields in reverse order. See the [exact prompt](../study/packets/edit-t02.txt), [response](../study/submissions/codex-edit-t02.txt), [replays](../study/replay/t02.json) and [upstream correction](https://github.com/angus-c/just/commit/06e0e7d5a0edf37bf6fa2d3d77c7849a5b880803). The production library is real. The room and its risk rating are examples.

## What the comparison can establish

Three curators chose 18 previously unused public projects. Each contributed one real historical correction. Four fresh readers independently translated masked rules into expected outputs. A separate source review [challenged the original sample](amendment-01.md) before enrollment. We replaced three choices and revised one word list. The original panel remains available for comparison.

Claude Opus 5.6 and Codex Astra 6.3 each edited all 18 starters, one project per session. The designated comparison used nine projects per model, assigned before anyone authored tests. A weighted optimizer searched 277 candidates per project. Both sides could replace up to three of eight tests, with no execution feedback. Conventional automation used a separately engineered reference function to supply expected strings. AI authors predicted their own. The groups shared test and edit limits. Compute and prior engineering effort differed.

The same worker ran on the direct parent and correction. Every input was observed on the affected version in three fresh processes, with different input orders, and on the repair. Of 3,054 inputs, 369 changed. Every repaired answer matched its independent rule. We counted each underlying defect once.

| Primary comparison | AI edits | Optimizer |
|---|---:|---:|
| Historical defects exposed | **14 / 18** | **11 / 18** |
| Fully correct suites exposing a defect | 14 / 18 | 11 / 18 |
| Actual replacements, maximum 54 | 52 | 28 |
| Correct expected strings | 144 / 144 | 144 / 144 |
| False failures on repairs | 0 | 0 |
| Higher-impact scenarios detected | 7 / 9 | 6 / 9 |

Ten defects were caught by both and three by neither. The four gains were [packaging](../study/cases/t01/history.md), [filesize.js](../study/cases/t10/history.md), [pluralize](../study/cases/t11/history.md) and [python-semver](../study/cases/t15/history.md). The lost reservation check mattered even though the higher-impact total rose. Both independent severity lists include it.

The net gain of three was **+16.7 percentage points**. The paired 95% percentile interval ran from **−5.6 to +38.9 points**. The exact two-sided McNemar p was **.375**, based on only five discordant projects. The registered rule required four net gains, p below .05, no higher-impact losses, no additional false failures and no decline in usable detections. Three of five criteria failed. Equality is unproven too. Only 18 deliberately selected projects from 14 repository owners were tested.

## The work after authoring

The assigned AI edits took **207.04 seconds** of client time. The optimizer took **0.53 seconds** after selecting the starter. We did not measure the work of writing the conventional rules. Those figures cannot tell us how many engineer hours either approach saved.

We shuffled 540 jobs and hid test authorship. A separate local model, Qwen3.8 27B, made one attempt per job. It reviewed and independently recalculated answers, then tackled two different migrations. Each task used the original tests. We also ran a conventional checker and migration script. Each cell below sums machine time for **18 projects** and shows accepted suites for review or fully faithful suites for changes.

| Machine task | On AI edits | On optimizer suites |
|---|---:|---:|
| Qwen direct review | 39.40 s · 0/18 | 39.54 s · 0/18 |
| Rule check on the same inputs | 0.719 ms · 18/18 | 0.612 ms · 18/18 |
| Qwen recomputes hidden expectations | 52.02 s · 0/18 | 51.12 s · 2/18 |
| Qwen reverses schema | 126.73 s · 0/18 | 125.39 s · 0/18 |
| Script reverses schema | 0.643 ms · 18/18 | 0.628 ms · 18/18 |
| Qwen applies a conditional output prefix | 121.74 s · 17/18 | 119.96 s · 15/18 |
| Script applies the prefix | 0.609 ms · 18/18 | 0.570 ms · 18/18 |

**Review.** Direct review flagged 84 correct AI rows and 91 correct optimizer rows. Across all seven sources, it rejected all 126 correct suites. In a separate calibration with a planted error per suite, it found 16 of 18 errors and flagged 66 correct rows too. Just one review isolated the error exactly. The 0.14-second difference in total review time between sources tells us little when both groups would require another review.

**Maintenance.** Reversing fields and options kept the behavior unchanged. The model preserved the revealing check for only 5 of 14 original AI detections and 5 of 11 conventional detections. Only two projects survived on both sides. Just one of four AI gains survived. With the prefix change, the model kept all 14 and 11 original detections. Even leaving the tests untouched kept 12 and 8. Counting detections alone would hide stale assertions.

**Limits.** The deterministic checks use a maintained reference rule. The script knows both changes exactly. We summed their per-job medians from 101 warmed runs. Model time includes a local request and generation. These tasks measure execution under specified rules. They do not estimate discovery of a requirement, human review time or real maintenance over months. [The full tables](downstream.md) include denominators, invalid jobs, timing pairs and raw examples.

## The alternatives that changed the interpretation

* **Add tests.** Appending the 52 proposed inputs to the original starters preserved all existing coverage and detected 15 bugs. A conventional extension detected 14 using the same number of tests on each project. Both used 196 checks. This planned diagnostic had no separate combined-suite timing. A gain of one is worth a further trial.
* **Increase the conventional budget.** Twelve checks per project found 15 bugs. Thirty-two found all 18. Microsoft PICT at eight found 11. Its full covers found all 18 with 499 checks. The cost of additional execution matters in any comparison with model assistance.
* **Draft from scratch.** When allowed to choose all eight tests, the assigned AI drafts detected 18. Claude and Codex each detected 17 separately and missed different projects. Of 8,000 balanced ways to recombine the same answers, 2,000 reach 18. The draft calls were batched, so they cannot establish project-level timing or an independent replication.
* **Take additions from drafts.** After disclosure we kept all starters and appended the first novel draft checks, matching the 196-test comparison. [The result was 16](proposals.md). A uniform draw from those very same draft pools averaged 13.95. The authors had never been asked to rank their checks. This is a reason to test prioritization on fresh cases.
* **Try to explain the win without invoking understanding.** A separate deterministic design based on the literal options alone found 14. A new reader given only the masked rules and options guessed one revealing input on nine projects. Unusual values, wording and public training exposure could have helped. Neither diagnostic proves the cause. They are [exploratory checks](challenges.md).

The stricter ten-project subset yielded 7 versus 6. The initial panel, with the superseded tasks, yielded 14 versus 12. All three comparisons lost the same reservation check. All 46 author calls returned. No reply was replaced. The coordinator could see the materials. Independent contexts and signed commitments cannot prove that a model had never seen a public fix.

## Decision and next experiment

Use existing deterministic checks when the rule is known. Evaluate additions alongside an equal number of conventional proposals. Track acceptance, false alarms and retained defects on fresh tasks. Keep the optimization target explicit. This study measures test authoring without implementation feedback. It does not establish an advantage for an agent adapting during execution.

For a human comparison, the [offline kit](../kit/README.md) allocates six authors, three reviewers and six maintainers to six fresh projects. It records voluntary consent, task times, workload, errors and missing attempts with no account or server. No participant was recruited for this study. Synthetic rehearsals are excluded. The proposed threshold for expanding a pilot is at least 20% fewer combined human minutes, equal or better detection, no higher-impact loss and no added false alarms.

The kit tests editing. A trial of additions needs a separate protocol and implementation. The time threshold is only a screen. [Simulated practice effects](../kit/README.md#check-what-practice-alone-could-do) produced a 21.3% apparent gain with no assistance benefit. Inspect decisions, surviving checks and order effects before expanding any pilot.

The [source inventory](../NOTICE.md), [full authoring tables](authoring.md), [machine results](downstream.md), [lead review and disagreements](resolution.md), [independent recount](../audit/README.md) and [evidence manifest](../locks/evidence.json) provide the underlying record. All historical cases here are retired from blind use.
