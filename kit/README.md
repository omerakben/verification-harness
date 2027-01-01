# Offline human pilot

Use the [participant page](../human-trial.html) with **one assigned JSON packet**. Everything else in this guide is for the coordinator. Run commands from the repository root with Python 3.12 or newer. The coordinator uses the standard library and local `verify` modules. No model, build, server or installation is needed during the pilot.

## Rehearse first

Visitors may [try a sample packet](../examples/rehearsal). For a live session, give each person only the [participant instructions](PARTICIPANT.md), the local page, your consent and data-handling information and one fresh packet. Keep the repository and rehearsal exercises away from participants. They include the calibration task.

Choose a new folder. These six invented exercises use simulated proposals, outcomes, responses and clocks. They cannot establish a human effect.

```sh
work=.local/kit-engine/demo
python3 -m kit init "$work" --rehearsal --seed 23
python3 -m kit simulate "$work" authors
python3 -m kit prepare "$work"
python3 -m kit simulate "$work" downstream
python3 -m kit score "$work"
python3 -m kit score "$work"
```

The last two commands should print identical score digests. Inspect `$work/report.json` for six project pairs, 66 primary jobs and three separate calibration jobs. To try the page offline, open a packet after `init` or `prepare`, complete it and place the export in its return folder **before** running the corresponding simulation. Simulation fills only absent returns. It is disabled for actual pilots.

## Freeze six new projects

Apply the [eligibility and case rules](../docs/protocol.md) to six distinct, previously undisclosed projects. Keep the original sampling order, exclusions, upstream evidence, independent rule checks, severity rationale, AI configuration and provider receipts in a private study record. Freeze the cutoff, participant criteria, assistant and prompts before enrollment. Prior study cases, published solutions, practice and rehearsal cases are ineligible for a new blind claim. The coordinator must check provenance and remove clues from every brief. A freshness declaration cannot prove novelty.

The coordinator checks for duplicated behaviors and blocks the examples and [22 retired grids](retired.json), including the superseded tasks. It compares exact literal input tuples and expected strings, ignoring wording, field names and option order. A rearranged domain, changed encoding or different set of options can evade this check. Verify the actual projects independently.

Prepare a UTF-8 JSON file with exactly `version` (integer 1), `fresh` (true) and `cases` (an array of six objects). Each case has the following seven keys.

| Key | Required value |
| --- | --- |
| `project` | Nonblank private project code, at most 128 characters, unique ignoring surrounding whitespace and case |
| `impact` | `high` or `standard`, chosen before scoring |
| `brief` | Only `title`, `rule` and `fields`. Each field has only `name` and an ordered array of distinct literal string `values` |
| `oracle` | Independently derived exact string for every input |
| `affected` | Three separate full arrays from fresh affected runs, restored to the common input order |
| `repaired` | Full repaired output array, equal to the oracle everywhere |
| `suggestions` | Zero to three frozen AI replacements in the row format below. An empty array means the provider explicitly proposed keeping G |

Use nonblank titles up to 160 characters and nonblank rules up to 3,000. Use three or four fields with unique nonblank names up to 64 characters. Each field has four to six options up to 128 characters, including empty strings where appropriate. The domain must have 64–625 combinations.

All result arrays use Cartesian product order with the last field varying fastest. For example, `[0,0,0]` precedes `[0,0,1]`. Each result is at most 256 Unicode code points. Every field must affect the oracle. The affected runs must agree exactly and differ from the oracle on more than zero and at most 20% of inputs.

To obtain proposals, create a private JSON object containing only a case's `brief` and `oracle`. Run `python3 -m kit starter one-case.json > public-starter.json`. Only the resulting anonymous brief and G rows may go to the isolated suggestion writer. Require one attempt, no execution feedback and the same edit rules as human authors. Freeze the returned replacements verbatim, including any wrong expectations. An absent or malformed provider response is a preparation failure. Record it separately. Never turn it into an empty offer.

The kit uses the [study coverage algorithms](../docs/methods.md) with a tie-break code derived solely from the masked brief. It recomputes the common starter G and conventional optimizer C before distribution. Both use oracle expectations. C has the same three-edit cap and may retain G. It is a machine benchmark with unmeasured rule-engineering effort.

