# Reproduce Study 03

The repository has three verification paths. The default uses archived evidence. An independent implementation can rebuild the comparison without importing the study harness. An optional third path downloads pinned public source and executes the historical projects. None of these paths generates new model answers.

Use a POSIX shell at the repository root. Python 3.12 or newer is required. The research code runs from the checkout with the standard library. No package installation, provider key or model is needed for the default checks. Inspect the code before running it. If you use a Python manager, substitute your chosen interpreter for `python3`.

## 1. Recount the signed evidence offline

Use the SHA-256 of [the final manifest](../locks/evidence.json) from an independently trusted copy. The digest printed here is a convenient reference within this edition. Comparing two files from the same untrusted download can detect accidental damage but cannot authenticate that download.

```sh
ANCHOR=cde9fde9ac41e108a6b9752437123ce4a3c62fb65c19992353df9b02c76453f9
python3 -m verify check --anchor "$ANCHOR"
python3 -m verify list
python3 -m verify score
python3 -m unittest discover
```

The check verifies exact membership of the three locks, source commitments and parent records, rebuilds the authoring scores including the original panel, reconstructs the masked schedule and checks every job. It runs the project's own rule code. It does not execute upstream applications. The expected primary result is 14 against 11 with four gains and one loss. No claim about people should have a numerical time. The test suite skips one optional executable test unless `VH_TEST_PICT` is supplied.

### Trace one missed detection

```sh
python3 -m verify author --code t02 | cmp - study/packets/edit-t02.txt
python3 -m verify author --code t02 --reply study/submissions/codex-edit-t02.txt
```

Look under `retired_case_scores`. Both conventional suites detect the reservation issue with slot eight. The candidate gives all eight correct results without exposing this issue. The JSON reply was already locked before comparison. For an unfamiliar application, try the [separate, data-only case example](../examples/README.md). Never use published answers for a new blind performance claim.

### Regenerate the reported analyses

```sh
python3 -m analysis.diagnostics
python3 -m analysis.challenges
python3 -m analysis.proposals
python3 -m analysis.downstream
python3 -m analysis.paired
python3 -m analysis.explorer | cmp - results.html
```

Each of the first five commands writes JSON to standard output. The viewer is rebuilt entirely from this checkout. Changing the source templates changes its bytes. Its fixed editorial text describes this particular study.

| Output | Contents |
|---|---|
| [Authoring](../study/authoring.json) | Each project's coverage curve, edit counts, hit slots, false slots, summary and decision |
| [Original panel](../study/original.json) | Initial tasks retained for sensitivity checks |
| [Raw jobs](../study/jobs.jsonl) | One line per job, with masked request digest, replies, start and end, loading and execution statistics |
| [Job ledger](../study/review.json) | The decoded scores in the same order, with a token and physical suite identity |
| `analysis.diagnostics` | Append-only comparisons, exclusions, ownership sensitivity, author timing and matched random models |
| `analysis.challenges` | All balanced allocations, reader probe, relation heuristic and uniform draws |
| `analysis.proposals` | Post-disclosure reuse of draft and edit inputs at matched extension budgets |
| `analysis.downstream` | Per-source, designated and pooled counts, time summaries and measurement coverage |
| `analysis.paired` | Complete time pairs, duplicate-content checks, preserved causes and conjunctions |

## 2. Independent reconstruction

```sh
python3 -I -B audit/rerun.py --jobs --anchor "$ANCHOR"
```

To save the slot-level evidence, add `--output .local/recount-01` with a fresh directory name. The [independent auditor](../audit/README.md) checks 252 enrolled and 20 superseded score records. It evaluates 6,094 optimizer candidates and compares 22 final designs and objectives. It reconstructs the 540 jobs from raw replies before comparing their grades. Its truth source is the recorded full-domain replay. It does not call a provider, rerun the upstream projects or import `verify`.

The checks complement each other. A score match by itself says nothing about training data, access to clues, undisclosed external calls or the representativeness of cases.

## 3. Optional historical execution

This section needs network for the archive download and a local Node.js executable for the JavaScript workers. Inspect the pinned inputs, licenses and worker sources first. Use a disposable environment without private data and disable network for the execution steps. The process wrapper uses a minimal environment, temporary working directory, timeouts and output bounds. Its additional macOS restraints are best effort. A subprocess is not a portable security boundary.

```sh
python3 -m verify fetch
python3 -m verify fetch --original
python3 -m verify witness t02
python3 -m verify replay
python3 -m verify replay --original
python3 -m analysis.isolated | cmp - analysis/checks/isolated.json
```

Only `fetch` requests archives. It caches each by SHA-256 under `.cache`. The replay checks the license digests and complete output arrays from fresh processes. The supplemental isolated check runs eight suites per enrolled project in their own row order and checks Python import locations. To save new observations separately use `--output` with a fresh directory for each replay. Do not replace a stored digest if a host changes its archive bytes. Verify the source separately and record any deviation before using alternative bytes.

The collection used Python 3.12.16 and Node.js 26.15.1 on Apple silicon. A cross-check with Python 3.15.2 and Node.js 24.22.2 reproduced all 22 historical grids and the separate suite-level results. These are checks on the same host.

### Optional PICT regeneration

We used [Microsoft PICT revision 77dfe51](https://github.com/microsoft/pict/tree/77dfe5117b8191330f842a21ce8512ed53dde948), a Release build with CMake 4.5.2. The upstream source archive used here had SHA-256 `117a2d084898303df24f442ccf4329f93160f01fe766ad1b2c093d50c97f6f3c`. The two upstream tests passed. The program and its source are external to the checkout. Follow the build instructions for that pinned revision on a trusted host. Point `VH_TEST_PICT` to the absolute path of the built binary.

```sh
python3 -m verify pict "$VH_TEST_PICT"
VH_TEST_PICT="$VH_TEST_PICT" python3 -m unittest discover
```

The first command compares the full designs for 18 projects. Pair coverage of archived designs is also checked without an executable. Different compiler or platform behavior can change the generated order.

## Other optional checks

The offline human trial [coordinator guide](../kit/README.md) includes a fully synthetic rehearsal. To exercise the browser checks, use an environment that already has Python Playwright with Chromium, Firefox and WebKit. We used Playwright 1.66.1. The print tool additionally uses pypdf 7.4.2. A new printout may differ in fonts, creation date and PDF bytes.

```sh
for engine in chromium firefox webkit
do
  python3 tools/check_results.py "$engine"
  python3 tools/check_participant.py "$(command -v python3)" "$engine"
  python3 tools/check_session.py "$(command -v python3)" "$engine"
done
mkdir -p .local
python3 -m analysis.printable | python3 tools/print_brief.py .local/reprint.pdf
```

`verify rerun-jobs NEW_DIRECTORY` is a separate, deliberate local-inference command. It requires the pinned model and runtime already present on loopback, creates a fresh run and can take substantial machine time. Reconstructed receipts provide a reproducible score. Newly generated replies and durations are not expected to be identical. Cloud author sessions are never automatically dispatched by this checkout.
