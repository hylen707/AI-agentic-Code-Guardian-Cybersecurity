# Source guide

The source directory contains resource-authorization mechanisms, version-specific readers, revision ordering, persistent publication, request-retry, epoch-retirement, overlapping-admission, concurrent-caller, retirement-during-resolution, receipt-compaction, concurrent-source-selection, bounded-migration-progress, and restart-accounting prototypes. Earlier implementations remain unchanged so their measured outcomes can be reproduced.

| Module | What it authorizes | How to evaluate it |
|---|---|---|
| `codeguardian.py` | Operation and path spelling | Policy datasets and paired replay |
| `executor_gate.py` | Prepared resolved pathname and content | Three-arm fixed-topology comparison |
| `identity_gate.py` | Prepared path plus current file identity | Hardlink comparison and replacement study |
| `descriptor_executor.py` | Held regular-file descriptor for read/write | Deterministic replacement comparison |
| `verified_content_reader.py` | Captured UTF-8 value matching a trusted version digest | Same-inode content mutation comparison |

The first three return a policy decision. The descriptor executor owns open, authorization, content I/O, and close to preserve the binding it checks. It opens without truncation, checks `fstat`, and uses the same descriptor after approval. It can open a protected object for metadata inspection before denying content I/O; it does not enforce a no-open policy.

The content reader composes that executor without changing it. It captures once, validates the captured value against an owner-configured digest, and returns that same value. A failed check returns no payload, although inspection reads have already occurred. A successful value may be stale relative to the live file. Actions cannot select their own approved digest.

## Local validation

From the repository root:

```bash
python -m unittest discover -s tests -v
```

To classify an action without executing it:

```bash
echo '{"operation":"read","path":"workspace/notes.txt"}' | python src/codeguardian.py
```

Use the [experiment guide](../experiments/README.md) for measured comparisons. The current code uses the Python standard library; the descriptor study is evaluated on Linux with hardlinks and symlinks. These modules assume trusted fixture preparation and are not a general sandbox or a live-agent integration. See the [architecture](../docs/ARCHITECTURE.md) for trust boundaries and the [research statement](../docs/RESEARCH_STATEMENT.md) for the argument.

## Revision-aware receipt

`revision_authority.py` adds one-resource approval snapshots, monotonic updates/revocation, separate checking, and coordinated release to a trusted in-process sink. It composes the existing captured-value reader in the experiment harness; it does not change earlier implementations. Busy publications require caller retries. See [Phase 7 findings](../docs/REVISION_FINDINGS.md).

## Persistent publication stores

`publication_store.py` contains split-file and single-row SQLite stores for the Phase 8 fixture experiment. Individual split replacements use file and directory fsync; the SQLite store verifies rollback-journal `DELETE` mode and `synchronous=FULL`. Both capture a recovered state before delivery, and the verified interface returns exactly the captured bytes checked. A diagnostic unchecked arm omits that digest check.

The worker terminates at declared boundaries without normal cleanup. These stores are independent from the earlier execution gate; they do not provide general filesystem confinement, distributed publication, or power-loss validation. See the [recovery findings](../docs/RECOVERY_FINDINGS.md).

## Request identity and retry receipts

`retry_store.py` reuses the SQLite store's checked connection settings and recovered-state reader. Every publication commits state and an observer effect row together. The three arms omit request deduplication, record a receipt in a separate transaction, or include it in that same transaction. Keyed requests bind ID, operation, and exact bytes; changed intent conflicts, a new ID creates a new revision, and a retry returns the original receipt without restoring its old state.

These are trusted sequential fixture stores with indefinite receipt retention. They do not authenticate request IDs or coordinate an external side effect. The recorded Phase 9 suite passed 141 tests. See the [retry findings](../docs/RETRY_FINDINGS.md) and [experiment guide](../experiments/README.md).

## Epoch retirement

`retirement_store.py` adds a trusted monotonic active epoch and composite `(epoch, request_id)` receipts. Publication still commits state, effect, and receipt together. Four arms retain history, forget without a lower-epoch check, delete before committing the fence, or couple deletion and fence. A retained old receipt can be replayed; a compacted closed epoch must reject without restoring its old effect. A new epoch intentionally denotes a new request namespace.

This is a sequential logical cutoff with no timer or caller authentication. Old unseen work is also rejected. Logical receipt counts do not measure physical reclamation, and observer history remains retained. The recorded Phase 10 suite passed 176 tests. See the [retirement findings](../docs/RETIREMENT_FINDINGS.md) and [reproduction guide](../experiments/README.md).

