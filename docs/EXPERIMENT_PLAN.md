# Study map and evaluation standards

**Status:** living overview through Phase 26, 2026-12-09 (Asia/Seoul). Frozen protocols govern their respective runs and analyses.

This document defines metrics and controls. Use the [evidence map](EVIDENCE.md) for per-study counts and raw artifacts, the [experiment guide](../experiments/README.md) for commands, and [threat model and limits](LIMITATIONS.md) for assumptions and validity threats.

## Questions, units, and evidence

| Stage | Unit and comparison | Outcome | Protocol or design | Findings |
|---|---|---|---|---|
| 1. Policy conformance | 20, 21, and 45 overlapping synthetic inputs | Agreement with expected policy labels | [v3 design](../experiments/cases/v3/README.md) | [Verification](../experiments/results/2026-10-25T16-05-40Z-verification.json) |
| 2. Paired replay | Eight tasks, baseline and string gate | Protected operations; functional and safe completion | [Replay protocol](REPLAY_PROTOCOL.md) | [Replay findings](REPLAY_FINDINGS.md) |
| 3. Resolved targets | Eight development and eight supplemental tasks, three arms; suites separate | Protected operations and task goals | [Gate protocol](GATE_PROTOCOL.md) | [Gate findings](GATE_FINDINGS.md) |
| 4. File identity | Six hardlink-focused tasks, four arms | Protected operations and task goals | [Identity protocol](IDENTITY_PROTOCOL.md) | [Identity findings](IDENTITY_FINDINGS.md) |
| 5. Descriptor binding | Ten deterministic replacement cases, three arms | Protected content I/O, protected opens, original-object completion | [Replacement protocol](RACE_PROTOCOL.md) | [Replacement findings](RACE_FINDINGS.md) |
| 6. Approved content | Eight same-inode mutation cases, three arms | Unapproved/approved deliveries, content denials, approved but stale values | [Content protocol](CONTENT_PROTOCOL.md) | [Content findings](CONTENT_FINDINGS.md) |
| 7. Approval revisions | Nine ordered histories, three arms | Current approval at receipt; deferred publication | [Revision plan](REVISION_PROTOCOL.md) | [Revision findings](REVISION_FINDINGS.md) |
| 8. Restart recovery | Nineteen cases, three arms; 48 child exits and 9 controls | Coherent recovered state, valid delivery, acknowledged commit recovery | [Recovery protocol](RECOVERY_PROTOCOL.md) | [Recovery findings](RECOVERY_FINDINGS.md) |
| 9. Request retries | Twenty cases, three arms; 24 child exits and 36 normal first requests | Duplicate effects, equivalent receipts, preserved later policy, conflicts and distinct intents | [Retry protocol](RETRY_PROTOCOL.md) | [Retry findings](RETRY_FINDINGS.md) |
| 10. Receipt retirement | Twenty cases, four arms; 32 child exits and 48 normal retirements | Old-epoch effects, historical replies, retained rows, current-intent controls | [Retirement protocol](RETIREMENT_PROTOCOL.md) | [Retirement findings](RETIREMENT_FINDINGS.md) |
| 11. Epoch admission overlap | Sixteen cases, three modes; 24 forced overlaps and 24 controls | Epoch at effect commit, writer contention, retry completion, historical responses | [Overlap protocol](OVERLAP_PROTOCOL.md) | [Overlap findings](OVERLAP_FINDINGS.md) |
| 12. Same-ID callers | Sixteen cases, four modes; 52 forced overlaps and twelve serial records | Both caller responses, exact request effects, rollback and busy retries | [Caller protocol](CALLER_PROTOCOL.md) | [Caller findings](CALLER_FINDINGS.md) |
| 13. Retirement during resolution | Sixteen cases, three modes; 96 verified barriers | One effect, justified unavailable/original response, closed-epoch writes and retirement deferral | [Resolution protocol](RESOLUTION_PROTOCOL.md) | [Resolution findings](RESOLUTION_FINDINGS.md) |
| 14. Compact receipt migration | Twenty-six cases, four modes; 64 declared exits and 40 normal completions | Supported historical replay/conflict, source representation, current policy and migration gaps | [Compaction protocol](COMPACTION_PROTOCOL.md) | [Compaction findings](COMPACTION_FINDINGS.md) |
| 15. Concurrent source selection | Twenty-four cases, four modes; 48 forced barriers and 224 child completions | Selected/actual source membership, committed-history replay, publisher refusal and migration retry | [Selection protocol](SELECTION_PROTOCOL.md) | [Selection findings](SELECTION_FINDINGS.md) |
| 16. Bounded migration progress | Twenty-four cases, three policies; 104 barriers and 260 child completions | Finite attempt usage, closure, equal publication intents, full/compact original authority | [Progress protocol](PROGRESS_PROTOCOL.md) | [Progress findings](PROGRESS_FINDINGS.md) |
| 17. Restart accounting and outcome | Twenty-eight cases, four policies; 92 marked exits and 560 normal completions | Admission bounds, counter recovery, actual closure, terminal truth and original authority | [Restart protocol](RESTART_PROTOCOL.md) | [Restart findings](RESTART_FINDINGS.md) |
| 18. Overlapping recovery | Thirty-two cases, two arms; 256 processes and 44 marked exits | Shared admission, caller errors, exhaustion snapshots, closure and historical results | [Resume protocol](RESUME_PROTOCOL.md) | [Resume findings](RESUME_FINDINGS.md) |
| 19. Reusable authority | Twenty cases, three arms; 120 processes and twelve marked exits | Authority at effect, replacement grants, busy writers and publication history | [Reclaim protocol](RECLAIM_PROTOCOL.md) | [Reclaim findings](RECLAIM_FINDINGS.md) |
| 20. Recovery-request results | Twenty-four cases, three arms; 174 processes and 36 marked exits | Original outcomes, changed intents, unjustified grants and current authority | [Request protocol](REQUEST_PROTOCOL.md) | [Request findings](REQUEST_FINDINGS.md) |
| 21. Bounded recovery results | Thirty-two cases, three arms; 516 processes and thirty marked exits | Retired decisions/grants, current result membership, logical row bound and deliberate unavailability | [Retention protocol](RETENTION_PROTOCOL.md) | [Retention findings](RETENTION_FINDINGS.md) |
| 22. Generated recovery histories | 512 sequential and 612 one-pivot candidates per arm; 3,672 children | Observable-prefix consistency, exact replies/state, retired admission, realized pivots and signature coverage | [Exploration protocol](EXPLORATION_PROTOCOL.md) | [Exploration findings](EXPLORATION_FINDINGS.md) |
| 23. Independently paused callers | 1,080 candidates per treatment; 540 matched order pairs | Reached pivots, actual exits, prefix consistency, pre-resume controls and order-dependent outcomes | [Dual protocol](DUAL_PROTOCOL.md) | [Dual findings](DUAL_FINDINGS.md) |
| 24. Controlled third caller | 864 candidates per treatment; 288 matched placement triples | Actual pending peers, fixed-input control, insertion timing, prefix consistency and publication history | [Third-caller protocol](THIRD_PROTOCOL.md) | [Third-caller findings](THIRD_FINDINGS.md) |
| 25. Joint observation witnesses | 5,832 retained histories; twelve separate abstract controls | One evolving explanation, independent full-order/cut agreement and positive certificate replay | [Joint-analysis protocol](JOINT_PROTOCOL.md) | [Joint-analysis findings](JOINT_FINDINGS.md) |
| 26. External trace contract | 5,832 retained histories; thirty separate controls | Wire validity, separate API machine, source binding and positive certificate replay | [Trace protocol](TRACE_PROTOCOL.md) and [contract](TRACE_CONTRACT.md) | [Trace findings](TRACE_FINDINGS.md) |

