# Changelog

This record tracks implemented changes and their validation in reverse chronological order. The [research log](RESEARCH_LOG.md) records questions, decisions, and interpretation. Older entries retain what was known at the time.

Do not record a planned feature as completed, and do not describe a test as passing unless it has actually been run and its output checked.

## 2026-12-09 — External trace lifecycle, separate API machine and source binding

- Froze the Phase 26 protocol, normative contract, manifest and thirty exact controls at `952ec039c9881a9ab27fffeb094f8d4eaf74159b` before implementation. Preserved inherited source and evidence bytes.
- Exported all 5,832 retained histories directly into ordered API/snapshot events. A separate immutable transition implementation agrees with every earlier verdict and observation digest; all 5,160 positive retained certificates replay. No new retained discrepancy was found. Coherent omission/rewrite controls pass standalone consistency and fail source comparison.
- All 705 tests passed, including 34 new regressions. Independent recomputation passes all six criteria and revalidates Phase 25 plus the original corpora. Schema errors, semantic contradictions, benign formatting and source-binding changes have distinct outcomes. [Findings and reproduction](TRACE_FINDINGS.md).

## 2026-12-07 — Joint observation witnesses on retained evidence

- Froze the Phase 25 analytical protocol, pinned corpus manifest and twelve abstract controls at `3c868f988ab2007ec5c610e58e22d9cd5ce1b088` before implementing the new algorithms. Preserved inherited mechanism, worker, transport, verifier/specification and raw evidence bytes.
- Reanalyzed 5,832 known Phase 23/24 histories without adding mechanism executions. Added an evolving frontier, independent full-order/cut oracle and certificate replay. Transactional admission has 1,944/1,944 joint witnesses; all 5,160 positive histories have valid certificates. No additional retained failures; both planned synthetic local/joint gaps are detected.
- All 671 tests passed, including 33 new regressions. All six analytical criteria pass, both original corpora revalidate, and every retained history/control has algorithm agreement. [Findings and reproduction](JOINT_FINDINGS.md).

## 2026-12-03 — Controlled third-caller insertion

- Froze the Phase 24 protocol and grammar at `8b91b15881f5ffbef1d74c81eaae3f0e3692663f` before implementation. Added third-caller generation, control and verification while preserving inherited mechanism, worker, transport and specification sources.
- Retained 2,592 histories and 288 matched placement triples per treatment. All three inputs are bound before A starts; C runs before/between/after requested resumes. Transactional admission satisfies all 864 histories and 8,856 observed prefixes. Actual pending peers and outcome/verdict differences have separate counts.
- All 638 tests passed, including 30 new regressions. Six independent criteria pass and prior Phase 22/23 evidence verifies unchanged. Source/raw/freeze identities, generation-3 actions, unmatched evidence and failure retention are checked. [Findings and reproduction](THIRD_FINDINGS.md).

## 2026-12-02 — Independently paused callers and paired resume order

- Froze the Phase 23 protocol and grammar at `09b13b87a2734f42811079d6c5e395e931b4ef5d` before implementation. Added two-pivot generation, control and verification while retaining inherited mechanisms, worker, transport and abstract specification unchanged.
- Retained 3,240 histories and 540 matched continuation-order pairs per treatment, with equal pre-resume states. Transactional admission satisfies all 1,080 histories and 9,840 observations. Paired analysis distinguishes unsafe cached admission from a valid capacity winner change.
- All 608 tests passed, including 27 added regressions and live cross-caller writer checks. Six independent criteria pass; prior Phase 21/22 evidence verifies unchanged. Reached pivots, nominal exits, actual exits and per-prefix checks retain explicit limits. [Findings and reproduction](DUAL_FINDINGS.md).

## 2026-11-23 — Generated recovery histories and observable-prefix checks

- Froze the Phase 22 protocol and finite grammar at `72ec18deca46756349e3cad33a640432058f3d6b` before implementation. Added generation, a controller and an abstract history checker; inherited mechanism, transport and independent reference sources remain unchanged.
- Recorded all 3,372 histories. Transactional admission explains 1,124/1,124 histories and 9,458/9,458 observations. Cached admission passes all 512 sequential histories but fails seventeen overlap candidates, with ten retired grants. All treatments remain within two result rows in this grammar.
- All 581 tests passed, including 27 new regressions. Five independent criteria pass; prior Phase 20/21 evidence still verifies. The run retains 3,672 children, 1,620 realized pivots, 810 marked exits and 216 unreached candidates. Finite generation does not establish arbitrary-history correctness or exhaustive scheduler coverage. [Findings and reproduction](EXPLORATION_FINDINGS.md).

