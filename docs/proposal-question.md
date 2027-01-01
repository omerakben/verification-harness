# Are draft tests useful when the starter stays?

**Exploratory question after disclosure · 1 January 2027.** All scores and the full trials are already public. Two reviewers disagreed about whether to prioritize suggestions from the edit task or candidates from fresh drafts. The drafts' 18/18 and the [edit additions' 15/18](addition.md) are known. This note fixes the diagnostic before computing it. Any answer here is descriptive and reuses the same projects.

Keep every check in the eight-row starter G. Take the existing submitted drafts and discard inputs already in G. Preserve the original expected strings. Do this for the designated D and each full author's results separately. Use the same method on the already published literal-relation heuristic as a further check. Every comparison uses **exactly the same number of additions to G on each project**.

* For one, two and three additional checks, take up to that many distinct novel inputs in submission order. The drafts were never asked for a priority ranking.
* Also compute the expected number of detected projects over uniformly chosen subsets of each draft's novel inputs without replacement. Equivalently, enumerate all subsets of the specified size. Report the bounds over possible orderings. Neither the best nor worst order is an implementable proposal policy.
* Compare to the same greedy weighted coverage extension of G as in [the earlier diagnostic](addition.md). Cap the conventional extension at the project's number of available proposals if necessary. Report the number of checks and false alarms. Count a defect once only if the delivered expectation is exact. Show which misses are recovered by the designated drafts and by conventional extension.
* Separately match the number of additions on each project to the actual designated edit proposals. Cap all three sources at the smallest available number. This directly compares two ways of sourcing additions and the deterministic extension.

Do not alter the original assignments or job ledger. No new authors, historical queries, significance tests, model calls or outcome-driven reranking. These are possible combinations of saved answers. The draft exercise generated up to eight proposals and the edit exercise up to three. Equal deployed test counts leave preparation, proposal review, maintenance and machine costs unresolved.
