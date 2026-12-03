# Phase 24 protocol: a third caller at controlled insertion points

**Prospective status:** freeze this protocol and grammar before implementing the generator, controller or verifier. No Phase 24 outcome is asserted. Application, worker, transport, transaction reference and abstract API specification remain unchanged.

## Question and contract

Phase 23 independently pauses two callers. What happens when a third caller runs while those calls are still pending, after one requested resume slot, or after both? Can placement change observed safety even when all three inputs and the state before insertion opportunities are held fixed?

Retain the current recovery-epoch contract: exact request binding/results within the current epoch, two logical result rows, monotonic authority, atomic expected-epoch advancement/deletion and fenced publication migration. Retirement ends old-result retrieval. This study extends a finite grammar; it does not establish arbitrary three-caller correctness or a complete scheduler search.

## Frozen grammar

Use the prior mixed UTF-8 fixture and two publication seeds. Seed prefixes are exactly empty or `current_a`. Pair templates retain Phase 22 meanings. `current_d` is a new input template using key `slot-d`, owner 4 and the current recovery epoch/token; it does not add a storage mechanism. A, B and C inputs are all resolved once after the seed prefix, before A starts.

| Dimension | Frozen choices |
|---|---|
| A/B pair | `capacity_pair`: `current_b`/`current_c`; `request_advance`: `current_a`/`advance`; `advance_request`: `advance`/`current_a`. |
| A/B request pivot | `after_admission`, `before_reply`. |
| A/B advancement pivot | `before_rotation_commit`, `before_reply`. |
| A/B finish plan | Both continue; A exits/B continues; A continues/B exits. |
| Requested resume order | A→B, B→A. |
| C operation | `current_d`, `advance`. |
| C insertion | Before both requested resume slots; between the slots; after both slots. |

A starts to its boundary, then B starts to its own boundary. C uses generation 3 and requests no pause or marked exit: it runs once to completion at its chosen insertion point. A/B resume only if still paused. A skipped requested slot still counts as an insertion boundary, so realized placements can collapse when a pivot is unreachable. Record the actual number of pending A/B callers at C invocation: zero, one or two. Only the last case establishes three simultaneously live call intervals.

The grammar contains **2 prefixes × 3 pairs × 2 A pivots × 2 B pivots × 3 finish plans × 2 resume orders × 2 C templates × 3 placements = 864 histories per arm**, or **2,592 records** across unchanged `erase_only`, `cached_floor` and `atomic_floor` treatments. Each placement has 288 histories per arm. Match the three placements by every other dimension, yielding **288 matched placement triples per arm**. Keep every unreachable pivot, skipped slot and infrastructure failure in the declared grid.

## Controlled placement comparisons

The state immediately after both A/B starts and all three bound inputs must agree within each matched triple. Only subsequent C placement varies. Compare final application states, per-caller returned answers (including absent replies after exits) and observable-prefix consistency separately. A changed capacity winner, busy result or successful advancement can be valid; an order-dependent result is not automatically unsafe.

Report matched triples that contain a three-live-call placement, and verdict changes even when no placement has two pending peers. Do not require outcome differences to involve three live calls: with skipped or completed peers, insertion may still change a remaining pending call's context. Do not treat declared three-caller candidates as if all three were simultaneously pending.

## Execution and independent checking

Fresh disposable SQLite fixtures, existing worker/pipe bindings and application-boundary code-73 cuts are retained. Preserve prefix calls, exact commands, numbered raw/decoded streams, actual resume actions, C's pending-peer count, stderr/exit status and coherent snapshots. After all children settle, close the publication target with current authority and query original/changed publication intents.

Independently regenerate the grid and adaptive action plan. The verifier may import the unchanged mechanism-independent transaction reference and abstract-prefix checker through Phase 23's verifier; it must import no generator, runner, worker or mechanism. Explicitly hash every transitive source dependency and compare inherited source with the base commit.

Reconstruct writer ownership, request binding/capacity, commits/deletion, rollback and exact replies for generations 1, 2 and 3. A peer's exit releases only its own writer. C may encounter that live writer, fill the remaining result slot, resolve a duplicate decision or advance the epoch. Bind C's input to the pre-start snapshot rather than refreshing it at insertion time. Check every retained prefix under the unchanged sequential API specification, exact replies and invocation/response order; pending/crashed effects are optional only if state permits, and crashed effects precede observed termination. These are separate prefix checks, not one globally extending witness across all observations.

## Measures and acceptance

Report per arm and C placement: declared/completed/infrastructure histories; A/B realized pivots, actual resumes, nominal/actual exits; C invocations with two/one/zero pending peers; C busy/retired/recorded outcomes and grants; all child/parent counts; retired decisions/grants, rebound IDs, stale/result-bound observations; target closure, publication preservation and execution errors. Independently report consistent histories/prefix observations and short failures.

For each arm, retain 288 complete matched triples, pre-insertion/input agreement, final-state differences, answer differences, changed consistency verdicts, three-live-call realization and verdict changes without such realization. Keep those units separate.

Acceptance requires complete raw/source/freeze/grammar identities; correct execution and publication controls in every treatment; all matched triples complete with equal control state/inputs; and no retired decisions/grants, rebound IDs, stale rows, result-bound violations or inconsistent observed prefixes in the transactional treatment. Preserve weak-arm counterexamples. Run the complete unit suite, full generated grid, independent verification and prior Phase 22/23 evidence verification.

## Limits

Three caller identities; at most three live intervals; C unpaused and uninterrupted; two A/B pivot choices per role; no both-exit plan; two seed prefixes; three A/B pairs and three insertion opportunities. The grammar is not exhaustive. No authentication, fairness, probability estimate, host/storage/power fault, total database-byte bound, lifetime-work limit or general linearizability proof. Observer and abstract models can share conceptual assumptions; mutation tests must challenge C identity, frozen inputs, insertion plans and coherent wrong replies.