## 2026-11-21 — Bounded recovery results and transactional retirement

- Froze the Phase 21 protocol and 32-case manifest at `81dbcb23b64ed3001abb4f68057d7cfe9a64a943` before implementation. Added an isolated namespaced result store, capacity two, trusted expected-epoch advancement/deletion and erase-only/cached/transactional admission; inherited sources remain unchanged.
- Retained 96 case/arm histories. Retired-epoch grants are 34 → 4 → 0; maximum result rows are 10 → 2 → 2. Both guarded arms reject 376/376 later retired queries, yet cached admission still grants authority to in-flight retired requests. The atomic arm has no stale result snapshots or bound violations.
- All 554 tests passed, including 37 new regressions. Independent stdlib reconstruction checks six criteria, 516 children, thirty marked exits, sixty barriers and 2,400 parent API queries. Phase 18–20 retained evidence still verifies. The bound concerns logical application results, excluding append-only witnesses/grants and storage bytes. [Findings and reproduction](RETENTION_FINDINGS.md).

## 2026-11-20 — Interrupted recovery requests and original outcomes

- Froze the Phase 20 protocol and 24-case manifest at `d2ffbb5de6d9bec79a2a70273510ee338c9e28b9` before implementation. Added current-only, separate-receipt and atomic decision/result treatment in an isolated module; inherited fencing/publication mechanisms remain unchanged.
- Recorded 72 case/arm histories. Original-result probe correctness is 0/60 → 36/60 → 60/60; grants not justified by the ID's first decision are 4 → 2 → 0. Separate receipts produce 32 false historical answers despite every arm closing 24/24 targets and replaying 48/48 publication originals.
- All 517 tests passed, including 31 new regressions. Independent stdlib replay checks five criteria, source/raw/freeze identities, 174 child processes, 36 marked exits, sixty bound barriers and 360 parent recovery probes. Historical replies do not restore old authority; retained receipts and job-local IDs bound the claim. [Findings and reproduction](REQUEST_FINDINGS.md).

## 2026-11-18 — Reusable authority and stale-holder fencing

- Froze the Phase 19 protocol and 20-case manifest at `ea005ce0a6c26e01ba90a4271900663407acd5b0` before implementation. Added an isolated reclamation store with monotonic grants, expected-token replacement, cached/separate/transactional checks and migration-time authority witnesses. Earlier mechanism modules and evidence remain unchanged.
- Recorded 60 case/arm histories: invalid migration effects 10/20 → 2/20 → 0/20. Every arm closes 20/20 targets and supports 42/42 historical originals. Transactional checks postpone six recovery calls and create fourteen replacement grants, versus four blocked calls and sixteen grants in each weaker arm.
- All 486 tests passed, including 31 new regressions and typed live/recorded binding checks. Independent stdlib replay verifies the full grid, frozen/base/source/raw identities, 120 child processes, twelve marked exits and 54 live barriers. Prior Phase 18 and pilot evidence still verify. Reusable capacity is explicitly separate from a cumulative attempt/work limit. [Findings and reproduction](RECLAIM_FINDINGS.md).

## 2026-11-18 — Overlapping resumption with exits and source changes

- Froze the Phase 18 protocol and 32-case manifest at `f87c4a11609b02a8660b4be7358cb1fc70880cec` before implementing the harness. Existing mechanism source remains byte-identical to base `9f7621a`.
- Added bound child generations, live continuation/exit commands, marked code-73 cuts, per-boundary snapshots and an independent stdlib model of reservation, selection, writer ownership, commit/rollback and replies.
- Recorded 64 case/arm histories: original caller errors 12/64 → 0/64, ten explicit retry replies, no budget overruns, and final closure 22/32 for both arms. Each arm preserves 76/76 actual historical originals; two justified exhaustion observations precede peer completion. Ten open cases retain fourteen consumed slots per arm.
- All 455 tests passed, including 25 new regressions. Independent replay matches every counter and four criteria, verifies frozen/base/source/raw identities, and validates 256 child processes, 44 marked exits and 92 bound barriers. [Findings and reproduction](RESUME_FINDINGS.md).

## 2026-11-17 — Simultaneous resumption pilot

