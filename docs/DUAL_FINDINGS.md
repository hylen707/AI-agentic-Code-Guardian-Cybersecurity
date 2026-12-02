# Phase 23: two live pauses make resume order an experimental variable

[Documentation index](README.md) · [Frozen protocol](DUAL_PROTOCOL.md) · [Grammar](../experiments/tasks/dual-eval-v1/grammar.json)

## Question and result

Phase 22 pauses A while B completes. Phase 23 lets both callers pause independently and then resumes them in either order, holding their inputs and pre-resume state fixed. The application mechanisms, worker, transport, transaction reference and abstract sequential specification remain unchanged.

Across **3,240 generated histories**, transactional admission satisfies the bounded contract in **1,080/1,080 histories** and **9,840/9,840 observed prefixes**. The paired analysis contains **540 matched resume-order pairs per arm**. Every pair has the same pre-resume state. A change of final state or returned answer is recorded separately from a change in safety: two overlapping fresh requests may legitimately compete for the last result slot.

All **608 tests** pass, including 27 added regressions. Independent verification passes six criteria and retains weak-arm counterexamples. The claim covers this frozen two-caller grammar and separately checked observations.

## Frozen paired design

The [protocol](DUAL_PROTOCOL.md) and grammar were frozen at [`09b13b8`](https://github.com/hylen707/AI-agentic-Code-Guardian-Cybersecurity/commit/09b13b87a2734f42811079d6c5e395e931b4ef5d), whose parent is Phase 22 main `84c0d9497bc44d45538892c3db0403ef67c74113`, before the generator, controller and new verifier were implemented. Inherited mechanism, harness and reference source identities match that base.

| Dimension | Frozen choices |
|---|---|
| Seed prefix | Empty; one current `request-α` result; epoch advancement. |
| Ordered caller pairs | Original/changed ID; two distinct current IDs; request/advancement; advancement/request; advancement/advancement. |
| Request pivots | After admission; before decision commit; before reply. |
| Advancement pivots | Before rotation commit; after rotation commit; before reply. |
| Per-caller finish | Continue or marked code-73 exit, independently selected. |
| Requested resume order | A→B or B→A. |

Thus **3 × 5 × 3 × 3 × 2 × 2 × 2 = 1,080 candidates per arm**, with 540 in each requested order. The three treatments yield 3,240 records. Both callers' exact epoch/ID/token/owner or expected-epoch inputs are resolved before A starts. A runs to its boundary, then B runs to its own boundary; only afterward does the selected resume plan execute.

If a caller never reaches its declared pivot, its resume slot is skipped and the record remains in the grid. Transactional admission can block the second caller before its requested pivot, so fewer candidates realize two live pauses. Those candidates stay in the full declared denominator. A `before_reply` pause can hold an already-determined busy/denied result without holding the writer. Nominal exit choices therefore differ from actual marked exits.

## Reached pauses and interruption

| Treatment | Two live pivots | One live pivot | No live pivots | Unreached pivot slots | Actual marked exits / requested exit slots |
|---|---:|---:|---:|---:|---:|
| `erase_only` | 752 | 320 | 8 | 336 | 912 / 1080 |
| `cached_floor` | 680 | 384 | 16 | 416 | 872 / 1080 |
| `atomic_floor` | 496 | 568 | 16 | 600 | 780 / 1080 |

The run records **6,480 child processes**, **5,128 reached live pivots**, **2,564 marked exits**, **3,916 normal child terminations** and **5,400 parent API operations**. Infrastructure, caller and transport-response errors are zero. Full and partial pivot realization remain explicit denominators; the grammar does not exhaust the scheduler.

## Independent safety and prefix checks

| Treatment | Requested order | Consistent histories / declared | Consistent prefix observations | Retired decisions / grants |
|---|---|---:|---:|---:|
| `erase_only` | A→B | 449/540 | 4,491/5,052 | 91 / 91 |
| `erase_only` | B→A | 449/540 | 4,481/5,052 | 91 / 91 |
| `cached_floor` | A→B | 525/540 | 4,925/5,012 | 15 / 15 |
| `cached_floor` | B→A | 525/540 | 4,937/5,012 | 15 / 15 |
| `atomic_floor` | A→B | 540/540 | 4,920/4,920 | 0 / 0 |
| `atomic_floor` | B→A | 540/540 | 4,920/4,920 | 0 / 0 |

Every arm closes all 1,080 targets and preserves 2,160 original publication replays plus 2,160 changed-intent conflicts. Those controls concern publication history, while retired decisions concern recovery authority. The result bound is still two logical application rows; observer witnesses, grants and total SQLite bytes remain outside that bound.

The verifier independently regenerates the entire grid and each realized resume plan. The unchanged transaction reference checks writer ownership, lookup/capacity, commits, rollback, replies and exact typed raw/decoded streams. The unchanged abstract specification uses only API inputs, answers, invocation intervals and observable application state. Completed replies must match; pending/crashed calls may be omitted or take effect only when the observation permits. A crashed effect must precede observed termination.

Each snapshot is checked separately. These checks do not establish a single globally extending witness across arbitrary observations. Repeated observations, complete histories and matched order pairs retain separate units.

## Paired resume-order analysis

| Treatment | Complete matched pairs | Pre-resume mismatches | Different final states | Different returned answers | Changed consistency verdicts |
|---|---:|---:|---:|---:|---:|
| `erase_only` | 540 | 0 | 29 | 37 | 8 |
| `cached_floor` | 540 | 0 | 26 | 32 | 6 |
| `atomic_floor` | 540 | 0 | 0 | 0 | 0 |

Cached admission has fifteen inconsistent histories in each requested order, yet six matched pairs change their consistency verdict. Equal aggregate totals conceal which histories fail. Erase-only similarly has ninety-one inconsistencies in each order and eight verdict-changing pairs. Transactional admission has no state, answer or verdict changes across its matched orders within this grammar.

For every arm, zero observed outcome differences occur without two live pivots. The pre-resume agreement control checks complete application/observer snapshots; final-state comparison uses the application projection. Returned answers are matched by caller identity, including missing replies after marked exits. The verification artifact retains an example when resume order changes the consistency verdict.

**A cached admission can fail in only one order.** With no seed prefix, A requests `current_a` and pauses after admission. B advances the epoch and pauses before its commit while holding the writer. Resuming A first produces busy; B then commits normally. Resuming B first commits retirement; A then commits a grant/result under its old admitted epoch. This matched pair changes no input or pre-resume state. In the transactional arm, A holds the writer during admission, so B is deferred before that advancement pivot; its unreachable slot is reported rather than invented.

**A capacity winner may change safely.** With one seeded result, distinct current requests for `slot-b` and `slot-c` compete for the remaining slot. Under cached admission, both can pause after admission without holding the writer. The first resumed request occupies the slot; the other returns `capacity_exhausted`. Both orders can satisfy the contract while producing different final IDs and answers. Order sensitivity alone is not classified as a security failure.

**A peer exit must preserve another writer.** A busy caller can pause before returning while its peer still holds the writer. Terminating that busy caller must not release the peer's transaction. An added live regression probes the remaining lock before resuming the owner; the independent reference also retains the correct writer identity. Conversely, after the owner exits before commit, an already-determined busy reply remains busy. Retrying is a separate invocation.

## Verification and reproduction

The retained run uses Python 3.12.16 on Linux. Source/raw/grammar hashes, freeze ancestry and unchanged inherited dependencies are verified. New regressions challenge both actors' typed commands/actions, reversed or fabricated resumes, unreachable slots, writer ownership, coherent wrong replies, matched-state controls, incomplete pairs and transitive reference coverage. Prior Phase 21 and 22 evidence verifies unchanged.

```bash
python -m unittest discover -s tests -v
python experiments/run_dual_comparison.py \
  --output /tmp/codeguardian-dual-v1.jsonl.gz \
  --base-commit 84c0d9497bc44d45538892c3db0403ef67c74113 \
  --freeze-commit 09b13b87a2734f42811079d6c5e395e931b4ef5d
python experiments/verify_dual_results.py /tmp/codeguardian-dual-v1.metadata.json
```

| Artifact | Content |
|---|---|
| [Raw histories](../experiments/results/2026-12-02-dual-v1.jsonl.gz) | All 3,240 compressed JSONL records, commands, streams, replies and snapshots. |
| [Metadata](../experiments/results/2026-12-02-dual-v1.metadata.json) | Source/base/freeze/raw identities and controller counts. |
| [Independent verification](../experiments/results/2026-12-02-dual-v1-verification.json) | Prefix checks, paired-order controls, outcome differences and short counterexamples. |
| [Full test output](../experiments/results/2026-12-02-dual-v1-tests.txt) | All 608 passing tests. |
| [Execution record](../experiments/results/2026-12-02-dual-v1-execution.json) | Commands, observed exits and elapsed times. Temporary intermediate outputs are identified. |

## Limits and next boundary

This is two children, one selected pivot per caller, three seed prefixes, five caller pairs, two resume orders and capacity two. Recovery and administration are trusted; process exits occur only at application boundaries. Result retirement deliberately ends old-result retrieval. The study does not establish arbitrary histories, complete scheduler coverage, authentication, fairness, host/storage/power durability, database-byte bounds or a lifetime-work guarantee. The reference and specification may share conceptual assumptions.

The next coverage boundary is a third caller under an explicit larger grammar. A separate joint-observation witness search would strengthen the present per-prefix method; neither extension is established by this study.
