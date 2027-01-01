# Design and implementation review

The coordinator received the following challenges in separate sessions. Decisions here predate all test-author submissions.

| Question | Decision and reason |
|---|---|
| Would a shared expectation function hide mistakes? | Claude identified this risk. Codex recommended retaining a common selection outcome. Report both that outcome and acceptance on the authors’ exact strings. Keep the registered decision for selection. A claim about practically better suites requires a strict gain in usable detections as well. |
| Is the comparator weak? | Use the same starter and edit budget for both, give automation a weighted search and add an external pairwise generator, matched random changes and a volume curve. Report actual elapsed time. Computation, training and historical engineering are unequal. |
| Does a batch count as independent experiments? | Codex objected to putting nine primary projects into one reply. All 36 ordinary edits now use separate sessions. Draft, order and superseded comparisons remain descriptive and share batch contexts. |
| Are all historical changes defects? | The source auditor favored retaining an explicitly labeled behavior-change panel. I preserved it as a separate analysis and replaced three disputed choices before authoring. I also corrected one ambiguous noun list. See the [dated decision](amendment-01.md). |
| Can review look artificially accurate? | Empty suites cannot count as correct reviews. Show missing work and incomplete suites. Show actual prediction accuracy in addition to disagreement-based detection. Display field labels to human and machine reviewers. |
| Is the evidence independently checkable? | Bind public archive URLs to the repository and exact revisions. Cross-check parents in upstream records and in a separate source audit. Specify the complete membership of each chained lock and support an externally supplied digest. Keep a standalone authoring recount independent of local model statistics. |
| How should failures count? | Validate response types and provider token bounds before analysis. Match random comparisons on valid edit and lost-slot counts. A process failure never earns credit. Do not retry returned content. |
| Can time answer the cost question? | Both leads rejected a human productivity interpretation. The local model and code timers measure separate machine operations. Human time remains unobserved. |
| Is a field rename a sufficient maintenance test? | Claude specified two distinct changes. Grade the identity of a test independently from its correctness. A migrated false expectation can be faithful and still wrong. The codemod assumes an engineer supplied the rule. |

The reviews supplied design advice and counterexamples. The implementation reviewer received the targeted code and test diff without the historical inputs. All source and execution checks are separate from that review.