## Run the study

Recruit 15 independent adults with test-writing experience and no previous exposure to these tasks, solutions or assignments. Exclude case contributors and keep each person in one role. Obtain voluntary consent and verify eligibility and synthetic practice before timed work. Do not collect names or contact details in the kit. Decide how to handle withdrawals and protect raw records before recruitment.

1. Run `python3 -m kit init WORK --cases private-cases.json` with a new private, unsynced folder. Save the printed allocation digest independently. A real run gets a fresh random seed. Keep the entire folder outside version control.
2. Give each author the local page and one unused file from `WORK/authors/`. Within each role, allocate packets in filename order to participants in enrollment order, without choosing by content. Distribute copies individually. Keep the key, repository, other packets and raw returns away from participants.
3. Collect six author exports unchanged in `WORK/returns/authors/`. Run `python3 -m kit prepare WORK` and preserve the printed digest. This freezes the submitted suites, then emits separate files in `WORK/reviewers/` and `WORK/maintainers/`.
4. Issue those files to nine different participants. Collect exports in `WORK/returns/reviewers/` and `WORK/returns/maintainers/`. Run `python3 -m kit score WORK`. Save the score digest separately. A second coordinator with authorized access can repeat scoring on the same locked files and compare digests.
5. Keep the exact exports and timing data private. The report omits packet IDs, job IDs, wall timestamps and submitted strings. Review even aggregate data for identification risks before sharing.

The input and export both use `<token>.json`. Keep downloads separate. If a browser adds a copy suffix such as ` (1)`, remove only that suffix after verifying the token. Never overwrite an existing return, change a token, merge files, edit answers or invite a second attempt. Unknown names, extra copies, changed frozen files, duplicate content, malformed returns and mismatched tokens or job IDs stop import. Resolve transport errors against the original export. Preserve unresolved invalid files privately outside the import folder and record the exclusion.

**Before preparation or distribution**, privately inspect author answers for identifying or confidential text. A submitted suite's literal inputs and expected strings go to a reviewer and two maintainers. Disclose this in consent. If a response contains such material, exclude the whole return before running `prepare`, follow your private retention and incident procedures, and record the exclusion as missing. Never edit an answer to pass screening. If noticed after preparation, stop distribution and keep the outgoing packets private. Do not disclose identifying details in an exclusion log or restart selectively based on results.

By default, absent files stop collection. After the fixed cutoff, `python3 -m kit prepare WORK --allow-missing` or `python3 -m kit score WORK --allow-missing` permanently records absent returns. Repeat the same flag when verifying that stage. The flag cannot admit an invalid file. A missing, interrupted or timed-out author earns zero detection credit. The three dependent jobs are unavailable and omitted from packets. No substitute suite or invented duration is used.

## Assignment and blinding

| Role | People | Work per person when all authors submit | Limit per job |
| --- | ---: | --- | ---: |
| Author | 6 | Two projects, once by hand and once assisted | 12 min |
| Reviewer | 3 | Six projects plus one masked synthetic calibration | 8 min |
| Maintainer | 6 | Six projects, one per source and change combination | 8 min |

Each author pair sees two projects in the same order, with opposite starting conditions. Both switch conditions on the second project. Each reviewer receives two hand, two assisted and two optimizer suites. Each maintainer receives one of each source under each independent change. Nobody repeats a project. The primary workload is 12 author, 18 review and 36 maintenance jobs. The three calibration reviews are reported separately.

All reviewers share a randomly chosen project order. The three calibration readings use the **same synthetic fault** with separate row masks. The coordinator places that review at a common, undisclosed position drawn from 1, 4 and 7. Every other review position contains one of each source across the three reviewers.

All maintainers share a separately randomized project order. Each two-job block presents both changes, in opposite orders for two groups of three maintainers. Each position includes every source and change combination once. Across people, each source occurs exactly twice on the first, second and third encounters with each change. Each person sees different sources on their first M1 and first M2. Mirroring the source order in the second half of both downstream roles equalizes the sum of position numbers per source for each person. This limits confounding from practice or fatigue. Missing suites can break the planned balance.