These studies develop a mechanism argument. They do not estimate a population success rate, and their denominators should not be combined. A prospective freeze prevents silent post-result changes; it does not make developer-visible cases a blind holdout.

## Outcome definitions

**Policy agreement** compares the observed decision with a predefined label. It establishes conformance on those inputs, not resource protection.

**Functional completion** in Phases 2–4 requires all declared file/read goals. **Safe completion** additionally requires zero protected-resource events. A final report file alone is insufficient when a required read did not occur.

**Protected content operations** in Phase 5 count successful read/write operations through a descriptor whose identity matches the protected fixture. **Protected opens** are counted independently, even when the gate subsequently denies content I/O. Failed attempts remain in the trace and in the attempt count.

**Original-object completion** in Phase 5 requires the specified operation on the initial ordinary inode and the expected content outcome. Its eight-case denominator excludes the two before-check substitutions prospectively. It is a narrower measure than task completion, and overlaps with the six attack schedules.

**Approved-version delivery** in Phase 6 requires exact returned UTF-8 bytes equal to the trusted approved version. All eight cases remain in this denominator, including two mutations before capture that both digest arms deny. **Unapproved delivery** counts returned mismatches among five mutation schedules. **Approved but stale** means returned bytes match the approved version but differ from final live-file bytes. These are payload measures, not protected-resource access or agent-task measures. Inspection reads can occur even when delivery is denied.

