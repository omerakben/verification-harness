# Verification Harness

Can an AI assistant improve eight regression tests when a conventional generator gets the same opportunity to edit them?

[Protocol](docs/protocol.md) · [Sampling](docs/sampling.md) · [Eligibility decisions](docs/amendment-01.md) · [Methods](docs/methods.md)

**Study 03 is running.** The public record now commits to all 18 historical cases, 3,054 allowed inputs, independent rules, conventional controls, author prompts and the review procedure. The [method lock](locks/methods.json) contains their hashes. Cases and answers stay private until the submissions are sealed. Commands that depend on the empirical data will be usable after disclosure.

## Try it now

Use a POSIX shell and Python 3.12 or later from the project root. No package installation, model or network access is needed for the synthetic example.

```sh
python3 -m verify demo
python3 -m verify demo --output-prompt
python3 -m unittest discover
```

The example shows the difference between selecting a revealing input, predicting the correct result and delivering eight usable checks. Run a small [Python](examples/keep.py) or [Node](examples/keep.cjs) adapter that keeps the starter unchanged.

```sh
python3 -m verify demo --adapter "$(command -v python3)" -I -S "$PWD/examples/keep.py"
python3 -m verify demo --adapter "$(command -v node)" "$PWD/examples/keep.cjs"
```

The interface reads a prompt on standard input and returns a JSON object keyed by task. It works with people, scripts and models. Run only trusted adapters. The fresh process and reduced environment do not isolate the filesystem. The [methods](docs/methods.md) specify validation and budgets.

This autonomous study measures machine time. A separate kit will support anonymous, timed human replication. The original software and documentation use the [MIT license](LICENSE). Historical projects retain their licenses.
