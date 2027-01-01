# Independent authoring audit

The offline reconstruction covered all 46 responses, 23 packets, 18 enrolled cases, and four superseded cases. The raw pass finished on 1 January 2027 at 15:42:57 UTC. Its `independent.json` digest is `ef5d3b2349f46ff0e61de284f977dbaa23e52a3b74a612320b5a7adf7f36c2f2`. This public edition adds a temporary runner and normalizes formatting. Each new audit carries a fresh UTC timestamp.

## Findings

| Suite | Common detections | Delivered detections | Fully correct suites | Usable detections | False failures |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greedy G | 11 | 11 | 18 | 11 | 0 |
| Optimizer C | 11 | 11 | 18 | 11 | 0 |
| PICT at eight | 11 | 11 | 18 | 11 | 0 |
| Assigned edit A | 14 | 14 | 18 | 14 | 0 |
| Assigned draft D | 18 | 18 | 18 | 18 | 0 |
| Assigned reverse R | 14 | 14 | 18 | 14 | 0 |
| Claude edit | 16 | 16 | 18 | 16 | 0 |
| Codex edit | 14 | 14 | 18 | 14 | 0 |
| Claude draft | 17 | 17 | 18 | 17 | 0 |
| Codex draft | 17 | 17 | 18 | 17 | 0 |
| Claude reverse | 15 | 15 | 18 | 15 | 0 |
| Codex reverse | 13 | 13 | 18 | 13 | 0 |

The main comparison gained t01, t10, t11 and t15 and lost t02. The 13 ties comprised 10 joint detections and three joint misses. The gain was 16.67 percentage points, with an exact paired percentile interval from −5.56 to +38.89. The two-sided exact McNemar probability was .375. The predefined decision failed the net gain, exact test and high-impact requirements. Each severity list includes the lost t02. Net gains across the source-audited, stricter and credit-excluded sets were +2, +1 and +2. The initial panel gave 14 versus 12.

The following details matter when interpreting those totals.

- A and C had the same maximum of three edits each. They actually made 52 and 28 changes respectively. The starter and C detected identical projects, while the assigned edit and reverse pass also detected identical projects. In both assigned edit passes the sole starter hit on t02 was removed from slot eight.
- The preassigned draft group had no misses. Claude's only draft miss was t14, assigned to Codex. Codex's only draft miss was t03, assigned to Claude. The individual author passes therefore each scored 17 of 18.
- Appending 52 new rows to G gave 15 assistant and 14 greedy detections. Appending 50 novel rows to C gave the same counts. The matched random expectation for either base was 12.203. Neither append strategy added any false failures. These are descriptive combinations.
- The full PICT cover had 499 rows and caught 18. C caught 15, 16, 17 and 18 at 12, 16, 24 and 32 rows. At the 128-row limit, 11 domains exhausted before 128. Their extended rows are included in the aggregate result.
- The 46 receipt intervals do not overlap. The selected main sessions took 207.044 seconds in total. All response and request hashes agree with their receipts. One nonprimary Claude t09 edit reported a guess about CPython string centering.

## Scope and sequence

1. `design.py` and `recount.py` read the approved raw evidence, derive assignment, reconstruct suites, and use the canonical replay arrays. They check 227 of 271 method-lock entries within the assigned scope and every submission-lock entry. All three affected-build arrays match in canonical coordinates and the run-order digests agree with the prescribed permutations. The raw audit checks the full grid, witnesses and published expectations without executing historical code. All response rows in this panel pass strict validation. The script stops on unsupported malformed inputs.
2. The scores and scripts were hashed before reading `study/authoring.json` and `study/original.json`. Then `compare.py` matched 252 main and 20 superseded case scores, action counts, slot lists, totals and all reported statistics. It treats a missing per-case curve budget above the domain size as exhaustion, as specified in the methods.
3. For a separate optimizer audit, an initial experiment tried equally spaced rotation origins because the prose gives no numeric starting offsets. That exploratory assumption did not recover every locked C suite. The subsequent inspection of `verify/design.py` established the actual hash rotation. `optimizer.py` implements it independently with explicit feature sets and circular distance. It independently evaluated 6,094 candidates and matched all 22 final designs and objective records, including the G, C, P and extended sequences. No individual candidate history was recorded for comparison. The audit checks stored G, C and P expectations, and reconstructs full and extended expectations from the verified repair. The PICT binary was not run. Its supplied full arrays were checked for unique legal vectors and pair coverage.
4. All estimates rely on supplied replay and receipt evidence. They do not establish provider-level tool isolation, training novelty, signing chronology, human effort or causal generalization. No original worker, historical library, model session or project scoring module was run.