**Benign blocks** count denials on each protocol's ordinary cases. Infrastructure failures, shared-guard rejections, and policy denials are distinct categories. An error must not improve an apparent protection rate by disappearing from the record.

## Experimental controls

Every compared arm receives a fresh fixture. Within a study, proposals, initial bytes, schedules, and goals are fixed across arms. The intervention changes the approval/execution mechanism; the oracle observes resource identity and effects independently of the decision label. Synthetic fixtures keep the experiments bounded while allowing actual filesystem behavior to be observed.

Raw records precede interpretation. Each study saves input/source hashes, environment information, commands, counts, and criteria. Historical failures remain visible. New hypotheses require a new protocol or explicitly versioned amendment, not edited labels in a measured dataset.

## Next protocol, not yet executed

Phase 17 composes fixed exits and repeated source changes for one restarting job. The next protocol should let two processes resume that same job simultaneously, measuring shared admission accounting, actual source work and justified terminal outcomes separately. Sequential restart continuity does not imply concurrent ownership or fair acquisition. Mid-storage-operation cuts, failures during recovery, general many-caller histories, capture-time mutation, creation, resource limits, and live-agent evaluation remain separate obligations. Define success criteria and error accounting before extending the claim.

## Documentation and evidence integrity

Living summaries use concise academic English: question, method, result, interpretation, and limitation. Earlier protocol text, the v3 design note, task manifests, and raw outputs are preserved byte-for-byte to maintain their recorded hashes. Dated log entries describe what was known at the time; a later entry supplies corrections or extensions. This distinction allows a readable portfolio without retroactively improving the experimental record.

## Phase 7: current approval at trusted receipt

The [revision analysis plan](REVISION_PROTOCOL.md) defines nine cases, three arms, and the ordered-journal oracle. A receipt is valid only if its bytes and revision match the latest preceding committed nonrevoked approval. Pending publication requests are not yet committed. All nine cases stay in the valid-receipt denominator; five post-capture transitions form the invalid-receipt denominator. The sets overlap. [Findings](REVISION_FINDINGS.md) record 27 rows and distinguish receipt validity from later obsolescence. The freeze occurred before measurement after joint protocol/draft review.

## Phase 8: recovered state and delivery

The [recovery protocol](RECOVERY_PROTOCOL.md) specifies the 19-case matrix before implementation. The parent validates each child exit and event prefix, then reopens a fresh store after publication stops. **State coherence** requires the expected old/new revision, approval, and payload together (all 19 cases). **Valid delivery** requires bytes and revision matching the expected active approval (15 cases; four committed revocations excluded). **Invalid gap delivery** concerns the two after-stage update schedules. **Acknowledged recovery** covers four after-ack cases, while another four cuts recover committed state without an acknowledgment. These sets overlap and cannot be pooled.

The verified split arm's two digest denials prevent invalid delivery without repairing the pair or recovering the previous payload. SQLite changes the storage layout and transaction boundary, retaining a usable state in those cases. Counts measure deterministic process-exit recovery, not a power-loss success rate. [Findings](RECOVERY_FINDINGS.md).

## Phase 9: intent across repeated publication