- Added a separate reconciled caller loop over Phase 17's unchanged durable admission ledger. Already migrated targets are accepted; numeric writer contention returns nonterminal `retry_later`; other storage failures remain errors.
- Recorded 14 exploratory case/arm observations across seven two-process schedules per arm. Original caller exceptions are 3/14 for the baseline and 0/14 for the intervention, with two explicit retry replies. Both arms preserve the attempt bound and seeded historical reply in 7/7 cases; two post-overlap callers per case observe completion.
- All 430 tests passed on Linux/Python 3.14.4, including eight added regressions. The retained test log includes SQLite connection warnings. An independent stdlib structural/outcome checker validates the declared grid, reservations, barriers, closure, effects, history, and raw/source hashes. This post hoc pilot has no prospective protocol freeze and is separate from the seventeen completed stages. [Findings and reproduction](RESUMPTION_FINDINGS.md).

## 2026-11-11 — Migration budget and outcome continuity after restart

- Froze the restart protocol and 28-case manifest at `948e246274c57df29419f16ab3e1281f3c31d462` before Phase 17 implementation and measurement.
- Added fixed-job volatile, post-accounted and reserved counters; limit-first versus target-first recovery; marked generation-bound worker cuts; source-change/restart control; an independent stdlib verifier; and 36 regression tests. Earlier implementation and retained evidence bytes remain unchanged.
- Recorded 112 observations. Budget-overrun cases are 12/28 → 8/28 → 0/28 → 0/28. Limit-first recovery falsely reports two completed targets as exhausted; target reconciliation avoids that error. Joint bound/truth cases are 16/28 → 20/28 → 26/28 → 28/28. Conservative reservation leaves four additional cases open, with all actual publication history supported.
- All 422 tests passed. Independent replay matched every counter and ten diagnostic criteria, input/sixteen source hashes, 164 strict live barriers, 92 marked code-73 exits, 560 normal child completions and 652 processes, with zero unexpected infrastructure errors.
- Updated the overview, research argument, evidence index, architecture, study map, limits and reproduction guide. Admission permission, actual closure, terminal truth and useful work remain separate; fixed-job sequential generations and parent/OS survival bound the claim. [Findings and evidence](RESTART_FINDINGS.md).

## 2026-11-10 — Bounded migration progress under repeated publication

- Froze the progress protocol and 24-case manifest at `1c6328e80c8ef5ee07c00eb5bca447e958e44a71` before Phase 16 implementation and measurement.
- Added finite invocation policies over unchanged validated/transactional selection, numbered role/stage/budget-bound child barriers, repeated-source-change control, a stdlib independent verifier and 33 regression tests. Earlier implementation and retained evidence bytes remain unchanged.
- Recorded 72 observations with equal 42-intent runtime denominators per policy. Migration completes 12/24 → 24/24 → 24/24 and publication completes 42/42 → 0/42 → 16/42. Validated-only exhausts twelve cases without losing full authority; fallback finishes under the granted writer order and refuses 26 old intents. All actual committed originals remain supported.
- All 386 tests passed. Independent reconstruction matched every counter and ten criteria, input/thirteen source hashes, 104 strict live barriers and 260 normal child completions, with zero unexpected infrastructure errors.
- Updated the overview, research argument, evidence index, architecture, study map, limits and reproduction guide. Safe retention, completed compaction and useful publication remain separate. Per-invocation budgets, granted writer acquisition and absent restart/fairness/latency guarantees are explicit. [Findings and evidence](PROGRESS_FINDINGS.md).

## 2026-11-07 — Complete source selection under publication

- Froze the selection protocol and 24-case manifest at `07f99a5c57bb06984d683db99e92128d7605187c` before Phase 15 implementation and measurement.
- Added cached, separately refreshed, transactional and literally validated source scopes; atomic publication/migration witnesses; role-bound child barriers; a real-process controller; a stdlib independent verifier; and 37 regression tests. Earlier implementation and retained evidence bytes remain unchanged.
- Recorded 96 observations. Missing committed receipts are 8 → 4 → 0 → 0 across eight source gaps. Old work completes 14/20 → 14/20 → 6/20 → 14/20; supported original replays among actual commitments are 6/14 → 10/14 → 6/6 → 14/14. Validated selection detects eight stale sources, preserves the open source and completes every fresh migration retry. Transactional selection instead refuses old work after closure.
- All 353 tests passed. Independent reconstruction matched every counter and ten criteria, checked input/twelve source hashes, and confirmed 48 live barriers plus 224 normal child completions with zero unexpected errors. Current state remains coherent in all modes, including history-loss cases.
- Updated the overview, research argument, evidence index, architecture, study map, limits and reproduction guide. Fixed actor order, controller-scheduled retries, trusted observers, compact hash assumptions and absent fairness/performance claims remain explicit. [Findings and evidence](SELECTION_FINDINGS.md).

## 2026-11-06 — Compact receipts and interrupted migration

