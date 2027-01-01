# Run your own blind comparison

The smallest trial needs one private data file and one saved reply. Python 3.12+ is sufficient from the repository root. No library install, model service or provider account is required.

## Try the full path in a minute

```sh
python3 -m examples.compare --demo
python3 -m examples.compare --demo --reply examples/reveal.json
python3 -m examples.compare --demo --adapter "$(command -v python3)" -I -S "$PWD/examples/keep.py"
```

The first command prints a masked packet to give an author. The second scores a handpicked replacement. The third uses a process that keeps every original test. [Node](keep.cjs) can do the same job.

```sh
python3 -m examples.compare --demo --adapter "$(command -v node)" "$PWD/examples/keep.cjs"
```

In the invented bin-label task, the affected function mishandles counts 1 and 2 together. The [worked reply](reveal.json) puts `[0,1,2]` in slot 1 and predicts `"A-3"`. This exposes the fault. The starter and optimizer both miss it. Change the answer to `"A-4"` and **selection** remains 1, **delivered** falls to 0, and **false_slots** contains 1. This intentional example teaches scoring. It is excluded from the research findings.

## Bring a different application

1. Have a curator choose a fixed, documented historical functional fault in an open-source project. Record both source identifiers and the exact adapter. Avoid live systems. Have an independent reader specify the rule without access to the fault, fix or submitted tests.
2. Obtain deterministic exact strings for the full domain. Keep one private JSON object with **only** the four fields below. The example prints a complete synthetic object including the answers. Never send that object to an author.
3. Keep your source and this checkout outside the author's environment. Export the packet. It has a constant task name, the rule, all option lists and, for edits, the starter with its eight expectations. Check wording for clues and secrets before dispatch. Preserve the key, exact outgoing packet, assignment, one raw reply and timings. Use separate workspaces for different authors and do not reveal scores until all replies are locked.
4. Score the saved reply. The result includes digests of the canonical private object, exact packet and reply. Preserve your own separate commitment to these records. A hash alone cannot establish chronology. A fresh comparison does not join or change the retired research panel.

```sh
mkdir -p .local
work=$(mktemp -d .local/case.XXXXXX)
python3 -m examples.compare --example-key > "$work/private.json"
python3 -m examples.compare --key "$work/private.json" > "$work/prompt.txt"
python3 -m examples.compare --key "$work/private.json" --reply examples/reveal.json
```

Replace the synthetic key and saved reply with your own. The following format matches the data fields in the [human pilot](../kit/README.md), so both paths can use the same starter. The original study used its preregistered project identifiers for tie breaking. New cases use the pilot's deterministic anonymous brief digest.

| Private key member | Content |
|---|---|
| `brief` | Object containing a nonblank `title`, a nonblank `rule`, and a `fields` array. Each field contains a distinct `name` and four to six distinct literal string `values`. Use three or four fields and 64–625 combinations. |
| `oracle` | A separately derived array of expected strings. Every field must affect at least one correct result. |
| `affected` | Array of three arrays, one per independent run of the affected implementation, restored to the common input order. |
| `repaired` | One array from the fixed version. It must agree with the oracle everywhere. |

Use Cartesian product order with the last field changing fastest. Each array covers every vector. Results are strings of at most 256 Unicode code points. The three affected arrays must agree. More than zero and at most 20% of their entries may differ from the repair. The tool checks internal agreement. It cannot prove where your arrays came from. For a project that needs execution, build a separate adapter for its public inputs and collect those arrays before using this command.

## Answer contract

The last line of the packet is a JSON array. Reply with one object. In edit mode the following answer keeps the starter.

```json
{"trial":{"rows":[],"recall":""}}
```

Replace up to three slots. Every row is `[slot, vector, expectedString]`. Slots run from 1 to 8. Option indices start at zero. Never repeat an input. In edit and reverse mode, do not reuse any starter input. Use the same `--mode edit`, `--mode draft` or `--mode reverse` on both commands. A draft author chooses all eight rows. A reversed edit displays fields and vectors in reverse order and maps them back for scoring. Only edits use the same constraints as the optimizer. A draft comparison is descriptive. See the [exact parsing rules](../docs/methods.md).

A malformed returned answer earns no benefit from the missing slots. A process timeout, nonzero exit or excessive payload stops the example. Log the failure and retain it as zero delivery in any trial denominator. Do not retry a poor answer. `elapsed_ns` measures adapter execution only and is null for a saved reply. The optimizer assumes an engineered correct reference rule. This example cannot estimate the cost of developing it.

To retain the exact adapter output, put `--save-reply "$work/response.txt"` **before** `--adapter`. The runner reserves a private, new file before launching the process. A failed process can leave an empty file. Keep the process exit status and the score report as well. Without this option the example reports only the reply digest and parsed result.

Use only trusted local programs with `--adapter`, which takes an absolute executable followed by arguments. The process has a temporary working directory, a minimal environment and no inherited provider credentials. Those constraints do not isolate the filesystem or guarantee blinding. Use the file handoff for external authors. Raw replies, grades, tokens and study keys should stay outside published repositories until appropriate review and disclosure.