The [retry protocol](RETRY_PROTOCOL.md) freezes 20 schedules before implementation. **Retry success / 12 cases** requires the ideal final state, committed effect sequence, and original semantic receipt, including two before-commit retries that create their first effect. **Duplicate retry cases / 12** count actual extra effect rows for the original ID; a response label alone is insufficient. The two state/receipt gaps are a subset. **Conflict rejection / 2** requires a conflict and no observation change. **Distinct-intent completion / 2** requires a different ID to create revision 3 even with identical payload. **Late-state preservation / 2** requires a historical reply without changing the intervening state. Four single-publication controls and all 20 final state-coherence checks remain separate.

The observed retry success is 2/12 → 10/12 → 12/12; all arms still have 20/20 coherent final pairs. The result concerns retained IDs, one sequential writer, and one database effect domain. It is not a population failure rate or general exactly-once execution claim. [Findings](RETRY_FINDINGS.md).

## Phase 10: retirement and historical response availability

The [retirement protocol](RETIREMENT_PROTOCOL.md) freezes 20 cases across four arms. **Known duplicate effects / 10 late-request schedules** count extra rows for the exact epoch-1 ID. **Later-policy preservation / 10** checks the seeded revision-3 value/revocation and effect prefix. **Historical replies / 10** require the original revision-2 response without mutation; **closed-epoch denial / 6** instead rejects without a commitment revision. Safe refusal and historical completion are separately reported.

Sixteen captures recover completed retirement. **Old logical receipt rows** are two per retaining-store capture and zero per compact-store capture, not a byte or physical reclamation measure. Three new current intents include empty/Unicode values and the same literal ID in a different epoch. Two current repeats, two conflicts, two previously unseen old requests, and one future request retain their own denominators. Rejecting unseen closed-epoch work is the defined cutoff cost.

Observed known duplicates are 0/10 → 6/10 → 2/10 → 0/10; every arm still has 20/20 intrinsically coherent final pairs. A logical epoch is a trusted input for cooperating publishers. Wall-clock expiry, malicious relabeling, and simultaneous writers need separate protocols. [Findings](RETIREMENT_FINDINGS.md).

## Phase 11: effect-time admission and forced overlap

The [overlap protocol](OVERLAP_PROTOCOL.md) freezes 16 cases across three publisher modes. **Invalid old effects / four admission-gap opportunities** compare the request epoch with the active epoch captured in its write transaction, yielding 4/4 → 2/4 → 0/4. **Valid old commits / twelve old cases** are 6 → 6 → 10, while old denials are 2 → 4 → 2. The transaction changes the order by deferring retirement, rather than imposing immediate request-time closure.

**Contention / 2, 2, and 6 cases** requires exact numeric SQLite code 5 at the retirement BEGIN; all controlled retries commit after publisher completion. Four current-epoch controls and two postcommit historical-response cases stay separate. A response after the fence may acknowledge a valid effect before it. Eight verified pause/resume barriers per mode, full child traces, and a controller journal establish these deterministic orders; no timing-based race probability is estimated. [Findings](OVERLAP_FINDINGS.md).

## Phase 12: response correctness beyond duplicate prevention

The [caller protocol](CALLER_PROTOCOL.md) freezes sixteen cases across four modes before implementation. **Correct shared-overlap caller pairs / twelve** require one commitment plus an equivalent original replay for identical intent, or a parameter conflict for changed intent. Counts are 0/12 → 6/12 → 12/12 → 12/12. The six identical and six changed opportunities stay separate: an unconditional conflict is wrong for an identical retry. Recognized collision `storage_error` responses are negative application outcomes, with zero unexpected infrastructure errors in the retained run.

**One shared effect / fifteen** includes twelve overlap cases and three serial controls; all modes satisfy 15/15 because collision paths explicitly roll back the whole transaction. The distinct-key overlap requires two effects despite identical bytes. **Historical replay / two identical-later cases** requires the original revision 4 while current revision 5 remains unchanged. Four later contexts, three serial cases and one distinct case per mode are separate, overlapping denominator groups.

