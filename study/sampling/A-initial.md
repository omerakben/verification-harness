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
