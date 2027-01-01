# Verification Harness

Can an AI assistant improve eight regression tests when a conventional generator gets the same opportunity to edit them?

[Protocol](docs/protocol.md) · [Sampling](docs/sampling.md) · [Eligibility decisions](docs/amendment-01.md) · [Methods](docs/methods.md)

**[Study 03 · First results](docs/authoring.md)**. AI edits detected 14 of 18 historical bugs. A conventional optimizer detected 11 with the same eight-test budget and three-edit cap. The AI edits lost one higher-impact detection and missed the registered decision rule. Drafting all eight tests from scratch is worth further study.

All 18 projects, 3,054 allowed inputs, controls, replies and historical replays are public. They are now retired from blind use. The [method lock](locks/methods.json) and [submission lock](locks/submissions.json) were published before the comparison. The machine review and maintenance trial is running.

## Try it now

Use a POSIX shell and Python 3.12 or later from the project root. No package installation, model or network access is needed for the synthetic example.

```sh
python3 -m verify demo
python3 -m verify demo --output-prompt
python3 -m verify list
python3 -m verify score
python3 -m analysis.diagnostics
python3 -m unittest discover
```

The example shows the difference between selecting a revealing input, predicting the correct result and delivering eight usable checks. Run a small [Python](examples/keep.py) or [Node](examples/keep.cjs) adapter that keeps the starter unchanged.

```sh
python3 -m verify demo --adapter "$(command -v python3)" -I -S "$PWD/examples/keep.py"
python3 -m verify demo --adapter "$(command -v node)" "$PWD/examples/keep.cjs"
```

The interface reads a prompt on standard input and returns a JSON object keyed by task. It works with people, scripts and models. Run only trusted adapters. The fresh process and reduced environment do not isolate the filesystem. The [methods](docs/methods.md) specify validation and budgets.

## Run the human pilot offline

Download the project and open [human-trial.html](human-trial.html) locally. Choose a [synthetic packet](examples/rehearsal) to try authoring, review or maintenance. The [coordinator guide](kit/README.md) covers fresh cases, consent, 15 randomized participants, collection and scoring. Do not use released cases for a new blind claim. No human data were collected here.

The original software and documentation use the [MIT license](LICENSE). Historical projects retain their licenses.