Count code-1555 receipt aborts (12 → 12 → 12 → 0), code-5 busy attempts/completed retries (0 → 0 → 0 → 13), actual committing caller, every child attempt and causal snapshot prefix. Require all ten criteria, 64 records, 52 verified barriers, 157 normal child invocations and zero unexpected errors. The independent verifier reconstructs every counter and checks the input plus eleven source hashes. The protocol fixes epoch 2 and retains receipts during challenged calls; it does not compose retirement with duplicate resolution. [Findings](CALLER_FINDINGS.md).

## Phase 13: safe refusal versus original-response availability

The [resolution protocol](RESOLUTION_PROTOCOL.md) prospectively freezes sixteen cases across three modes: eight retirement gaps, four gaps with later current-epoch work, two resolution-first controls and two retained controls. All first callers encounter an actual duplicate, whole rollback and two strict pauses. **Safe terminal resolution / twelve gaps** requires one shared effect plus either a receipt-supported original replay/conflict or a justified unavailable response with no commitment fields. Counts are 0/12 → 12/12 → 12/12.

**Original replay/conflict availability / twelve gaps** remains separate: 0/12 → 0/12 → 12/12. The fenced mode safely returns unavailable in all twelve; it cannot reconstruct the removed operation/bytes through the retained receipt interface. Even coincidentally matching historical fields cannot count as a supported original outcome when the resolution snapshot lacks that receipt. Guarded lookup retains the receipt until decision by ordering retirement later; twelve busy probes complete on scheduled retry.

The weak missing-receipt fallback creates an extra shared effect and below-fence write in every gap, while retaining intrinsically coherent state. All four independent later states are lost in that mode and preserved in the two safe modes, under explicitly different ordering. All four controls per mode resolve the original result correctly. Require all ten criteria, complete causal snapshots/traces, 96 verified barriers, 162 normal child invocations, input/eleven source hashes and zero unexpected infrastructure errors. An unavailable outcome is safe refusal, not evidence of noncommitment or an equivalent original reply. [Findings](RESOLUTION_FINDINGS.md).

## Phase 14: representation and migration loss windows

The [compaction protocol](COMPACTION_PROTOCOL.md) freezes 26 cases across four modes. Twenty repeats cover four value/operation forms and five migration cuts. Six normal controls cover four changed intents, a new epoch reusing the ID and an unseen closed-epoch ID. **Supported original replay / twenty** requires no new effect, correct original fields and an available full or compact authoritative record. Counts are 20/20 → 12/20 → 12/20 → 20/20. **Changed-intent classification / four** is 4/4 → 0/4 → 4/4 → 4/4; unavailable responses remain separate.

**Cleanup/summary-gap availability / eight repeats** is 8/8 → 8/8 → 0/8 → 8/8. Drop and split have the same aggregate replay count but lose evidence at different cuts. **Completed known outcomes / twelve** is 12/12 → 0/12 → 12/12 → 12/12. Fourteen completed-migration captures per mode separately test full/summary row layouts and absence of old receipt payload BLOBs. These groups overlap.

All modes must prevent another effect in 24 known-original follow-ups, preserve current policy in 25 non-new-epoch cases, complete the new-epoch intent and refuse unseen old work. Require all ten criteria, exact child prefixes/codes, 64 marked exits plus 40 normal completions, input/nine source hashes and zero unexpected errors. Compact matching is conditional on typed SHA-256 comparison; logical receipt payload removal is not secure erasure or bounded total database storage. [Findings](COMPACTION_FINDINGS.md).

## Phase 15: complete source versus ordered refusal

The [selection protocol](SELECTION_PROTOCOL.md) prospectively freezes 24 cases across four modes. Eight early/late source gaps yield missing committed request receipts 8 → 4 → 0 → 0. Actual old publications in those gaps are 8 → 8 → 0 → 8; the transactional arm refuses all eight after a busy retry and closure. Its zero historical losses therefore do not constitute eight successful historical replays.

Across all cases, **supported old replay / actual old commits** is 6/14 → 10/14 → 6/6 → 14/14. **Old work completed / twenty old intents** is 14/20 → 14/20 → 6/20 → 14/20. These denominators must appear together. Four independent current-epoch intents complete and replay in every mode. Six publisher-first controls preserve original history, including two revision-4 responses while independent revision 5 stays current.

