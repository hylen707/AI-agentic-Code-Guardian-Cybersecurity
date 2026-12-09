# Phase 25: one evolving witness across every observation

[Documentation index](README.md) · [Frozen analytical protocol](JOINT_PROTOCOL.md) · [Pinned manifest](../experiments/tasks/joint-eval-v1/manifest.json) · [Abstract controls](../experiments/tasks/joint-eval-v1/controls.json)

## Question and result

A separate explanation for every snapshot can assign the same visible effect to different callers at different times. Phase 25 instead asks whether **one evolving explanation** reproduces every observed state and exact reply while keeping prior effect identities and crash omissions fixed.

The analysis reads **5,832 retained Phase 23/24 histories**, containing **56,968 observations**. It adds no new mechanism executions. Transactional admission has a valid joint witness in **1,944/1,944 histories**, covering **18,696 observations**. All **5,160 positive histories** across the three treatments have independently replayed certificates. The evolving frontier and the separate full-order/cut oracle agree on all **5,832 retained histories and twelve abstract controls**.

**No additional retained-history failures were found:** every history that passed the earlier separate-snapshot check also passes the joint check in these corpora. All 672 earlier failing histories remain failures. Two frozen synthetic controls do pass the old check while failing the new one. They demonstrate the stronger check's sensitivity, not newly observed application faults.

All **671 tests** pass, including **33 new regressions**. Independent verification passes all six acceptance criteria and revalidates both original corpora. Application, worker, transport, original verifier and abstract sequential specification source bytes are unchanged.

## Prospective analysis of known evidence