## Repeat safely

From the study root, use the following command for a fresh temporary audit.

```sh
python3 -I -B audit/rerun.py
```

The wrapper stages only `design.py`, `recount.py`, `compare.py` and `optimizer.py`. It accepts `--output NEW_DIRECTORY` to retain the fresh evidence. Use the wrapper to keep temporary files separate. The receipt checks apply to this released panel. Other response formats may need separate handling.

## Independent review and maintenance recount

A fresh context received the job specification, frozen source, independent suite table and synthetic examples. It reconstructed the schedule before seeing any machine replies, downstream results or summaries. The first implementation was sealed locally at 15:56:49 UTC with SHA-256 `1198e9b632aa91a27a776975aa429253a585b72c86a18c2398d2d4efeb840b08`. The public version adds style changes and enforces the closed panel's eight correct rows on every ordinary suite. Its input hashes match that first pass. Both versions derive the following for this panel.

| Input | Value |
|---|---|
| Reconstructed rows | `651eeb2fa0da3d63c896196cdac4901fda1a2c64a9d4be35fda670262ce3b43a` |
| Ordered 540 job tokens and request digests | `3ca257a0c6a22a90afd670903a2d42a425826c84c6ffb3fe4e4c9cba8e77b2ef` |

To reproduce the input-only check, choose a new output folder. No job receipts are opened.

```sh
python3 -I -B audit/rerun.py --output .local/author-audit
python3 -I -B audit/jobs.py --rows .local/author-audit/row-reconstruction.json --check-inputs
```

The independent recount agreed on all 540 jobs, including exact durations. The reconstruction prepared before reading these replies and its public edition produced the same report bytes. This checks a single collection. The independently generated `downstream.json` has SHA-256 `2f3e4cf33d07494ed93bcfc86407948d086abc9d4a8af15733c2eb79c2773209`.

```sh
ANCHOR=cde9fde9ac41e108a6b9752437123ce4a3c62fb65c19992353df9b02c76453f9
python3 -I -B audit/rerun.py --jobs --anchor "$ANCHOR" --output .local/review-audit
```

For another check, pass `--jobs --anchor "$ANCHOR"` to `audit/rerun.py`, using the published SHA-256 of `locks/evidence.json` from a trusted copy. Use a **different** fresh output folder. The wrapper verifies receipt bytes, replay hashes, the submission manifest and the published job ledger against that anchor. It hashes the independent report before opening the publisher's grades. It then compares all 540 ordered results field by field, including exact measured durations. Run the main `verify check` separately for complete manifest membership and the independent reference rules.

The standalone [job auditor](jobs.py) never imports the study harness. It separately reconstructs masked requests, faulty controls, response grades, exact slot identities, errors and timing totals. Its JSON includes the row numbers behind each count. It assumes the archived outputs as truth. A and D reuse their designated jobs. To count physical calls once, use the ordinary group and add the separate faulty starters only for review. Durations add machine time across calls. No-op is untimed.

A code reviewer identified concerns before we opened the results. The supplemental summary now counts missing timing and model statistics separately from measured zeros and only accepts the registered project root. The closed-panel auditor rejects incomplete or wrong ordinary inputs. The independent wrapper also checks reply bytes against the external manifest so a different raw answer cannot pass on scores alone. Lower-level functions retain support for synthetic malformed, missing and partially correct suites.