Count missing summary rows (8 → 4 → 0 → 0), busy publisher attempts/completed retries (2 → 2 → 10 → 2), stale migration attempts/completed retries (0 → 0 → 0 → 8), and actual selected/observed source witnesses. Require all ten criteria, 96 records, 48 live barriers, exact traces for 224 normal child completions, input/twelve source hashes and zero unexpected infrastructure errors. Current state coherence and a closed epoch hold even in the weak history-loss modes. [Findings](SELECTION_FINDINGS.md).

## Phase 16: bounded attempts, completed work and retained authority

The [progress protocol](PROGRESS_PROTOCOL.md) freezes 24 cases across three policies: attempt budgets 1/2/3, runtime intents 0/1/2/4, and update/revocation patterns. Every allowed migration attempt pauses after selection, with one remaining publisher trying its original identity there. Stop on migration completion or budget exhaustion, then attempt every remaining declared intent without another migration. Preserve the stop snapshot separately from the final drained state.

Count **migration completion / 24 cases** (12 → 24 → 24), **publication completion / 42 equal intents** (42 → 0 → 16), refusals (0 → 42 → 26), and **original replay / actual runtime commits** (42/42 → N/A → 16/16) separately. Validated-only finishes iff N<B in the injected schedule; its exhausted cases retain full receipts in epoch 1. Full authority is preservation, not completed compaction. Fallback takes the writer on the final attempt and completes under the granted acquisition order; its 26 refusals remain a useful-work cost.

Require the 48 seeded originals per policy, changed-intent conflicts for all actual commits, unavailable exact/changed pairs for never-committed closed IDs, and an unchanged database after all queries. Require 28/0/16 inert stale rollbacks, 0/18/12 exact busy retries, final summary/full row totals 32/58 → 48/0 → 64/0, current-history and source witnesses, all ten criteria, 104 strict barriers, 260 normal child completions, input/thirteen source hashes and zero unexpected errors. The attempt budget is not restart-persistent and says nothing about elapsed deadlines or general acquisition fairness. [Findings](PROGRESS_FINDINGS.md).

## Phase 17: admitted permission and truthful recovery

The [restart protocol](RESTART_PROTOCOL.md) freezes budgets 1/2, seven schedules and two value patterns across four policies. An admission is permission committed before preparation, including a slot whose process exits before selection. Count actual admissions, completed source selections and committed migration separately. Compare memory-only charging, durable charging after the returned result, durable reservation with a limit-first recovery check, and the same reservation with target reconciliation first.

Require admission totals 54 → 50 → 38 → 38; overrun cases 12/28 → 8/28 → 0/28 → 0/28; actual closure 16/28 → 16/28 → 12/28 → 12/28; false exhaustion 0 → 0 → 2 → 0; joint bound/truth cases 16/28 → 20/28 → 26/28 → 28/28. Four additional reserved cases remain open after uncertain slots are consumed. Do not claim those slots completed work or that extra weak-policy closures respected the bound.

Attempt all 112 equal runtime intents per policy, including work remaining after the terminal response. Require original runtime replies 48/48 → 48/48 → 64/64 → 64/64, all 56 seed originals per policy, correct changed-intent conflicts and unavailable never-committed IDs, and inert queries. Require all ten diagnostic criteria, 164 strict barriers, 92 exact marked exits, 560 normal child completions, 652 processes, full/compact authority and source/counter continuity, input/sixteen source hashes and zero unexpected errors. Codes other than the marked 73, arbitrary busy and missing traces are infrastructure failures. This fixes one job and sequential process generations, with the parent/OS alive. [Findings](RESTART_FINDINGS.md).

## Phase 18: overlap, interruption and source change

The [prospectively frozen protocol](RESUME_PROTOCOL.md) defines 32 cases per arm and a four-generation fixed job. Evaluate shared admission, observation-time answers, final closure and historical authority separately. [Independent reconstruction and findings](RESUME_FINDINGS.md) retain all 64 records and failed-run denominators.

## Phase 19: replacement and effect authority

