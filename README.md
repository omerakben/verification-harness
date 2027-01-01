# Verification Harness

**Can an AI assistant improve a regression suite without losing what it already catches?** This open-source harness compares test selection, assertions, review and maintenance against conventional automation. It accepts saved answers or a local program in any language. Its default runs offline with Python 3.12+.

[Read the research brief](docs/brief.md) · [Four-page PDF](docs/brief.pdf) · [Download the project](https://github.com/omerakben/verification-harness/archive/refs/heads/main.zip) · [Reproduce the trial](docs/reproduce.md)

## Study 03 · Blind test authoring

We ran 18 historical functional bugs from 18 open-source projects. Each side started with the same eight checks per project and could replace up to three. The AI authors were Claude Opus 5.6 and Codex Astra 6.3, with nine designated projects each. Neither the authors nor the conventional optimizer saw execution feedback.

| Outcome | AI edits | Conventional optimizer |
|---|---:|---:|
| Historical bugs caught | **14 / 18** | **11 / 18** |
| Correct assertions | 144 / 144 | 144 / 144 |
| Qwen review · direct, all 18 suites | 39.40 s · 0 accepted | 39.54 s · 0 accepted |
| Qwen · exact schema migrations | 0 / 18 | 0 / 18 |
| Qwen · exact behavior migrations | 17 / 18 | 15 / 18 |

**Keep existing checks.** AI gained four detections and lost one higher-impact case. The net increase fell short of the [registered rule](docs/protocol.md), with exact paired p = .375. A separate local Qwen reviewer rejected all 36 correct suites above. A maintained rule accepted all 36. Given the transformations, a script applied all 252 migrations to the 126 ordinary suites exactly. Human minutes remain unmeasured. See [review quality, calibration and timings](docs/downstream.md) for the 540 masked jobs.

**What if we keep the starter?** With 196 checks each, [AI edit suggestions](docs/addition.md) caught 15 bugs and conventional additions caught 14. A later [draft-order comparison](docs/proposals.md) found 16, falling to an average of 13.95 when choosing equally many inputs uniformly from those drafts. These follow-ups reuse the same projects.

The [lost reservation check](study/cases/t02/history.md) had the right expectation. So did its replacement. Only the original exposed the fault. To inspect both sets of tests, download the project, unzip it and open [results.html](results.html) locally. The page works without a server. Try **Inspect the lost test** or change the conventional test budget.

## Run it

Use a POSIX shell at the repository root. There is no package installation step. The first command prints a synthetic author packet. The second checks a saved reply against the baseline. The third recounts the public study.

```sh
python3 -m examples.compare --demo
python3 -m examples.compare --demo --reply examples/reveal.json
python3 -m verify score
```

Try a trusted [Python](examples/keep.py) or [Node](examples/keep.cjs) process, or [bring a new project](examples/README.md). Adapters receive a masked prompt over standard input and return JSON. The small example uses invented data. The process wrapper does not isolate an untrusted program.

```sh
python3 -m examples.compare --demo --adapter "$(command -v python3)" -I -S "$PWD/examples/keep.py"
python3 -m examples.compare --demo --adapter "$(command -v node)" "$PWD/examples/keep.cjs"
```

## Verify the evidence

Use the published digest below or an independently retained copy. Both paths recompute scores from existing evidence without model calls or upstream downloads. The independent auditor uses its own implementation.

```sh
ANCHOR=cde9fde9ac41e108a6b9752437123ce4a3c62fb65c19992353df9b02c76453f9
python3 -m verify check --anchor "$ANCHOR"
python3 -I -B audit/rerun.py --jobs --anchor "$ANCHOR"
python3 -m unittest discover
```

For a fresh execution against pinned historical code, optional PICT regeneration and browser checks, use the [reproduction guide](docs/reproduce.md). The ordinary test run skips one optional test if the PICT executable is absent. The original files, submissions and grades are bound by [three manifests](locks). The [source inventory](NOTICE.md) links every correction and its license file.

## Run a human pilot offline

Open [human-trial.html](human-trial.html) locally and choose a [synthetic packet](examples/rehearsal) to rehearse. The [quick start](kit/START-HERE.md) and [coordinator guide](kit/README.md) cover six fresh cases, 15 randomized participants, consent, timing, collection and independent scoring. Human results will require a new trial. Never use these published projects for a new blind claim.

## Research record

| Question | Evidence |
|---|---|
| How were projects chosen? | [Sampling](docs/sampling.md) · [Eligibility rulings](docs/amendment-01.md) · [Methods](docs/methods.md) |
| Which bugs were found? | [Primary results](docs/authoring.md) · [Preserving starters](docs/addition.md) · [Alternative explanations](docs/challenges.md) |
| Did tests survive edits? | [Paired questions](docs/downstream-questions.md) · [Machine results](docs/downstream.md) |
| Who challenged the result? | [Design debate](docs/method-review.md) · [Resolutions](docs/resolution.md) · [Independent audit](audit/README.md) |
| Where are the raw materials? | [Prompts](study/packets) · [Replies](study/submissions) · [Historical outputs](study/replay) · [Raw jobs](study/jobs.jsonl) · [Scores](study/review.json) |

[Contributing](CONTRIBUTING.md) · [Browser quality log](docs/modern-web-guidance-results.md) · [MIT license](LICENSE)