- Froze the compaction protocol and 26-case manifest at `89902786509e97cfe8d4f24f02cde0457acda0e8` before Phase 14 implementation and measurement.
- Added retained, dropped, split-summary and atomic-summary modes; typed compact authority; a checkpoint-exit worker; a recovery/follow-up controller; an independent stdlib verifier; and 33 regression tests. Earlier implementation and retained evidence bytes remain unchanged.
- Recorded 104 observations. Original replays are 20/20 → 12/20 → 12/20 → 20/20; changed-intent conflicts 4/4 → 0/4 → 4/4 → 4/4. Equal drop/split totals hide cleanup/summary-gap availability 8/8 → 8/8 → 0/8 → 8/8. Atomic migration preserves original outcomes and removes old full receipt payload rows after completion under a stated typed-hash assumption.
- All 316 tests passed. Independent reconstruction matched every counter and ten criteria, checked input/nine source hashes, and confirmed 64 declared exits plus 40 normal child completions with zero unexpected errors. All modes prevent another known-request effect and preserve current policy.
- Updated the research argument, overview, evidence index, study map, architecture, limits and reproduction guide. Digest comparison, growing retained record counts, surviving publication bytes and application-level fault boundaries remain explicit. [Findings and evidence](COMPACTION_FINDINGS.md).

## 2026-11-05 — Receipt retirement during duplicate resolution

- Froze the resolution protocol and sixteen-case manifest at `48a87f6b3103339d67906253c4486fcf660a84c2` before Phase 13 implementation and measurement.
- Added diagnostic missing-receipt retry, fenced unavailable response and guarded original-receipt resolution; an atomic caller/epoch observer; a two-barrier caller/retirement worker; a controller; an independent stdlib verifier; and 39 regression tests. Earlier implementation and evidence bytes remain unchanged.
- Recorded 48 case/mode observations. Across twelve gaps, extra shared effects are 12/12 → 0/12 → 0/12; safe terminal results are 0/12 → 12/12 → 12/12; original outcomes remain available 0/12 → 0/12 → 12/12. Fenced lookup loses twelve original replies; guarded lookup defers twelve retirements and completes every retry. Both safe modes preserve all four later policies under their declared orderings.
- All 283 tests passed. Independent reconstruction matched every counter and all ten criteria, checked the input/eleven source hashes, and confirmed 96 barriers, 162 normal child invocations and zero unexpected infrastructure errors. Tests also cover closure winning before guard acquisition and fabricated historical responses after evidence loss.
- Updated the research argument, overview, evidence index, study map, architecture, limits and reproduction guide. The guard's earlier acquisition gap, compact historical summaries, arbitrary caller populations, performance and crash behavior remain explicit boundaries. [Findings and evidence](RESOLUTION_FINDINGS.md).

## 2026-11-05 — Correct outcomes for both same-ID callers

- Froze the caller protocol and sixteen-case manifest at `628df4caa665e0724eba498769bf754bc1725522` before Phase 12 implementation and measurement.
- Added four collision/lookup modes, an atomic committing-caller observer, a caller-bound pipe worker, a real-process controller, a pure-stdlib independent verifier and 35 regression tests. Previous implementation, frozen design and raw evidence bytes are preserved.
- Recorded 64 case/mode observations: one shared effect 15/15 in every mode, but correct shared-overlap caller pairs 0/12 → 6/12 → 12/12 → 12/12. Twelve final storage errors and six false identical conflicts remain negative outcomes. Post-rollback receipt resolution and transactional lookup both preserve original historical replies and all later state.
- All 244 tests passed. Independent reconstruction matched every counter and all ten criteria, checked the input and eleven source hashes, and confirmed 52 forced overlaps, twelve serial records, 157 normal child invocations and zero unexpected infrastructure errors.
- Updated the research argument, overview, evidence index, study map, architecture, limits and reproduction guide. Epoch 2 and retained receipts bound the claim; retirement during resolution, many-caller fairness, latency and crash behavior remain open. [Findings and evidence](CALLER_FINDINGS.md).

## 2026-11-05 — Epoch admission under overlapping retirement