The analytical protocol, manifest and controls were frozen at [`3c868f9`](https://github.com/hylen707/AI-agentic-Code-Guardian-Cybersecurity/commit/3c868f988ab2007ec5c610e58e22d9cd5ce1b088), parent Phase 24 main `508ab38dc8d3b88c039f43d92bc5a39047ba1283`, before the new algorithms were implemented. The earlier datasets and results were already known. This is a prospective analysis plan on retained evidence, not a blind holdout or a new execution dataset.

| Retained corpus | Histories | Per treatment | Original study |
|---|---:|---:|---|
| `dual-v1` | 3,240 | 1,080 | [Independently paused callers and paired resume orders](DUAL_FINDINGS.md) |
| `third-v1` | 2,592 | 864 | [Controlled third-caller insertion](THIRD_FINDINGS.md) |

The manifest pins each original raw archive and metadata file by SHA-256. Verification also compares their bytes and inherited sources with the Git base, and compares the three frozen analytical inputs with the freeze commit. The analysis archive binds each source corpus, row number, case, treatment, original group and exact raw-line digest. Original raw/metadata files are never rewritten or duplicated as new executions.

## Observation and witness contract

An immutable adapter retains initial, prefix, child-boundary, settled, closure, final and publication-control observations. It uses the same controller ordinal clock as the original verifiers. A reply appears only when actually observed; later completion cannot rewrite an earlier pending-call snapshot. Original trace reconstruction validates transaction ownership and wire events separately. Adapter observation counts and all local verdicts must match that reconstruction.

The fixed bounds are **five call identities and sixteen observations per history**. Malformed schema or an exceeded bound causes failure, never silent pruning. Exact JSON types matter. Structurally valid weak-arm states remain analyzable even when they violate the specification.

A frontier candidate retains abstract state, applied caller identities, their predicted replies and effect times, permanent omissions of ended no-reply calls, and one ordered certificate. Each observation extends surviving candidates without undoing or reassigning effects. Invocations must exist before taking effect; replied calls reproduce exact answers and respect completion deadlines and real-time order. Crashed calls can be included before termination or omitted if they produced no effect in that explanation. Unapplied live calls can remain deferred. No-effect historical lookups remain branches, allowing a valid captured result to return after retirement.

Candidates with the same current state can still have different producers or predictions. Those alternatives remain distinct. There is no arbitrary frontier-size cap. The observed maximum of seventeen surviving candidates is a measurement of this bounded corpus, not a worst-case complexity guarantee.

The separate oracle enumerates included no-reply calls, full operation orders and nondecreasing observation cuts. It imports no frontier search and uses no mechanism events to choose an answer. A third path checks each positive certificate by replaying its order, predicted answers, effect times, cuts and omitted/deferred IDs against every observation. All three paths share the unchanged abstract specification; that shared assumption is a limit.

## Retained-history results

Local and joint columns count **complete histories**, not individual snapshots. Observations include repeated snapshots. Joint search stops at the first exhausted frontier, so its processed count can be smaller than the retained observation count. Both algorithms still receive the complete immutable stream.

| Corpus | Treatment | Original group | Local pass / retained | Joint pass / retained | Local-pass/joint-fail | Observations | Joint processed | Peak frontier |
|---|---|---|---:|---:|---:|---:|---:|---:|
| dual-v1 | `erase_only` | ab | 449/540 | 449/540 | 0 | 5,052 | 4,582 | 17 |
| dual-v1 | `erase_only` | ba | 449/540 | 449/540 | 0 | 5,052 | 4,572 | 16 |
| dual-v1 | `cached_floor` | ab | 525/540 | 525/540 | 0 | 5,012 | 4,940 | 17 |
| dual-v1 | `cached_floor` | ba | 525/540 | 525/540 | 0 | 5,012 | 4,952 | 16 |
| dual-v1 | `atomic_floor` | ab | 540/540 | 540/540 | 0 | 4,920 | 4,920 | 17 |
| dual-v1 | `atomic_floor` | ba | 540/540 | 540/540 | 0 | 4,920 | 4,920 | 16 |
| third-v1 | `erase_only` | before | 176/288 | 176/288 | 0 | 3,024 | 2,408 | 9 |
| third-v1 | `erase_only` | between | 172/288 | 172/288 | 0 | 3,024 | 2,412 | 8 |
| third-v1 | `erase_only` | after | 176/288 | 176/288 | 0 | 3,024 | 2,448 | 6 |
| third-v1 | `cached_floor` | before | 236/288 | 236/288 | 0 | 3,024 | 2,792 | 9 |
| third-v1 | `cached_floor` | between | 244/288 | 244/288 | 0 | 3,024 | 2,832 | 8 |
| third-v1 | `cached_floor` | after | 264/288 | 264/288 | 0 | 3,024 | 2,896 | 6 |
| third-v1 | `atomic_floor` | before | 288/288 | 288/288 | 0 | 2,952 | 2,952 | 8 |
| third-v1 | `atomic_floor` | between | 288/288 | 288/288 | 0 | 2,952 | 2,952 | 9 |
| third-v1 | `atomic_floor` | after | 288/288 | 288/288 | 0 | 2,952 | 2,952 | 6 |

There are **zero analysis errors, original infrastructure errors, algorithm disagreements or failed positive certificates**. Every positive count in the joint column has a valid certificate. Local-pass/joint-fail and joint-pass/local-fail are both zero for the retained corpora. Search processes **53,530 of 56,968 observations**; the remaining observations occur after already exhausted frontiers and stay present in the source evidence.

Across these explicitly combined analysis inputs, erase-only admission has 1,422/1,944 joint-consistent histories, cached admission 1,794/1,944, and transactional admission 1,944/1,944. The table preserves corpus and original intervention groups. These finite, related cases are not independent population samples and do not define an overall security rate.

## Abstract controls: two local explanations can contradict each other

All twelve expectations were fixed before implementing the new checkers. Labels are never passed to either algorithm. Each of the nine positive controls also has a valid replayed certificate; both algorithms reject the three negative controls.

| Control | Expected local / joint | Observed local / joint |
|---|---|---|
| `empty` | pass / pass | pass / pass |
| `pending_then_recorded` | pass / pass | pass / pass |
| `producer_a_resolved` | pass / pass | pass / pass |
| `producer_b_resolved` | pass / pass | pass / pass |
| `producer_swap` | pass / fail | pass / fail |
| `forgotten_effect` | pass / fail | pass / fail |
| `late_replay` | pass / pass | pass / pass |
| `delayed_busy` | pass / pass | pass / pass |
| `crash_without_effect` | pass / pass | pass / pass |
| `crash_with_effect` | pass / pass | pass / pass |
| `invalid_first_reply` | fail / fail | fail / fail |
| `changed_intent` | pass / pass | pass / pass |

**Producer reassignment.** In `producer_swap`, A is the only invoked caller when a grant first becomes visible. B starts later. The final replies instead label B as the original producer and A as its replay. A separate final-state explanation can order B before A, while the earlier explanation needs A to produce the grant. No single invocation-respecting order can satisfy both. The joint frontier and exhaustive oracle reject it at the third observation.

**Forgotten effect.** In `forgotten_effect`, a pending A has already produced a visible grant. A then exits without a reply, and a later snapshot shows the initial state. The local checker can include A at the first snapshot and omit it at the last. The joint checker cannot erase an effect already required by the earlier observation. Both algorithms reject this at the third observation.

The two identical-producer controls resolve ambiguity in opposite directions and both pass. Late replay, delayed busy, crashes with and without effects, changed intent, an empty history and an already-invalid first reply distinguish legitimate uncertainty from a contradiction. A stronger checker must preserve those valid branches as well as reject the planned gaps.

## Verification and reproduction

The retained validation uses Python 3.12.16 on Linux. The full suite passes all 671 tests. New regressions cover caller identity, permanent effects, historical no-effect reads, delayed replies, strict types/bounds, rewritten histories, adapter aliasing, both independent algorithms, certificate mutations, hash/freeze/source errors and failure retention. A forged certificate is rejected even when its enclosing archive hash is recomputed. Analysis modules import no application mechanism, worker or controller.

```bash
python -m unittest discover -s tests -v
python experiments/run_joint_analysis.py \
  --output /tmp/codeguardian-joint-v1.jsonl.gz \
  --base-commit 508ab38dc8d3b88c039f43d92bc5a39047ba1283 \
  --freeze-commit 3c868f988ab2007ec5c610e58e22d9cd5ce1b088
python experiments/verify_joint_results.py /tmp/codeguardian-joint-v1.metadata.json
```

The runner and verifier each revalidate the retained Phase 23/24 corpora before joint analysis. The verifier recomputes every result, certificate and summary directly from the pinned source rows; a matching archive hash alone is insufficient. All six criteria pass: complete reanalysis, frontier/oracle agreement, positive certificates, expected abstract controls, joint implying local consistency, and whole-history transactional consistency.

| Artifact | Content |
|---|---|
| [Analysis records](../experiments/results/2026-12-07-joint-v1.jsonl.gz) | All 5,832 source-bound results, observation digests, joint verdicts and positive certificates. |
| [Metadata](../experiments/results/2026-12-07-joint-v1.metadata.json) | Base/freeze/input/source identities, original verification, separate controls and grouped measures. |
| [Independent verification](../experiments/results/2026-12-07-joint-v1-verification.json) | Recomputed summaries, controls and all six acceptance criteria. |
| [Full test output](../experiments/results/2026-12-07-joint-v1-tests.txt) | All 671 passing tests. |
| [Execution record](../experiments/results/2026-12-07-joint-v1-execution.json) | Actual commands, UTC start times, elapsed times, exits and output locations. |

The compressed analysis archive is 418,119 bytes. It contains analytical results, not copies of the original process streams; follow its row/line bindings to the pinned source archives. Repeating this analysis does not increase a live-process experiment denominator.

## Limits and next boundary

Known curated inputs, a trusted coherent observer, controller-ordered boundaries and a shared abstract specification. The algorithms agree within five calls and sixteen observations; this is not an unbounded proof or exhaustive scheduler exploration. Certificates establish one explanation, not its uniqueness or the correctness of the specification itself. The adapter relies on retained trace validation and does not independently authenticate observations.

The stronger analysis adds confidence in the existing transactional results but finds no new real-data failure. Synthetic contradiction detection cannot be presented as a discovered application exploit. Authentication, fairness, host/storage/power durability, physical database bounds and lifetime work remain outside scope. A next verification boundary is an independently specified external trace contract, with its assumptions and observation trust tested separately before expanding the history bounds.
