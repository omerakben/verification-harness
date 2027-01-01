# Curator A · Python

Recorded 2027-01-01 15:01:21 UTC before executing any historical code.

## Selection

I read public file histories, diffs and selected source snippets. I chose this order subjectively for a range of ordinary string and data operations, preferring small changes with a directly affected parent and a nearby maintained regression example. This is a purposive search and ranking, not a sample of defects by frequency. The commit prefixes below specify the corrections to test in order. I will stop when six qualify. A replacement or extension requires a dated entry before its execution. I have no comparative results or test selections.

1. SethMMorton/natsort · 1bf68aaf44 · file name ordering during export, using a source format, a destination format and a second file's format.
2. astanin/python-tabulate · ae4624ca7f · separated text layout for two variable-length rows and a field separator.
3. python-semver/python-semver · 9ef41316db · advance a preview identifier using previous stage, counter and desired stage.
4. jquast/wcwidth · 030b4b53a6 · center a text label in a character grid with width and fill choices.
5. jmespath/jmespath.py · a89505ba7e · numeric selection on measurements with different decimal and exponent formats against a range of cutoffs.
6. jpvanhal/inflection · 9060778b40 · format a heading from a sequence of words or ordinals.
7. pypa/packaging · 69307a312b · filter a proposed build using its printed version, an operator and a target.
8. uiri/toml · 3a694e97a9 · write one property with a compound measurement label, unit and count.

## Eligibility

Use one cause and the same public interface across each pinned pair. Inspect both licenses and the exact changes. Require permissive licensing and ordinary inert inputs on offline Python 3.12 without third-party dependencies. For each candidate choose a small hand-computable domain of 3 or 4 meaningful fields of 4 to 6 values with 64 to 625 vectors and short deterministic string outputs. Recheck every vector on each build in fresh processes, with isolated and reordered input checks. Require a genuine wrong answer from the parent and between 1% and 20% changed outputs inclusive, with the change explained by the patch. Report the domain for subsequent independent verification. No test generation or expectation oracle belongs in this qualification step. Do not replace candidates based on expected detection performance.

## Preliminary source screen

I also looked at public histories or diffs for toolz, isodate, sortedcontainers and bidict. I favored ordinary returns over toolz errors, more recent examples than the date formatting items I saw in isodate, concrete repairs over the formatting history in the sorted list path and simpler data types than the equality cases in bidict. The inflection separator escaping change concerns special replacement syntax, so I chose its heading example. The scope excludes security, networking, personal or sensitive inputs and prior studies' projects. No historical build ran in this screen. No unsuccessful repository lookup was treated as evidence of ineligibility.

## Decisions after ranking

- 2027-01-01 15:03:20 UTC · Ranks 1 and 2 qualified as cases 01 and 02. Both are MIT, direct parent pairs with one changed production file. Local full-domain and order checks, singleton runs and matching license digests are in logs/qualification1.json and logs/qualification2.json. Observed changes were 16 of 150 and 20 of 120. No rejection or domain adjustment was required. The route card uses line breaks in returned strings. I judged a reordered list to be presentational and a truncated route to be data loss.

- 2027-01-01 15:05:08 UTC · Ranks 3 and 4 qualified as cases 03 and 04. Full-domain checks gave 8 of 96 and 12 of 100 changes. The two parent suites include tests expecting the prior result. I retained both because upstream explicitly identifies corrections of already intended behavior. The histories document the conflicts for separate sensitivity reporting. A03 follows the ordering guarantee, with a higher-impact ordering decision. A04 follows the compatibility tests and changes presentation. Both use the original option grids.

- 2027-01-01 15:06:08 UTC · Ranks 5 and 6 qualified as cases 05 and 06. Full grids gave 22 of 120 and 16 of 96 changes. The first silently reduces a count, the second changes typography. Both run with original option grids. A05 imports emit historical Python 3.12 SyntaxWarning messages on stderr on both versions, retained in the private run log. The unchanged worker emits JSON on stdout. A06 credits Claude in the upstream fix. All six retained corrections have merged upstream. Ranks 7 and 8 remain unexecuted reserves. There are no post-ranking rejections.

- 2027-01-01 15:07:46 UTC · Final local check. Four files per case, 682 total vectors and 94 changed outputs. All 108 batch and control processes and 36 additional singleton witness replays passed on Python 3.12.16. Historical archives were refetched and matched 12 recorded SHA-256 digests. All 52 distinct GitHub page links returned HTTP 200 and 39 line ranges matched the pinned source files. Case 02 isolates the first corrective commit in the merged PR. A later commit in that PR keeps the no-loss check and changes heading alignment and implementation. This distinction is recorded in its history. I did not run test selectors, upstream suites or independent oracle code. The next step belongs to independent contract readers. Local validation evidence and file digests are in logs/qualification-summary.json and logs/manifest.sha256.

## Pre-enrollment amendment

- 2027-01-01 15:11:32 UTC · The independent pre-enrollment audit excluded case 06 because it concerned requested feature support. All six original case directories and their evidence remain unchanged. Before any selection or subsequent historical execution I advance to rank 7, pypa/packaging 69307a312b. If this candidate fails I will continue to rank 8 after recording the reason. The stronger attribution check requires a correction of an established behavior with no new feature or policy choice. I favor existing tests consistent with the correction. For rank 7, the merged PR fixes two issues labeled bug. Issue 978 concerns the existing published arbitrary-equality rule in PEP 440. I will use the public single-specifier membership operation on a printed candidate and target edition with four modes of comparison, without constructing Version objects. I have seen historical patches and prior qualification counts, no test selections or comparisons. No historical code from rank 7 has run.

- 2027-01-01 15:12:34 UTC · Rank 7 qualified as case 07 on the first grid. The two pinned commits differ only in the specifiers module and its tests. The parent already tested string equality against labels with different component counts. I found no contrary prior test and the patch only adds regression cases. The new tests explicitly cover leading zeros in a component. All three fields affect results. The library changed 4 of 144 decisions. I judged silent inclusion or exclusion of an edition to have higher impact. Both pinned commits permit the BSD-2-Clause license option. Both archive digests matched fresh downloads. Eighteen batch and control processes plus six additional isolated witness processes passed with no warnings. Eleven citations resolved across ten pages, with all six source spans and the PEP anchor present. Evidence is in logs/qualification-summary7.json, logs/checked7.json, logs/qualification7.json and logs/replayed-witnesses-7.json. Rank 8 remains unused.