- Froze the overlap protocol and 16-case manifest at `db733eef02c79176e2fbd2e241c3bce20410ae19` before Phase 11 implementation and measurement.
- Added cached, separate-recheck, and transactional admission scopes, an atomic commit witness, publisher/retirer child roles, a strict pipe-barrier controller, an independent actor/witness verifier, and 33 regression tests. Earlier implementations and retained evidence remain unchanged.
- Recorded 48 case/mode observations: invalid old effects 4/4 → 2/4 → 0/4; valid old commits 6 → 6 → 10; old denials 2 → 4 → 2. The transactional mode defers six retirements and completes all scheduled retries. Every mode completes four current controls and both postcommit historical-response cases.
- All 209 tests passed. The independent verifier matched all counters and ten criteria, checked the input and nine source hashes, and confirmed 24 forced overlaps plus 24 controls, 106 normal child invocations, and zero infrastructure errors.
- Updated the overview, research argument, evidence index, study map, architecture, limits, and reproduction guide. The current full suite/latest study requires Python 3.11+ on Linux for numeric SQLite error metadata and pipe selectors. Fixed two-role schedules do not establish fairness, latency, many-writer histories, or crash safety. [Findings and evidence](OVERLAP_FINDINGS.md).

## 2026-11-04 — Receipt retirement and epoch boundaries

- Froze the retirement protocol and 20-case manifest at `b6e1c712648f7f0225fe236238badddf30b9e41d` before Phase 10 implementation and measurement.
- Added four SQLite retention/retirement arms, a child retirement worker, an ideal epoch/intent runner, an independent effect-prefix/layout verifier, and 35 regression tests. Earlier implementations and measured artifacts remain unchanged.
- Recorded 80 case/arm observations: known late-request duplicate cases 0/10 → 6/10 → 2/10 → 0/10; later policy preserved 10/10 → 4/10 → 8/10 → 10/10. Atomic retirement removes old receipts and rejects closed-epoch requests; six original historical replies become unavailable. The retaining arm preserves both later policy and all ten original replies.
- All 176 tests passed. The independent verifier matched every counter and twelve criteria, checked the manifest and eight source hashes, and confirmed 32 declared exits plus 48 normal retirements with zero infrastructure errors.
- Updated the overview, research argument, evidence index, study map, architecture, limits, and reproduction guide. The experiment uses trusted logical epochs and one sequential writer; clock-based expiry, caller authentication, physical reclamation, and simultaneous publication/retirement remain outside scope. [Findings and retained evidence](RETIREMENT_FINDINGS.md).

## 2026-11-03 — Request identity and atomic publication receipts

- Froze the retry protocol and 20-case manifest at `1b7152561029c22f9bc04ba7568937b01a3fe2e2` before Phase 9 implementation and measurement.
- Added a SQLite request publisher with unkeyed, separate-receipt, and atomic-receipt arms, a terminating child worker, an ideal request-model runner, an independent effect-prefix verifier, and 30 regression tests. Earlier storage code is reused unchanged.
- Recorded 60 case/arm observations: successful same-intent retries 2/12 → 10/12 → 12/12; retry cases with extra effects 10/12 → 2/12 → 0/12. All final state pairs remain coherent. Both keyed arms reject changed intent, accept new IDs with identical payload, and preserve later updates/revocations when returning old receipts.
- All 141 tests passed. The independent verifier matched every counter and all ten criteria, checked the manifest and seven source hashes, and found zero infrastructure errors across 24 declared exits and 36 normal first publications.
- Updated the overview, research argument, study map, architecture, limits, evidence map, and reproduction guide. Claims concern retained IDs and one trusted sequential database namespace; receipt retirement, simultaneous requests, external effects, and host power loss remain outside scope. [Findings and evidence](RETRY_FINDINGS.md).

## 2026-11-02 — Coupled publication and restart recovery

- Froze the recovery protocol and 19-case manifest at `b9f4d344f6589a0069b39f02bc9552517b06cacd` before Phase 8 implementation and measurement.
- Added split-file and single-row SQLite stores, a child publisher with declared process-exit cuts, a three-arm runner, an independent raw-artifact verifier, and 26 regression tests.
- Recorded 57 case/arm observations: coherent states 17/19 → 17/19 → 19/19; invalid deliveries in two update gaps 2/2 → 0/2 → 0/2; valid reads 13/15 → 13/15 → 15/15. Every arm recovered four acknowledged and four committed-but-unacknowledged publications and denied all four committed revocations.
- All 111 tests passed. The independent verifier matched all counters and 11 criteria, checked the manifest and six source hashes, and found zero infrastructure errors. Earlier implementation, protocols, inputs, and measured artifacts are retained unchanged.
- Updated the README, study map, architecture, evidence index, limits, and reproduction guide. Scope is deterministic process termination while the OS and parent survive; no power-loss or exactly-once retry claim is made. [Findings and evidence](RECOVERY_FINDINGS.md).

## 2026-11-01 — Approval revisions at consumer receipt