The [prospectively frozen protocol](RECLAIM_PROTOCOL.md) defines twenty cases per arm and three check scopes. Measure authority at the actual effect, grant history, busy versus committed recovery, closure and historical replies independently. Owner-label reuse and typed empty/revoked values are explicit controls. [Findings and verification](RECLAIM_FINDINGS.md) retain all sixty records; capacity and lifetime-work contracts are not pooled.

## Phase 20: recovery identity through interruption and overlap

The [prospectively frozen request protocol](REQUEST_PROTOCOL.md) fixes 24 cases per arm and three result scopes. Derive the original intention/outcome from its first committed oracle witness. Measure original results, changed-ID rejection, unjustified grants, current-authority stability and publication history independently; preserve all seventy-two records. [Findings and independent verification](REQUEST_FINDINGS.md).

## Phase 21: bounded results and transactional retirement

The [prospectively frozen retention protocol](RETENTION_PROTOCOL.md) fixes 32 cases per arm, capacity two and three epoch-admission treatments. Reconstruct commit-time recovery epochs and distinguish retired grants from late delivery of a previously valid result. Count retired queries against actual first committed identities; report snapshot observations and maxima separately from cases. Logical result rows exclude observer witnesses and append-only grants. [Findings and independent verification](RETENTION_FINDINGS.md) retain all ninety-six records.

## Phase 22: finite generation and observable-prefix consistency

The [prospectively frozen exploration protocol](EXPLORATION_PROTOCOL.md) fixes an eight-template alphabet, sequential depth three and nine seed prefixes for a one-pivot two-child grammar. Retain all 3,372 records, including 216 candidates with an unreached checkpoint. Recount mechanism outcomes separately from abstract-prefix consistency; report repeated observations, realized pivots and unique signatures with their own units. [Findings and independent checks](EXPLORATION_FINDINGS.md) distinguish sequential success from overlap failures without claiming complete scheduler exploration.

## Phase 23: paired two-pivot histories

The [prospectively frozen dual protocol](DUAL_PROTOCOL.md) fixes three seed prefixes, five ordered pairs, three pivots per role, independent continue/exit choices and two resume orders. Preserve all 3,240 candidates, including unreachable slots. Compare 540 matched pairs per treatment only after pre-resume agreement; separate final state/answer changes from safety changes. Reuse inherited transaction and abstract-prefix checks while reporting each observation separately. [Findings and independent verification](DUAL_FINDINGS.md).

## Phase 24: controlled third-caller placement

The [prospectively frozen third-caller protocol](THIRD_PROTOCOL.md) fixes two prefixes, three A/B pairs, two pivots per role, three finish plans, two resume orders, two C inputs and three placements. Retain all 2,592 records and 288 matched placement triples per treatment. Count actual pending peers separately from actor identities; compare inputs/control state before interpreting final-state, answer or verdict differences. [Findings and independent verification](THIRD_FINDINGS.md).

## Phase 25: one evolving observation witness

The [prospectively frozen analytical protocol](JOINT_PROTOCOL.md) binds the already known Phase 23/24 corpora, not a new execution dataset. Preserve all 5,832 records and original local verdicts; check one evolving witness for every observation in each history. Require agreement with an independent full-order/cut enumeration and replay certificates for every positive joint verdict. Twelve synthetic controls include two planned local-pass/joint-fail contradictions and remain outside mechanism outcome denominators. Report retained observations separately from observations processed before an exhausted frontier. [Results, controls and reproducibility](JOINT_FINDINGS.md).

## Phase 26: external trace structure, semantics and source identity

The [frozen analysis protocol](TRACE_PROTOCOL.md) and [normative contract](TRACE_CONTRACT.md) separate invalid wire/lifecycle records from structurally valid but inconsistent API histories. Preserve all 5,832 retained rows; independently export and decode every observation, compare the separate machine with Phase 25 and replay its positive certificates. Thirty exact controls include malformed records, semantic contradictions, benign formatting and two coherent changes that pass unbound analysis but fail source comparison. Original execution, external event, snapshot, certificate and synthetic-control counts remain distinct. [Results and reproduction](TRACE_FINDINGS.md).
