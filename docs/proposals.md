# What if drafts supply the additions?

**Exploratory, after disclosure.** In the assigned split, keeping all original tests and taking the first few new draft inputs found 16 bugs. The same number of suggestions from edits found 15. Extending coverage deterministically found 14. But the draft authors were never asked to put their best checks first. If we draw the same number uniformly from their draft inputs, the expected count falls to **13.95**.

[The question and rules](https://github.com/omerakben/verification-harness/blob/d36bc5f7939c2acaf8d9da0a2e57689bdd951e03/docs/proposal-question.md) were published after all primary results, before computing these combinations. The split and replies are unchanged. We reused previously scored test inputs. This is a way to choose a future experiment. It supplies no new blind observations.

## Same number of additions per project

The eight starter checks on each of 18 projects detected 11 bugs. We kept those 144 checks. We added three tests per project except on t12 and t17 where the assigned editor supplied two. Both exceptions already had a starter detection. Every source supplied enough novel inputs to match this budget.

| Source of the 52 additions | Checks in total | Bugs detected | Recovered starter misses | False failures |
|---|---:|---:|---|---:|
| First new rows in assigned drafts | 196 | 16 | packaging, natsort, filesize.js, pluralize, python-semver | 0 |
| Assigned edit suggestions | 196 | 15 | packaging, filesize.js, pluralize, python-semver | 0 |
| Weighted greedy extension | 196 | 14 | camelcase, natsort, pluralize | 0 |

The only difference between the draft and edit groups was [natsort](../study/cases/t07/history.md). Greedy extension also found it. Conventional extension alone added [camelcase](../study/cases/t03/history.md). The three cases that both AI sources added and greedy missed were [packaging](../study/cases/t01/history.md), [filesize.js](../study/cases/t10/history.md) and [python-semver](../study/cases/t15/history.md). Replacing the conventional proposals wholesale would discard useful coverage.

## How many candidates did it take?

Each cell gives detections with the first eligible rows in slot order, followed in parentheses by the mean over uniformly selected subsets of the same size. Ranges show the smallest and largest possible totals across choices of order for each budget. The conventional algorithm has one fixed sequence. All sources had at least three novel inputs in every project. No comparison produced a false failure.

| Source | One extra · 162 checks | Two extra · 180 checks | Three extra · 198 checks | Range at each budget |
|---|---:|---:|---:|---:|
| Assigned draft | 14 (12.02) | 16 (13.00) | 16 (13.95) | 11–18 |
| All Claude drafts | 13 (11.89) | 15 (12.75) | 15 (13.57) | 11–17 |
| All Codex drafts | 15 (11.99) | 15 (12.92) | 15 (13.81) | 11–17 |
| [Literal relationships](challenges.md) | 13 (11.70) | 15 (12.35) | 15 (12.95) | 11–15 |
| Weighted greedy extension | 11 | 13 | 14 | Fixed |

The first new row in each assigned draft rescued natsort, pluralize and python-semver. The second rows added packaging and filesize.js. The third rows contributed no further detection. Conventional extension gained nothing with one extra check, then rescued natsort and pluralize with two and camelcase with three. The literal design matched each individual model's total at two and three additions. It is a separate, model-designed deterministic diagnostic developed after the main comparison.

## Reproduce the numbers

Run `python3 -m analysis.proposals` from the repository root. The JSON includes the novel rows, selected slot numbers, project-level detections, subset counts, errors and summaries. Every submitted draft was in ascending slot order. We removed exact starter inputs and retained the submitted expectations. For each project, count the subsets that detect a bug and divide by the number of eligible subsets. Sum those probabilities across projects. For the 52-addition comparison this gives 781/56. The best- and worst-case orders require knowing the answers in advance.

An independent calculation used the earlier reconstructed suites and set-based conventional design. The two implementations agreed on all 486 source-by-project results, including selected slot lists, and per-project counts across 6,736 subset evaluations. These computations share data and many tests. They do not increase the study's sample size.

The draft authors generated eight checks and the editors could suggest at most three. Matching the final number of assertions cannot match proposal preparation, review or selection effort. The combined suites received no downstream timings. A fresh comparison should freeze a selection rule before unblinding and measure survival under review and maintenance. The [existing human pilot](../kit/README.md) tests editing. Adding an extra condition would require a separate design.