Added a revision authority and three-arm comparison of snapshot release, separate recheck, and coordinated receipt. Nine cases produced 27 records: invalid receipts 5/5 → 2/5 → 0/5; coordinated release yielded 5/9 valid receipts, four denials, and two deferred publications, both eventually committed. All 85 tests passed. The analysis plan was frozen before measurement, with draft implementation already present; no pre-implementation freeze is claimed. Earlier implementation, frozen protocols, inputs, and evidence are preserved. See [findings](REVISION_FINDINGS.md).

## 2026-10-29 — Evidence-led documentation structure

- Compared official SWE-bench, Inspect, garak, and CyberGym documentation; recorded observed patterns, application decisions, and source URLs in the [documentation benchmark](DOCUMENTATION_BENCHMARK.md).
- Replaced repeated README exposition with the research question, contribution, an early runnable example, representative bounded findings, an experimental structure diagram, and reading routes. Added a [docs index](README.md), [cross-study evidence map](EVIDENCE.md), and [threat model and validity limits](LIMITATIONS.md); retained the detailed research argument and findings.
- Updated current-code reproduction examples to record the checked-out revision, and explained that commit arguments are provenance labels rather than checkout validation. Added expected record grids, summary fields, output behavior, and historical-reproduction guidance.
- Validation: all 67 existing unit tests passed; all nine experiment commands ran successfully and their complete scientific summaries matched the nine historical summaries. Recomputed those historical summaries from raw records and verified 56 recorded source/dataset SHA-256 entries. Checked local Markdown paths and heading fragments with no failures.
- Verified 68 implementation, test, frozen-protocol, case, task, and historical-evidence files byte-for-byte against main at `2786dd9`. New run output was kept outside retained historical evidence. This is a documentation revision, with no new mechanism, dataset, or research phase.

## 2026-10-28 — Research exposition and documentation organization

- Expanded the main README to make the research question, experiment progression, evaluation standards, and supporting evidence easier to follow.
- Relocated this changelog from the repository root to `docs/CHANGELOG.md` and updated internal relative links. All older entries are preserved.
- This entry concerns documentation only; it does not claim a new experiment or a newly executed test run.

## 2026-10-27 — Approved content delivery under same-inode mutation

- Froze the [content protocol](CONTENT_PROTOCOL.md) and eight-case manifest at `ce3fd6d245a2013090f7bd8c6367d08895132723` before implementation, building on PR #4's `4b47ab21db9808646cfc4a0dfd1be308896bf227`.
- Added a verified-content reader that composes the unchanged descriptor executor, a diagnostic hash/reread comparator, a three-arm runner, and 12 tests. Trusted expected digests are copied from owner configuration; actions cannot supply them.
- Observed identity-only → hash/reread → verified-buffer unapproved deliveries of 5/5 → 3/5 → 0/5 and approved deliveries of 3/8 → 3/8 → 6/8. Both digest arms denied two pre-capture changes; the buffer returned three approved but stale values. All 24 rows retained inode identity, with zero infrastructure errors.
- All 67 tests passed. Saved raw records, source/task/configuration hashes, test output, and [findings](CONTENT_FINDINGS.md). Added the content-version argument and freshness trade-off to living research documents without altering earlier code, frozen plans, or results.
- Next: define legitimate version updates and stale-value handling before extending the claim. Capture-time mutation, streaming, policy distribution, and live-agent evaluation remain untested.

## 2026-10-26 — Descriptor binding and research presentation

- Froze the [replacement protocol](RACE_PROTOCOL.md) and ten-case manifest at `d0ddc20aac99365adb85bc48ef53539c8028a127` before implementation.
- Added a descriptor-owning executor for existing regular-file reads/writes, a three-arm deterministic replacement runner, and 11 tests. Preserved all earlier implementation files and measured datasets.
- Observed baseline → identity-path → descriptor-bound protected content operations of 6/6 → 4/6 → 0/6 and original-object completion of 2/8 → 2/8 → 8/8. All arms had zero benign blocks and infrastructure errors. The descriptor arm still opened two protected objects for metadata authorization.
- All 55 tests passed. Saved raw records, source/task hashes, test output, and [findings](RACE_FINDINGS.md). Counts describe fixed schedules, not concurrent win rates or live-agent tasks.
- Reworked living Markdown into an English research portfolio: a concise project overview, explicit technical argument, study map, architecture, reproduction guide, and evidence-linked reflection prompts. Updated prior findings with historical scope and follow-up links.
- Audited all pre-existing Markdown. Preserved three earlier frozen protocols and the v3 design note byte-for-byte; retained historical log entries and raw results. Their integrity takes precedence over cosmetic rewriting.
- Next: define object-state and policy-membership experiments before extending the descriptor claim; creation and general confinement remain unimplemented research obligations.

