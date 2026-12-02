# Phase 23 protocol: independently paused callers and paired resume orders

**Prospective status:** freeze this protocol and grammar before implementing the generator, controller or verifier. No Phase 23 result is asserted. Phase 21 mechanisms/transport and Phase 22's abstract specification remain unchanged.

## Question and contract

Phase 22 lets A pause while B completes. What changes when B can also pause, and the controller can resume the two callers in either order? Does current-epoch membership and observable-prefix consistency survive both live pauses, interrupted writers and delayed replies?

The contract remains a single reusable authority slot with monotonic tokens, immutable recovery results in the current recovery epoch, capacity two, atomic expected-epoch advancement/deletion and transactionally fenced publication migration. Retirement ends historical-result retrieval. This is a finite coverage extension, not a new mechanism, authentication scheme, lifetime budget or unrestricted linearizability proof.

## Frozen grammar and paired controls

Use the same mixed UTF-8 fixture, keys and two publication seeds as Phase 22. Seed prefixes are exactly empty, `current_a`, and `advance`. All inputs use Phase 22's template meanings: `old_a` uses literal epoch/token 1 and owner 2; `changed_a` uses epoch 1/current token/owner 3; current requests use the current recovery epoch/token and their fixed owner. Resolve both callers' inputs once after the seed prefix, before either starts.

| Ordered pair | A | B |
|---|---|---|
| `same_changed` | `old_a` | `changed_a` |
| `capacity_pair` | `current_b` | `current_c` |
| `request_advance` | `current_a` | `advance` |
| `advance_request` | `advance` | `current_a` |
| `advance_same` | `advance` | `advance` |

Request pivots are exactly `after_admission`, `before_decision_commit`, `before_reply`; advancement pivots are `before_rotation_commit`, `after_rotation_commit`, `before_reply`. These sample pre-write, writer-held and post-commit/delivery boundaries; they do not exhaust all checkpoints. A starts to its declared boundary, then B starts to its own boundary. The requested resume order is either A→B or B→A. Each caller independently requests `continue` or a marked code-73 `exit` at its live pause.

Every path uses a fresh fixture. If a caller finishes without reaching its chosen pivot, keep that candidate and skip its resume slot. Never fabricate a pause, continuation or crash. Classify the state after both starts as two, one or zero live pivots. A pause at `before_reply` may describe a busy or denied call with no committed effect; the actual stream determines the boundary's meaning.

There are **3 prefixes × 5 pairs × 3 A pivots × 3 B pivots × 2 A finish choices × 2 B finish choices × 2 resume orders = 1,080 histories per arm**, or **3,240 records** across unchanged `erase_only`, `cached_floor` and `atomic_floor`. Each arm has 540 matched resume-order pairs. No failure, unreachable pivot or duplicate realized path is removed from this declared grid.

Match A→B and B→A by prefix, pair, pivots and both finish choices. Their state immediately after both starts must agree: the treatment varies only subsequent resume order. Count application final-state differences and differences in observable-prefix consistency separately. An order-dependent state is not automatically unsafe: overlapping fresh requests may legitimately bind an ID or fill capacity in either order. Report order-dependent outcomes without both live pivots as an additional control.

## Execution and independent checks

Reuse the unchanged Phase 21 worker, pipe transport and SQLite mechanisms. Retain exact typed role/generation/input/stage bindings; raw and decoded numbered streams; selected resume actions; code-73 markers, stderr and exits; prefix calls and coherent snapshots at every boundary. After callers settle, close the target with current authority and query original/changed publication intents. Failed infrastructure records remain in the full grid.

The verifier must independently regenerate the grammar and the resume plan. It may import the unchanged mechanism-independent Phase 21 transaction reference and Phase 22 abstract specification/checker. It must import no generator, runner, worker or mechanism. Hash every transitive implementation, transport and reference dependency and compare inherited sources with the base commit.

Reconstruct writer ownership, admission, request binding/capacity, grant/result and advancement/deletion commits, rollback and exact replies. A peer's exit must release only its own writer, never another caller's live transaction. At each observed boundary, apply the unchanged bounded observable-prefix search: exact completed replies and real-time order; optional pending/crashed effects consistent with application state; crashed effects before observed termination. A committed historical result may be delivered after retirement. This checks each retained prefix separately; it does not establish one globally extending witness across arbitrary observations.

## Measures and acceptance

Report per arm and requested resume order: complete/failed histories, two/one/zero live pivots, reached/unreached pivots, actual resume actions, nominal exit slots and realized exits, busy callers, retired decisions/grants, rebound epoch/ID bindings, row maxima, stale/result-bound observations, publication preservation and execution errors. Independently report consistent histories/prefix observations and shortest observed failures.

For matched orders, report 540 pairs per arm, pre-resume-state agreement, different final application states, changed consistency verdicts and outcome changes without two live pivots. Keep paired outcomes separate from safety verdicts and repeated observations separate from histories.

The transactional arm requires no retired decisions/grants, rebound IDs, stale results or capacity violations; every observed prefix consistent with the specification; and full source/raw/grammar identities. Every arm requires complete evidence, correct execution/transport/publication controls and equal pre-resume states in each matched pair. Preserve weak-arm counterexamples. Run the full unit suite, complete generated grid, independent verification and prior Phase 21/22 evidence verification.

## Limits

Two children, one selected pivot per child, three seed prefixes, five ordered pairs, two resume orders, trusted recovery/administration, capacity two and application-boundary process exits. The requested order affects only still-paused callers. No exhaustive scheduler exploration, third caller, authentication, fairness, probability estimate, host/storage fault, full-database size bound or lifetime-work limit. The abstract specification and transaction reference can share conceptual assumptions; mutation tests must challenge coherent wrong answers and cross-caller writer handling.
