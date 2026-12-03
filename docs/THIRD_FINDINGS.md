# Phase 24: a fixed third caller at controlled insertion points

[Documentation index](README.md) · [Frozen protocol](THIRD_PROTOCOL.md) · [Grammar](../experiments/tasks/third-eval-v1/grammar.json)

## Question and result

Phase 23 independently pauses two callers. Phase 24 adds a third caller whose exact input is fixed before any child starts, then varies only its insertion point: before both requested resumes, between them, or after both. Each treatment has **288 matched placement triples**, covering **2,592 records** in total.

Transactional admission satisfies the bounded contract in **864/864 histories** and **8,856/8,856 observed prefixes**. C's actual overlap is measured: three caller identities do not imply three simultaneously pending calls in every record. Final-state and returned-answer changes are distinguished from inconsistent histories.

All **638 tests** pass, including 30 added regressions. Independent verification passes all six criteria. Application mechanisms, worker, transport and abstract API specification are unchanged; the new `slot-d`/owner-4 template is an input extension.

## Prospective controlled grammar

The protocol and grammar were frozen at [`8b91b15`](https://github.com/hylen707/AI-agentic-Code-Guardian-Cybersecurity/commit/8b91b15881f5ffbef1d74c81eaae3f0e3692663f), parent Phase 23 main `e284b3308dfedb77f392688cfbb810f6835d9079`, before implementation. Inherited implementation, transport and reference source bytes match that base.

| Dimension | Frozen choices |
|---|---|
| Prefix | Empty or one current `request-α` result. |
| A/B pair | Distinct current requests; request/advancement; advancement/request. |
| Request pivot | After admission or before reply. |
| Advancement pivot | Before rotation commit or before reply. |
| Finish plan | Both continue; A exits; B exits. No both-exit plan. |
| Requested resumes | A→B or B→A. |
| C input | New ID `slot-d`, owner 4; or expected-epoch advancement. |
| C placement | Before, between or after the two requested resume slots. |

Thus **2 × 3 × 2 × 2 × 3 × 2 × 2 × 3 = 864 histories per arm**, 288 per placement. All three exact inputs are resolved after the prefix and before A starts. C uses generation 3, has no pause or exit plan, and runs once to completion. Its token/epoch is never refreshed at insertion time.

A and B first run to their selected boundaries. A requested resume slot is skipped if its caller did not pause, but it remains an insertion opportunity. Placements can therefore collapse to the same realized ordering. All candidates, unreachable pivots and failed runs remain in the declared grid.

## Actual overlap at C invocation

Each cell reports **two / one / zero pending A/B calls**, out of 288 candidates for that placement. Two pending peers mean three simultaneously live call intervals when C starts. They do not imply simultaneous CPU execution or concurrent SQLite writers.

| Treatment | C before | C between | C after |
|---|---|---|---|
| `erase_only` | 288 / 0 / 0 | 0 / 288 / 0 | 0 / 0 / 288 |
| `cached_floor` | 288 / 0 / 0 | 0 / 288 / 0 | 0 / 0 / 288 |
| `atomic_floor` | 216 / 72 / 0 | 0 / 252 / 36 | 0 / 0 / 288 |

Across the run there are **7,776 child processes**, **2,592 C invocations**, **792 invocations with two pending peers**, **4,968 reached A/B pivots**, **1,656 marked exits**, **6,120 normal child terminations** and **3,888 parent API operations**. Every C call terminates normally. Infrastructure, caller and transport-response errors are zero.

## Independent prefix results

| Treatment | C placement | Consistent histories / declared | Consistent prefix observations | Retired grants |
|---|---|---:|---:|---:|
| `erase_only` | before | 176/288 | 2,296/3,024 | 90 |
| `erase_only` | between | 172/288 | 2,296/3,024 | 96 |
| `erase_only` | after | 176/288 | 2,336/3,024 | 102 |
| `cached_floor` | before | 236/288 | 2,740/3,024 | 36 |
| `cached_floor` | between | 244/288 | 2,788/3,024 | 32 |
| `cached_floor` | after | 264/288 | 2,872/3,024 | 24 |
| `atomic_floor` | before | 288/288 | 2,952/2,952 | 0 |
| `atomic_floor` | between | 288/288 | 2,952/2,952 | 0 |
| `atomic_floor` | after | 288/288 | 2,952/2,952 | 0 |

Every treatment closes all 864 targets and preserves 1,728 original publication replays plus 1,728 changed-intent conflicts. Recovery authority, publication history and result capacity remain different contracts. The logical result bound excludes append-only grants, observer histories and total database bytes.

The verifier independently regenerates the cases and adaptive action sequence. The unchanged reference reconstructs writer ownership, admission, identity/capacity, commits, deletion, rollback and exact replies for generations 1–3. The unchanged abstract specification uses API inputs, exact answers, invocation order and observable application state. Pending/crashed effects are optional only when the observation permits; included crashed effects precede observed termination. A prior committed result may be delivered after retirement.

Each retained snapshot is checked separately. This does not establish one globally extending witness across arbitrary observations. Repeated observations, complete histories, matched triples and actual three-live placements have separate denominators.

## Matched placement comparisons

| Treatment | Complete triples | State/input mismatches | Different final states | Different returned answers | Changed consistency verdicts |
|---|---:|---:|---:|---:|---:|
| `erase_only` | 288 | 0 | 128 | 160 | 60 |
| `cached_floor` | 288 | 0 | 80 | 144 | 32 |
| `atomic_floor` | 288 | 0 | 126 | 216 | 0 |

Control agreement checks the full application/observer snapshot after A/B start and all three bound inputs. Final-state comparison uses the application projection, while answers are matched by actor identity, including absent replies after A/B exits. A different outcome is not automatically unsafe: placement can legitimately determine who consumes capacity or whether advancement encounters a writer.

| Treatment | Triples with a three-live placement | Without such a placement | Verdict changes without three-live overlap |
|---|---:|---:|---:|
| `erase_only` | 288 | 0 | 0 |
| `cached_floor` | 288 | 0 | 0 |
| `atomic_floor` | 216 | 72 | 0 |

Cached admission changes its consistency verdict in 32 matched triples. Transactional admission changes 126 final states and 216 answer sets, yet none of its consistency verdicts. Placement sensitivity can therefore be useful, valid work rather than a failure. The absence of strong-arm outcome differences in Phase 23 was specific to that earlier grammar.

The last measure is descriptive, not a requirement that it be zero. A third identity can affect a remaining pending call even after another peer has completed. The verification artifact retains a complete triple when placement changes the consistency verdict.

## Three boundary arguments

**Retirement can invalidate two cached admissions.** In the empty-prefix capacity pair, A and B pause after separately accepting epoch 1. C advances the epoch before either resumes. The weak admissions subsequently store results under their retired epoch. When C instead runs after both requests, their decisions are valid in epoch 1 and retirement removes their results. All inputs and the pre-insertion state are identical. Transactional admission holds the writer while checking epoch membership, so C or a peer may be deferred; unreached pivots remain visible.

**A fixed late request must retain its original intent.** C's `slot-d` request uses the epoch/token captured before A starts. If earlier decisions consume capacity or advance authority, C may return capacity exhausted, conflict or retired. Refreshing its inputs would change the intervention. A changed capacity winner can still be valid; the matched checker separates outcome differences from inconsistent prefixes.

**The third call observes whether a writer really survived.** An advancement owner can pause before commit while a second caller waits to deliver a captured busy reply. If the owner exits first, its transaction rolls back and C can acquire authority while the busy peer remains pending. That peer still returns its original busy observation; no implicit retry is introduced. Conversely, a peer's exit must not release another caller's writer. The trace model and actual C response check the ownership boundary.

## Verification and reproduction

The retained run uses Python 3.12.16 on Linux. Verify source/raw/grammar hashes, frozen ancestry and unchanged transitive dependencies. The new verifier imports the inherited reference/checker, never a mechanism, worker, controller or generator. Regressions cover C's generation, frozen inputs, position, pending-peer count, forbidden pause/exit slots, malformed actions, forged states, coherent wrong answers, missing placement members and failure retention. All 638 tests pass; prior Phase 22/23 evidence verifies unchanged.

```bash
python -m unittest discover -s tests -v
python experiments/run_third_comparison.py \
  --output /tmp/codeguardian-third-v1.jsonl.gz \
  --base-commit e284b3308dfedb77f392688cfbb810f6835d9079 \
  --freeze-commit 8b91b15881f5ffbef1d74c81eaae3f0e3692663f
python experiments/verify_third_results.py /tmp/codeguardian-third-v1.metadata.json
```

| Artifact | Content |
|---|---|
| [Raw histories](../experiments/results/2026-12-03-third-v1.jsonl.gz) | All 2,592 compressed JSONL records, exact commands, streams, actions and snapshots. |
| [Metadata](../experiments/results/2026-12-03-third-v1.metadata.json) | Source/base/freeze/raw identities and controller counts. |
| [Independent verification](../experiments/results/2026-12-03-third-v1-verification.json) | Prefix checks, matched placements, actual overlap and short failures. |
| [Full test output](../experiments/results/2026-12-03-third-v1-tests.txt) | All 638 passing tests. |
| [Execution record](../experiments/results/2026-12-03-third-v1-execution.json) | Commands, observed exits and elapsed times; temporary outputs are identified. |

## Limits and next boundary

Three actor identities and at most three live intervals; C completes without its own pause or interruption; A/B each have one selected pivot; two seed prefixes, three pairs, three finish plans and three insertion opportunities. This is not exhaustive scheduler exploration. Recovery/administration are trusted and failures occur at application boundaries. No general authentication, fairness, host/storage/power durability, database-byte bound or lifetime-work guarantee is established. The reference and abstract model can share conceptual assumptions.

The next verification boundary is a joint-observation witness search that requires one evolving explanation to satisfy all retained snapshots. The present method checks each snapshot separately; neither the stronger method nor arbitrary three-caller correctness is established here.