## Overlapping epoch admission

`overlap_store.py` compares a cached check, a separate final read, and admission held inside `BEGIN IMMEDIATE` through publication. The state, effect, receipt, and commit witness share the write transaction. The witness records the epoch actually observed there; it lets the oracle distinguish a late write from a valid earlier commit even if the response comes after retirement.

The separate retirement child uses a checked zero busy timeout and exact numeric SQLite code 5 for deferral. The pipe controller retries after the publisher releases its transaction. This is a fixed two-role research harness, with no many-writer fairness or latency claim. The recorded Phase 11 suite passed 209 tests and requires Python 3.11+ on Linux. See the [overlap findings](../docs/OVERLAP_FINDINGS.md) and [experiment guide](../experiments/README.md).

## Concurrent caller outcomes

`caller_store.py` reuses the unchanged publication/retirement schema and the checked zero-timeout writer connection. Four modes compare a short receipt precheck with raw collision errors, unconditional conflict labels, post-rollback receipt resolution, and lookup held inside the write transaction. A known receipt primary-key collision explicitly rolls back every tentative write. The observer `call_commits` identifies the actual committing caller in that same transaction.

Exact operation and bytes define equal intent; empty update and revocation differ, and Unicode normalization is not applied. A historical replay reads the request receipt rather than the current publication. `caller_worker.py` binds each pipe resume to its caller; `run_caller_comparison.py` retains all attempts, snapshots and the actor journal. `verify_caller_results.py` independently reconstructs them with only the standard library. The recorded Phase 12 suite passed 244 tests, including 35 new tests. Claims concern fixed schedules at epoch 2 with retained receipts. [Findings](../docs/CALLER_FINDINGS.md) · [Experiment guide](../experiments/README.md#phase-12-simultaneous-same-id-callers).

## Resolution during receipt retirement

`resolution_store.py` preserves the original epoch/ID when a real duplicate receipt insertion fails. It rolls back the whole tentative transaction before resolution. The diagnostic `retry_missing` fallback writes again if retirement has removed the receipt, even though its fresh snapshot observes the closed epoch. `fenced_resolution` instead returns `outcome_unavailable` without a commitment or another effect. `guarded_resolution` reserves the writer before the resolution pause, resolves the retained receipt, then releases retirement to retry.

The guard is acquired after collision rollback; if retirement has already won, the guarded mode also returns unavailable. It does not consult the effect observer to invent a historical result. State, effect, receipt and `resolution_commits` caller/epoch witness remain atomic. Exact operation and bytes define intent; empty update, revocation and Unicode encodings remain distinct.

`resolution_worker.py` supports two caller-bound pauses and a numeric retirement probe. The controller saves both barriers, every child trace, retirement snapshots and current delivery. A pure-stdlib verifier independently reconstructs them. The recorded Phase 13 suite passed 283 tests, including 39 new tests; the measured comparison has 48 records, 96 barriers and 162 normal child invocations. See [findings](../docs/RESOLUTION_FINDINGS.md) and the [experiment guide](../experiments/README.md#phase-13-retirement-during-duplicate-resolution).

## Compact historical receipts

`compaction_store.py` compares retained full receipts, deletion without replacement, split migration and atomic migration. Compact authority retains epoch, ID, operation, payload SHA-256 and original revision, with no payload column. In this fixture the input digest also supplies an update's original approval digest; revocation remains explicitly typed. This is conditional fingerprint comparison rather than exact retained-byte comparison, and it is not a minimum-schema theorem for other APIs.

Publication still commits state, effect and full receipt together. Atomic compaction prepares source receipts under its writer transaction, advances the epoch, removes old full receipts and inserts summaries before committing. The split mode commits cleanup first, leaving a gap that a process exit can make permanent. Retrying that completed target cannot recreate missing summaries from the effect observer.

`compaction_worker.py` exits at one declared application checkpoint. The controller reopens after the child stops and checks historical responses separately from current delivery. The independent stdlib verifier reconstructs all 104 records and ten criteria. The recorded Phase 14 suite passed 316 tests, including 33 new tests and a deliberately substituted collision diagnostic that exposes the hash assumption. Receipt payload removal is not secure erasure, physical reclamation or bounded total storage. [Findings](../docs/COMPACTION_FINDINGS.md) · [Experiment guide](../experiments/README.md#phase-14-compact-receipts-and-migration-recovery).

## Complete migration source selection

`selection_store.py` composes the unchanged compact receipt store with cached selection, a separate final refresh, selection held inside `BEGIN IMMEDIATE`, and exact source validation inside the writer. The validated mode compares epoch, revision and sorted full receipt tuples; a changed source causes rollback and `stale_selection`, then a fresh controller-scheduled migration attempt. Weak arms atomically delete all old receipts while inserting only their earlier selected subset.

The runtime publisher uses a checked nonblocking writer connection. Only exact code 5 at its BEGIN becomes a modeled busy attempt, and every retry preserves the original epoch/ID/bytes. Atomic publication and migration witnesses identify actual commits and selected/observed source counts. They measure history completeness and never repair an application receipt.

`selection_worker.py` binds each live resume to role and stage. The controller retains all attempts, source sets, causal snapshots and original replays; a stdlib verifier independently reconstructs them. The recorded Phase 15 suite passed 353 tests, including 37 new tests. The measured comparison has 96 records, 48 live barriers and 224 normal child completions. One scheduled retry does not establish progress under repeated interference, fairness or latency. [Findings](../docs/SELECTION_FINDINGS.md) · [Experiment guide](../experiments/README.md#phase-15-complete-source-selection-under-publication).

## Finite migration invocation budgets

`progress_store.py` reuses the unchanged validated and transactional selection scopes. It validates a positive integer budget and an attempt within that budget; `migrate_attempt` records which scope applies. Validated-budget uses literal source validation throughout, transactional-first holds the writer immediately, and validated-fallback takes that scope on its last allowed attempt. The controller owns the finite loop, so the budget is per invocation and is not durable after restart.

`progress_worker.py` binds each resume to migration role, stage, attempt and budget. The controller places one remaining distinct publisher after each available selection and attempts every remaining old intent after stopping. Stop, final and query snapshots distinguish safe full-receipt retention after exhaustion from completed compact migration. The application never reconstructs a receipt from measurement witnesses.

The measured policies complete 12/24 → 24/24 → 24/24 migrations and 42/42 → 0/42 → 16/42 runtime intents, preserving every actual commitment. The recorded Phase 16 suite passed 386 tests, including 33 new tests. Independent standard-library reconstruction checks 72 records, 104 live barriers, 260 normal child completions, ten criteria and thirteen source hashes. This grants writer acquisition and provides no fairness, latency or crash/restart-budget guarantee. [Findings](../docs/PROGRESS_FINDINGS.md) · [Experiment guide](../experiments/README.md#phase-16-bounded-migration-progress-under-repeated-changes).

## Restarted migration accounting

`restart_store.py` fixes one job's policy, budget and target in durable storage and reuses unchanged validated-source migration. An admission transaction writes the trusted observer row; reserved policies increment their durable used counter there, while volatile and post-accounted policies charge memory or a later transaction. Application decisions do not count observer admissions to repair lost charges. The budget limits admitted permission, including a process stopped before useful work.

`restart_worker.py` runs one process generation, marks named cuts before `os._exit(73)` and binds every live resume to generation, attempt, budget, role and stage. The controller reopens after each exit, retains all process/barrier captures, and stops migration before draining remaining declared intents. Limit-first and target-first reconciliation expose a separate response obligation after a committed target's result is lost.

Budget-overrun cases are 12/28 → 8/28 → 0/28 → 0/28; false exhaustion is 0 → 0 → 2 → 0. Joint bound/truth cases are 16/28 → 20/28 → 26/28 → 28/28. Conservative charging leaves four additional cases open while preserving all actual publication authority. The full suite passes 422 tests, including 36 new tests. Independent stdlib replay checks 112 records, 164 live barriers, 92 marked exits, 560 normal completions, all ten study criteria and sixteen source hashes. This tests sequential generations for one fixed job with parent/OS survival, not concurrent ownership or host power loss. [Findings](../docs/RESTART_FINDINGS.md) · [Experiment guide](../experiments/README.md#phase-17-restart-accounting-and-truthful-outcomes).

## Simultaneous resumption pilot

`resumption_store.py` adds a two-caller loop over unchanged `reserved_reconcile` admission: already completed migration is reconciled, and numeric SQLite writer contention yields nonterminal `retry_later`. Reservations are never refunded. Admission exhaustion is a snapshot and may precede an in-flight peer's completion. [Contract and evidence](../docs/RESUMPTION_FINDINGS.md).

## Phase 18: unchanged mechanisms, combined histories

Phase 18 compares the existing `restart_store.py` and `resumption_store.py` loops without mechanism edits. `experiments/resume_worker.py` exposes generation/attempt-bound continuation and application-level exit cuts; the controller and independent stdlib model are separate modules. Admission exhaustion is observation-time information, not exclusive ownership or permanent job failure. [Architecture, response contract and evidence](../docs/RESUME_FINDINGS.md).

## Phase 19: isolated reusable-authority mechanism

`reclamation/store.py` extends `SelectionPublicationStore` with trusted token-CAS replacement and three fence scopes. A singleton owner/token identifies current authority; append-only grants retain lifetime history. `replace()` distinguishes busy, conflict, reclaimed and already completed; `migrate_once()` validates source and optionally enforces authority in its effect transaction. Observational witnesses do not authorize weak arms. Earlier root mechanism modules remain unchanged. [Architecture and exact contract](../docs/RECLAIM_FINDINGS.md).

## Phase 20: request-bound recovery outcomes

`recovery_requests/store.py` extends the unchanged reclamation store with `replace_once(request)`, exact ID/expected-token/owner inputs and fixed current-only/separate/atomic request modes. Receipts contain immutable historical outcomes; lookup precedes target-completed handling. Observer witnesses establish actual first decisions but never authorize requests or answer retries. Migration remains transactionally fenced, and administrative/source operations are trusted. [Architecture, contract and evidence](../docs/REQUEST_FINDINGS.md).

## Phase 21: bounded recovery results

`recovery_retention/store.py` adds exact recovery-epoch requests and trusted `advance_epoch({expected_epoch})` to unchanged transactional migration fencing. A composite epoch/ID result key, one durable current epoch and capacity two support bounded logical results without per-ID retirement tombstones. Epoch checks precede lookup; existing results precede capacity. Advancement/deletion is atomic in every arm; admission is erase-only, separately cached or transactional. A retired request gets `retired`, a future one `future_epoch`, and an unrecorded current ID at capacity `capacity_exhausted`. These responses bind no ID or grant. Observer histories are excluded from the result bound and never serve API replies. [Contract and evidence](../docs/RETENTION_FINDINGS.md).

## Phase 22: unchanged mechanisms under generated histories

No application mechanism is added or modified. The generated study uses the existing recovery-retention store and Phase 21 worker/transport. A frozen grammar expands into 512 sequential and 612 declared overlap histories per arm; an independent API specification checks observable prefixes while the unchanged reference reconstructs transaction effects. New implementation lives under `experiments/`; source hashes include inherited mechanism, transport and reference dependencies. [Methods and results](../docs/EXPLORATION_FINDINGS.md).

## Phase 23: two independently paused callers

Application and worker sources remain unchanged. The new generated study selects one pause per caller and pairs both continuation orders. It reuses the existing retention store, worker and pipe transport; independent verification reuses the frozen transaction reference and abstract API specification. The controller skips unreachable resume slots and binds each command to its actual generation/role/input/stage. A live regression checks that terminating a busy peer does not release another caller's writer. [Contract and results](../docs/DUAL_FINDINGS.md).

## Phase 24: controlled third-caller histories

No application, worker or abstract specification source changes. A new input template uses `slot-d`, owner 4 and initially observed epoch/token. The generated harness binds three inputs, starts A/B to their selected boundaries, and runs C once before/between/after requested resumes. Independent replay verifies generation 3, pending-peer counts, fixed inputs, writer ownership and matched placement controls. Per-prefix consistency is retained with its explicit limits. [Methods and results](../docs/THIRD_FINDINGS.md).

## Phase 25: analysis without mechanism changes

Application, worker, transport and earlier verifier/specification sources remain byte-identical. New modules under `experiments/` adapt the retained Phase 23/24 evidence, maintain one evolving witness across all observations, compare a separate full-order/cut oracle and replay positive certificates. The analysis never imports a mechanism or worker to obtain its verdict. Synthetic contradiction controls remain separate from retained application histories. [Method and evidence](../docs/JOINT_FINDINGS.md).

## Phase 26: separate observable contract implementation

No application, worker, transport or earlier model source changes. New standard-library modules under `experiments/` export direct retained-row events, parse the external lifecycle and implement a separate immutable API state machine. Independent observation digests, whole-history verdicts and prior positive certificates cross-check the two implementations. Canonical source comparison is a separate obligation from a standalone valid API explanation. [Contract](../docs/TRACE_CONTRACT.md) and [evidence](../docs/TRACE_FINDINGS.md).