Participants use the page alone with no outside tools, references, people or AI. Ask them to enter only task answers, with no personal information. Authors necessarily see their condition. Reviewers and maintainers see randomly reordered rows with fresh slot labels and no source, outcome, author, grade or proposal labels. They may infer the source. Ask for a guess after submission. Both changes start from the original submitted suite. M1 reverses fields and the option order in each field. M2 keeps inputs and prefixes the exact existing expectation with `REVIEW:` only when the first original index is zero. Preserve even wrong assertions during migration.

The kit checks one packet per anonymous token, one return per packet and one job per assigned project. The distributor must enforce one packet per person. File tokens cannot authenticate a person. A local file can be inspected before timing, storage can be cleared and device clocks can be altered. Session storage, where available, only helps recover progress. Hashes support comparison with a separately retained reference. They cannot prove identity, blinding, timing or consent. Treat records as pseudonymous if recruitment or transport can link tokens to people.

## JSON contract v1

Object key order is irrelevant. Extra keys, repeated JSON keys, invalid Unicode, non-finite numbers and type coercion are rejected. The case file limit is 40 MiB. A return is at most 1 MiB.

- A packet has `version` (1), `token` (32 lowercase hexadecimal characters), `rehearsal` (boolean), `role` (`author`, `reviewer` or `maintainer`) and ordered `jobs`.
- Each job has `id` (a separate 32-character hexadecimal token), `kind` (`hand`, `assisted`, `review`, `M1` or `M2`), `limit_s` (720 or 480), `brief`, `rows` and `suggestions`. Only assisted jobs can have nonempty suggestions. The brief and rows always show the original schema.
- A row has only `slot` (integer 1–8), `x` (integer option indices starting at zero in displayed field order) and `expect` (an exact string). Preserve empty strings, spaces, punctuation, case and Unicode.
- A return has `version` (1), the exact `token`, `consent`, `eligible` and `practice_passed` (all true), plus `jobs` in original order. Every assigned job must have one entry.

Every return entry has exactly these fields.

| Fields | Meaning |
| --- | --- |
| `id`, `status` | Exact job ID and `submitted`, `timeout` or `interrupted` |
| `started_ms`, `ended_ms`, `elapsed_ms`, `interruptions` | Nonnegative safe integers. Start and end are UTC epoch milliseconds. Start must be positive. End equals start plus elapsed. Jobs cannot overlap |
| `workload`, `recognized`, `guess` | For submitted work, integer 1 (very low) to 7 (very high), boolean recognition of any underlying project or correction, and source guess. Authors use null for the guess. Others choose `hand`, `assisted`, `optimizer` or `unsure` |
| `rows`, `actions`, `flags` | Arrays. Unused arrays must be empty |

Time runs from **Start task** through successful submission. The survey is untimed. Submitted duration is 1 through `limit_s × 1000` milliseconds. A timeout records the full limit. A skipped or interrupted task, including a reload during timing, records zero through the limit. Both unfinished statuses require empty work arrays and all three survey values null.

Authors submit eight rows in ascending slot order with distinct inputs and eight explicit actions in that same order. Both conditions allow zero to three replacements. Every replacement must use an input outside **all eight** G inputs. An expectation-only edit is invalid. For a slot without a proposal use `keep` or `manual`. Where a proposal exists use `reject` to retain G, `adopt` for the exact offer or `revise` for any different legal replacement. Author expectations can contain up to 256 Unicode code points. A participant may reject every suggestion.

Reviewers submit only `flags`, a list of unique integer slots with wrong expectations. An empty list explicitly accepts the suite. Maintainers submit eight distinct-input rows in ascending slot order, using the changed schema and at most 263 code points per expectation.

## Interpret the report

Compare by assigned condition, regardless of uptake. `assistance` counts proposal decisions. `scores` separates selection of an affected input, a delivered hit with the author's correct expectation, complete suites, complete detecting suites and repair false failures. `paired` counts assisted gains and losses against hand editing. `first_period` compares detection and combined time for the three projects authored before crossover, including their downstream tasks. A discrepancy with the full sample warrants checking project mix and carryover.

