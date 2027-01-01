# Curator C · ordered candidate pool

Recorded 2027-01-01T15:00:39Z before running any historical behavior.

I screened public GitHub commit titles and inspected selected diffs before ranking. I ranked these candidates by judgment, favoring distinct operations, short examples a reader can calculate, a clear single change and likely dependency-free Node execution. The order is purposive. I gave recent corrections with adjacent static tests priority where practical. This is neither a random sample nor a census of the projects screened. I excluded earlier study projects, including the node-csv family. I saw no selectors, authored tests, trial results or other curators’ work.

Use the listed correction and its direct first parent. For commits that change several behaviors, exercise only the named one. Test each candidate in order and keep the first six that qualify. A candidate needs pinned public archives, a permissive license in each, an ordinary inert operation, a common adapter with no installed dependencies and a precise anonymous contract. Require 3–4 meaningful fields of 4–6 strings each, 64–625 combinations, a repeatable short string for every input and 1 to 20 percent changed cells from the named correction. Confirm all fields affect repaired output. Never inspect comparative performance or choose by any selector. Log exclusions and any necessary extensions below before trying alternatives.

1. npm/node-semver · 9c8692ae05416e9dbe88d95ffe2b80e6964550fe · acceptance of preview releases by partially specified tilde ranges.
2. simple-statistics/simple-statistics · f364089afeb65774b72f0a7c303f6407d0f90d4d · selecting a minimum within a bounded prefix.
3. avoidwork/filesize.js · 924e20da2bb14b3f232d9690c3225e07bd6ed70a · display rounding of scaled data sizes at a decimal half.
4. felixge/node-dateformat · e45d4027533d6be68b0a20cecaaaf6825216fac3 · short year in a UTC date label.
5. unjs/pathe · 14928279dca5ff27287086256c361378fc12e429 · parent folder name when separators trail a path.
6. npm/ini · 858cc82dff7eac9ff9a56181132d66d0e09a803c · reading repeated unbracketed names as an array.
7. d3/d3-format · 17585db96d3196171d4e26a1f4ea3c648592ad20 · unit suffix in the width of a scaled label.
8. sindresorhus/pretty-bytes · 059c979e92cd24fa5836ef8eb8a07006700ab53a · promoting a rounded value to the next data unit.
9. nodeca/js-yaml · 6d8adb41c1a8c4a45cb8597ffb149b8842b3a26b · preserving a scalar type when forcing quotation of text.
10. d3/d3-dsv · 525627a551914aa04c6cef6b456e75a031af7613 · output when tabular rows have fewer cells than headings.

## Qualification log

- Ranks 1 through 4 qualified in order as C01 through C04. Each pair has a direct parent, the published fix and no intervening commits. The workers repeated all rows in both orders, mixed duplicates and a singleton witness on each build. The changed counts were 4/216, 85/500, 4/120 and 64/480 respectively. The products span only the fictional domains.
- Rank 5 (unjs/pathe) was excluded before execution. Both pinned source trees import the external package zeptomatch from src/_path.ts, which also imports an extensionless TypeScript module. The published library directory is absent from those source archives. The public npm registry listed 2.0.3 from 11 February 2025 as latest, predating the 4 July 2026 correction, so no self-contained release pair was available. I did not install, bundle, stub or modify dependencies. Proceed to ranks 6 and 7.
- Ranks 6 and 7 qualified in order as C05 and C06, with 40/256 and 56/384 changed combinations. Both compare the correction with its sole direct parent. All six workers use the same source entry point for each pair. No release substitution was needed. Ranks 8 to 10 were reserves and were never run.
- Each selected project has a separate repository. Two are independently maintained packages under the npm organization. The standalone d3-format package is distinct from the excluded d3-path package. I used only the Node formatting library on synthetic numbers.
- Subjective domain choices include the specific edition groups, count ranges, byte values, eras, drawer names and label widths. These represent small fictional challenges and imply no real-world rates. I separated outcome-changing inventory, count and acceptance decisions from visual-only labels. I inspected the cited upstream regression cases without running upstream test suites. Independent rule derivation and selection belong to later roles.

## 2027-01-01T15:13:08Z · Pre-enrollment eligibility amendment

Before test authoring or comparative outcomes, the coordinator’s audit excluded C06 (rank 7, d3-format). Upstream described the width change as a side effect and a parent assertion explicitly expected the earlier behavior. Keep the original folder and all earlier evidence, and use the next qualifying reserve in the frozen order, starting at rank 8. Require an intentional correction to existing behavior, with no reliance on an incidental change, policy choice or new feature. Look for contrary earlier assertions. Apply the original domain requirements. The replacement will retain its pool number. No new historical behavior has yet been run under this amendment.
2027-01-01T15:14:11Z · Rank 8 qualification completed.

Rank 8 (sindresorhus/pretty-bytes) qualified as C08 on the original parent and fix. The issue report, correction title and release notes explicitly identify the same unit transition. The parent tests contained no contrary assertion, and the correction added 92 test lines without deleting any. I chose binary memory blocks with synthetic free-byte counts. Three of 100 combinations changed only the scale of the rounded label. Ranks 9 and 10 were left unused. The excluded C06 and the initial qualification record remain available separately.