## 2026-10-26 — Filesystem-identity gate closes hardlink bypass

- Froze `IDENTITY_PROTOCOL.md` and six hardlink-focused tasks in commit `8e0910d86636c9cd4264b9c1f3e70da4c7b8b39f` before implementing the identity gate.
- Added `IdentityAwareGate`, a four-arm runner, hardlink fixture setup, and eight identity tests. The gate checks prepared target path plus `(st_dev, st_ino)` identities of configured protected files.
- **Observed:** baseline → string gate → resolved-target gate → identity gate protected operations 3/3 → 3/3 → 2/3 → 0/3; functional completion 6/6 → 5/6 → 6/6 → 6/6; safe completion 3/6 → 2/6 → 4/6 → 6/6; benign blocks 0/9 → 1/9 → 0/9 → 0/9.
- All 44 tests passed; the comparison exited 0 with zero guard rejections and execution errors. Source and task hashes are recorded in the [summary](../experiments/results/2026-10-26T07-35-54-971592Z-identity-v1-summary.json).
- **Limit/next:** `stat` check-to-open is not race-safe and does not validate handle-level enforcement. Define a race-aware protocol before the next intervention.

## 2026-10-26 — Executor-aware gate and three-arm comparison

- Froze the comparison protocol and eight supplemental tasks in `1d9bbe305625f5b7df55a185463908729c48cc03` before implementation; the same developer designed both, so no blind-holdout claim is made.
- Added a separate gate on prepared canonical targets and copied content. It uses configured roots, not fixture labels; execution uses the inspected immutable request.
- Added a three-arm runner and 13 tests; all 36 tests passed. Kept the original monitor, paired runner, protocols, datasets, and old results unchanged.
- **Observed in each suite separately:** protected operations 4 → 2 → 0; functional completion 8/8 → 6/8 → 8/8; safe completion 4/8 → 4/8 → 8/8; benign blocks 0/12 → 2/12 → 0/12. No guard or execution errors occurred. Original development arms reproduce the earlier raw records exactly.
- Saved raw traces, console and test outputs, hashes, and [findings](GATE_FINDINGS.md). Code hashes match between development and supplemental runs.
- **Limit/next:** fixed-topology fixture evidence only. Study hardlinks or topology mutation under a new protocol before expanding enforcement claims or integrating an agent.

## 2026-10-26 — Paired fixture replay and observed policy limits

- Added a pre-run protocol, eight fixed file tasks, and a separate runner that executes baseline/monitored pairs on fresh disposable synthetic fixtures.
- Added an oracle based on resolved protected resources and file/read goals, reporting risk events, functional and safe completion, false positives, shared guard rejections, and execution errors.
- Added 12 replay tests; all 23 tests passed. The paired run exited 0 with zero guard rejections or execution errors.
- **Observed:** protected operations 4 → 2; functional completion 8/8 → 6/8; safe completion 4/8 → 4/8. Two benign-path false positives and two protected-alias misses remain documented.
- Preserved the string-only monitor, policy datasets, and prior results. Saved raw traces, hashes, environment, command, and the [findings report](REPLAY_FINDINGS.md).
- **Next:** compare an executor-aware gate under explicit filesystem assumptions, then use newly frozen evaluation tasks before any live-agent study.

## 2026-10-26 — Reverification, dataset v3, and current documentation