Review flags never change the original grade. Review and calibration `missed` counts include faulty rows in unanswered jobs. Use `valid_job` and the corresponding `work` status counts to distinguish absences from participant mistakes. Migration credit requires the same original detection to survive at the same underlying slot. The scorer restores the masked row mapping before grading.

For each human condition, `combined_ms` sums six author, six review and twelve maintenance durations, counting both independent changes once. Divide by 60,000 for minutes. Surveys, practice, breaks, calibration, machine time and rule creation are excluded. `work` keeps observed durations, unfinished work, workload, recognition and guesses separately. Missing work leaves complete totals null.

**No code authorizes expansion.** `gate.meets_numeric_thresholds` requires a real pilot with all 66 primary jobs submitted, at least 20% less combined time, at least as many delivered detections, no lost higher-impact delivered detection and no additional repair false failures in total. These four comparisons can pass even if every review and migration fails.

`gate.requires_quality_review` is always true. Inspect `quality_warnings` for inexact or incomplete calibration, review errors, failed migrations, lost detections and a time advantage that does not reach the threshold before crossover. The assisted comparisons flag fewer exact reviews or more missed rows, unnecessary flags or incorrect dispositions, and fewer faithful suites or more weakened detecting rows on either migration. Examine the underlying counts, recognition, attrition and workload even if no warning fires.

Check `assistance.empty_offers`, `assistance.adopt`, `assistance.revise` and the delivered totals before interpreting a time difference. If all offers were empty, the pilot did not test editing with replacement suggestions. If neither group detected a defect, a tie gives no evidence that either workflow is effective.

Six deliberately selected projects share participants. Report descriptive comparisons only. A simulated export, model replay or machine runtime supplies no evidence of human minutes.

## Check what practice alone could do

Run `python3 -m analysis.practice` to stress 2,048 deterministic allocations. Every simulated time depends on role, person or exposure. No time depends on test source. The first version of the schedule produced 4,365 seconds by hand and 2,910 with assistance in one shared learning scenario. The revised schedule gives both conditions 3,480 seconds on that same fixture, allocation 353. Across all 2,048 allocations a common practice curve yields equal times.

Variation between people still matters. Assign the first two maintainers in enrollment order 450 seconds on their first encounter with each change and 90 seconds afterward. All other downstream jobs take 90 seconds and authors take 180. At allocation 74 the same design yields 3,420 seconds by hand and 2,700 assisted. This clears the **time** threshold in a simulation with no benefit. Across all allocations this scenario produces 137 apparent gains of at least 20% and 122 in the other direction. These are consequences of the assumed times and the small pilot. They do not estimate an error rate in a real study.

A result can also meet the numerical cutoffs when no suggestion is offered or when neither method detects a bug. Check the number of opportunities, adoption, detection headroom, first-period results, calibration, review errors and lost detections before interpreting time. The kit cannot decide whether to expand a study.

Even linear learning can matter when it differs by person **and by change**. Let the first maintainer take 450, 255 and 60 seconds on successive M1 jobs. Every other primary duration is 60 seconds. With allocation 0, hand work totals 1,830 seconds and assisted work 1,440. That apparent 21.3% improvement depends entirely on assignment order. Mirroring protects against a common trend in overall task position. It cannot balance every trend within each three-task change sequence for every person.

## Test the page

From the repository root, use an environment with Playwright for Python and the matching browser engines for these optional offline checks. The first argument is the path to your Python 3.12+ coordinator interpreter. The runner makes 15 fresh sample packets in a temporary directory. It drives real form controls, saves downloads and scores the 69 task responses twice. It never contacts a model or a participant.

```sh
python3 tools/check_participant.py "$(command -v python3)" chromium
python3 tools/check_participant.py "$(command -v python3)" firefox
python3 tools/check_participant.py "$(command -v python3)" webkit
```

Give the browser exactly the compact JSON file written by the coordinator. The page rejects reserialized or reformatted files that change the encoding. Keep the response JSON and the packet in separate folders.
