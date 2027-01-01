# What the reviewers disagreed about

## Final challenge

**Decision by Oz.** Keep conventional tests as the default. Do not let a model delete a regression check, approve a suite or migrate assertions unattended on this evidence. Compare both sources of suggestions as additions on fresh projects. The frozen comparison and its failed decision rule stand.

Both recipients saw the same evidence in each of two rounds. They were asked to argue against their preferred answer. The leads also wrote the original tests. The findings below are judgments by the contributors. They cannot replace independent scoring or a new experiment.

| Question | Claude Opus 5.6 | Codex Astra 6.3 |
|---|---|---|
| Should AI replace existing checks? | No. The higher-impact loss is disqualifying. | No. Correct assertions can still discard the only revealing test. |
| Which alternative deserves attention? | Extend the conventional suite first. Try additions under limits. Keep drafts in research. | Initially favored a human pilot of additions taken from drafts. Each author separately found 17 of 18 when given all eight slots. |
| Can we automate approval or maintenance? | The planted-error score hides excessive flags. A known transformation favors a script. | Review failed on correct suites of every origin. Retaining a detection can hide an unfaithful edit. |
| What would put the recommendation at risk? | Stop a draft trial if it cannot beat the best deterministic extension at equal deployed test count on fresh cases. | Stop an arm if an accepted addition wrongly rejects a correct implementation. Compare surviving unique coverage at matched human effort. |

The [first comparison](authoring.md) alone could not decide whether a fresh draft was a useful *source* of additions. I recorded the [additional question](proposal-question.md) after disclosure. Two implementations compared saved answers. Under a matched budget of 196 checks, first-in-order draft suggestions reached 16, edit suggestions 15 and conventional extension 14. Uniform draft subsets averaged 13.95. See the [full diagnostic](proposals.md).

**Second round.** Claude emphasized that slot order might explain the extra detection. It also acknowledged that deterministic extension trailed the designated drafts at all three fixed budgets. Codex emphasized complementary discoveries. Both AI approaches added three cases that the conventional extension missed. The conventional extension alone added camelcase. Codex lowered its confidence in prioritizing drafts because their one extra detection over edits was natsort, which conventional extension also caught. Both leads ended in favor of keeping both proposal sources in research. Codex would still examine drafts first.

**Correction.** Claude's second reply called the 15 detections with one extra check “Codex edits.” The 15 came from Codex **drafts**. The 14 in that comparison came from the preassigned split of the two authors' drafts. There is no fixed one-addition edit arm in this diagnostic. I checked the slots and excluded that argument.

**Resolution.** Keep the stronger deterministic comparator and freeze who ranks proposals, how many can be submitted and how many can be accepted. Count only correct, distinct detections that survive review and maintenance. A fresh test should stop for an accepted wrong expectation that breaks a correct implementation. It must also show added coverage at equal check count before a larger effort study can be justified. The [human trial kit](../kit/README.md) measures editing. Its current allocation and code cannot substantiate a claim about additions.

Identical packet SHA-256 values for Claude and Codex were `846ac85018a2358b2ab83301a34019701e75320db131bba772d8eb28a790da6e` in round one and `a1bcaf441eae56cbbe361c463cbb8501a760d2cd58d7bf28446c8245af6123a6` in round two. The second packet summarized both earlier positions and the new data. These are internal review identifiers. No model vote changes the [protocol](protocol.md).

## Choices before authoring

| Concern | Resolution |
|---|---|
| Claude said shared expectations could turn a test-authoring study into input selection. Codex wanted one rule for the primary outcome. | Keep the common-rule selection score and add the authors' own exact assertions. Publish usable suites separately. The two scores agree here because all authored answers were correct. A wrong assertion can receive selection credit only. |
| Claude wanted a curve at equal compute. The optimizer has a prebuilt rule and models use remote infrastructure. | There is no reliable common compute measure or baseline development time. Match test count and edit opportunities, show actual replacements, compare conventional volume and publish elapsed components separately. Leave compute efficiency unresolved. |
| A source auditor recommended keeping the original 18 as a historical-change panel. | The question concerns bugs. Substitute three disputed examples before testing. Correct the ambiguous compound list and keep an [original-panel analysis](amendment-01.md) alongside the revised results. |
| A nine-project response could make primary outcomes dependent. | Use 36 isolated primary edit calls. Keep nine-project draft and reverse-order batches descriptive. The primary assignment is fixed. There is no statistical ranking of Claude and Codex. |
| Claude challenged a maintenance test based on renaming fields. | Take Claude's two independent transformations. Preserve fidelity to the submitted assertion even if it was wrong. Count that separately from correctness. Compare a deterministic transformation and no change. |
| The reviewer might simply agree with its input. | Use both direct inspection and a blinded recalculation. Keep deliberately wrong controls outside ordinary reviews. Count wrong-row identification separately from recovering a correct prediction. |
| Reordered fields might fail to remove cues. | Reversal leaves the words intact. A separate reader saw only anonymous contracts and selected one answer each. Its nine hits make prior knowledge or option cues an open concern. We have no audited training cutoff or genuinely unseen project sample. |