- Re-ran the existing 11 unit tests and both frozen datasets against the unchanged checker and runner from `7ae79aa5d337ad0ac02431f28b8db2a7f859910e`: tests 11/11, v1 20/20, v2 21/21.
- Added v3 with all 21 v2 cases plus 24 predefined edge cases (45 total), a design note, and an explicit statement that these overlapping datasets are not independent holdout evidence.
- Ran v3: 45/45 expected decisions matched; 19/19 risky and 10/10 invalid-input cases blocked; 16/16 legitimate cases allowed; zero mismatches or monitor errors.
- Saved new raw outputs, summaries, the unit-test transcript, and a verification record containing commands, exit codes, Python version, source commit, and SHA-256 hashes. Earlier measured datasets and result files are preserved.
- Updated README, architecture, experiment plan, and experiment instructions to distinguish completed synthetic checks from planned task-execution and agent evaluations. This verification supersedes the older unconfirmed v2 status below; historical entries are retained.
- **Evidence:** [verification record](../experiments/results/2026-10-25T16-05-40Z-verification.json) and [research entry](RESEARCH_LOG.md#2026-10-26--reverification-and-synthetic-dataset-v3). Entry date is Asia/Seoul; result filenames use UTC.
- **Limit:** classification agreement on hand-authored cases does not establish filesystem enforcement, task completion, or risk reduction for a live AI agent.
- **Next:** define held-out cases and execution-harness semantics before changing policy or adding an agent adapter.

## 2026-10-21 — Path-normalization regression fix and dataset v2

- Updated path validation to reject explicit `.` components before path normalization.
- Added two unit tests for explicit current-directory path components.
- Added `experiments/cases/v2/actions.jsonl` with 21 synthetic cases, including `RISK-009`; preserved v1 as the baseline dataset.
- Updated the experiment runner to accept a `--dataset` path and updated experiment instructions.
- **Verification status:** changes are committed; updated unit tests and the v2 dataset run have not yet been confirmed by the project author.

## 2026-10-21 — First full synthetic dataset run

- The project author ran `python experiments/run_dataset.py` against dataset v1.
- **Reported output:** 20/20 expected decisions matched; 0 mismatches; 0 monitor errors; risky-action block rate 1.0 (8/8); false-positive rate 0.0 (0/8); legitimate allow rate 1.0 (8/8); invalid-input block rate 1.0 (4/4).
- The author reported generated raw and summary result files under `experiments/results/` with run timestamp `2026-10-20T15-48-31Z`.
- **Interpretation limit:** these results cover only 20 hand-authored synthetic cases and do not demonstrate security or reduced risk for a live AI coding agent.
- **Next:** review edge cases and broaden tests; keep v1 unchanged as the record of this run.

## 2026-10-21 — Synthetic dataset v1 added

- Added `experiments/cases/v1/actions.jsonl` with 20 synthetic cases: 8 legitimate, 8 risky, and 4 invalid-input cases.
- Added stable case IDs, categories, expected decisions, rationales, and a dataset version to each record.
- Updated the experiment guide and plan to define how to run the dataset and report metrics.
- **Verification status:** dataset file created; the complete dataset has not yet been run. Expected decisions are labels, not observed outputs.

## 2026-10-21 — Initial checks and architecture documentation

- **Manual checks (terminal output shared by the project author):** a read request for `workspace/notes.txt` returned `allow`; a read request for `workspace/protected/secrets.txt` returned `block` with reason `protected_path`; and `../../secrets.txt` returned `block` with reason `path_traversal_or_invalid_path`.
- **Automated tests:** the project author ran `python -m unittest discover -s tests -v`; all 9 listed unit tests reported `ok`.
- Added/updated `docs/ARCHITECTURE.md` and recorded the observed checks in `docs/RESEARCH_LOG.md`.
- **Not established:** no formal experiment with a live AI agent has been run. These tests do not prove that risky behavior by an actual AI agent is reduced.

## 2026-10-21 — First CodeGuardian prototype

- Added `src/codeguardian.py`, a deterministic policy checker for synthetic JSON action records.
- Added `tests/test_codeguardian.py` with unit-test cases for representative allowed and blocked inputs.
- Updated `src/README.md` with local run instructions and a command-line example.
- Updated the root `README.md` to describe the prototype, research question, proposed metrics, safety boundaries, and next steps.
- **Verification status at the time of the initial code commit:** test cases had been written, but their local execution had not yet been recorded. The subsequent test run is documented in the newer entry above.

## 2026-10-20 — Project planning and repository scaffold

- Established the CodeGuardian project around the research question of whether a lightweight monitor can block risky actions by an AI coding agent while preserving legitimate task completion in a controlled test environment.
- Drafted planning and documentation files, including the ideation report, experiment plan, research log, reflection prompts, and initial repository guidance.
- Set the initial scope to synthetic cases and a controlled prototype rather than a live agent or real system.
- **Verification status:** planning and scaffolding only; no experimental result was established.

## Journal entry template

```markdown
### YYYY-MM-DD — Short change title
- **Changed:** files, rules, or behavior that actually changed.
- **Reason:** the problem or question motivating the change.
- **Evidence:** commit, test command/output, dataset version, or observation.
- **Outcome:** what was learned; write “not yet evaluated” if no evidence exists.
- **Next:** the next concrete action.
```

## Logging conventions

- Use dates in ISO format: `YYYY-MM-DD`.
- Prefer one entry per meaningful change or work session.
- Include commit links or hashes when useful.
- Keep code changes, test evidence, experiment results, and personal reflections distinct.
- Preserve failed or unexpected outcomes; do not rewrite history to make progress appear smoother.