## Challenges after authoring

* **Detection versus assertion quality.** One reviewer objected to a deliberately wrong synthetic answer earning selection credit. We retained the two registered scores. A wrong expected answer never counts as a delivered detection. The [worked example](../examples/README.md) demonstrates the difference. Both the delivered and fully correct measures are public.
* **Fairness of appending.** The planned optimizer extension could re-add inputs removed from the starter. The AI proposals could not. We kept the planned result and reran the comparison excluding displaced inputs from both sources. This changes the optimizer's extension from 14 to 13. The corresponding AI result stays at 15. No separate review or maintenance timing is available for those unions.
* **Behavioral diversity.** Grids with many vectors may exercise few meaningful distinctions. The staff key uses a hidden symbol. Some format and rounding choices are conspicuous. [Specific examples and probes](challenges.md) limit what can be inferred from the scores.
* **Failure and provenance.** An uncaught exception can invalidate an entire batch. Fresh isolated suite runs reproduced 3,878 outputs. We checked Python import locations. Even so, ordinary subprocesses require trusted code. Hashes and public timestamps do not prove provider isolation.
* **Candidate count.** The auditor first assumed evenly spaced rotation offsets. A later inspection identified the actual hash rotation. The independent search evaluated 6,094 candidates and matched the 22 final designs and objective records. The historical records do not preserve each intermediate candidate. We withdrew the stronger candidate-by-candidate interpretation.
* **Audit integrity.** We made missing stored expectations and overlapping sessions fatal in the independent reconstruction. Its assertion-based scripts refuse optimized Python execution. We added checks for the exact eight ordinary assertions, the complete physical job set and an externally retained evidence digest. The independent recalculation references archived behavior. Separate source replays check those behaviors.
* **Retention.** A reviewer asked if the count might include unrelated detections. The locked scorer credits only an exactly retained original hit in its own slot. The paired report now asserts this relationship. Where a question asks whether checks were migrated faithfully, the report uses fidelity explicitly. On these eight-correct-input suites, faithful and fully correct migrations agree.
* **Time and reporting.** The supplemental summary no longer substitutes zeros for unavailable runtime counters. It reports coverage and is restricted to the registered allocation. The reader and PDF withhold incomplete totals. Calibration counts come from the ledger. The public viewer describes the three-edit limit only for the primary comparison and announces a short summary when the selected source changes.
* **Supplemental code.** The final reviewer flagged the hypothetical case of a short conventional extension. The diagnostic caps all sources at the available count and tests a shortened extension. Counts on this panel did not change. The viewer tests now check the exact anchor, close-button focus, first-column width on every group and keyboard scrolling from zero on every overflowing workload table. Tests distinguish display parity from separate evidence checks.

## Human pilot and public example

The pilot originally let hand authors keep every row by default. The two roles also had different stated objectives. Both now require a deliberate decision on each slot and share the same objective and constraints. Authors explicitly consent to onward sharing of their test strings. The coordinator must inspect and exclude identifying material before preparing downstream packets.

Rewording examples could bypass a weak freshness check. The kit now compares known grid behavior across reordered options. It cannot prove novelty. The coordinator still needs upstream evidence for six fresh projects. Simulations also exposed an apparent 33.3% time gain due entirely to a common practice curve. Revised schedules balanced this curve across 2,048 allocations. One person's change-specific learning can still show a spurious 21.3% gain. See the [practice checks](../kit/README.md#check-what-practice-alone-could-do).

The standalone demonstration can retain raw adapter output in a new private file. Draft authors have no starter and can select any eight unique legal inputs. Reuse of a starter input is prohibited only for replacements in edit and reversed modes.

## Review boundaries

These were separate model contexts working under one coordinator. Reviewers received bounded project material, with no provider account details, external execution or participant data. Code reviews were by inspection. The separately reported tests and replays were actual executions. The two roles advised on interpretation. The signed protocol controls the decision.
