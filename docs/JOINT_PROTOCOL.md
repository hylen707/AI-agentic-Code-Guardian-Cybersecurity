# Phase 25 protocol: one evolving witness for all observations

**Prospective analytical status:** freeze this protocol, analysis manifest and abstract controls before implementing the new checker or evaluating it. The Phase 23/24 datasets and earlier outcomes already exist and are known. This is a prospective analysis plan for retained evidence, not a new execution dataset or blind holdout.

## Question and unchanged contract

Earlier checks search for a separate explanation at each observed snapshot. Does one evolving explanation also reproduce every snapshot and exact reply without reassigning an earlier committed effect to another caller or forgetting it after a crash?

Preserve all application, worker, transport, original verifier and abstract sequential specification source bytes. Reanalyze the exact 3,240 Phase 23 and 2,592 Phase 24 records: **5,832 retained histories**, 1,944 per treatment. Original raw/metadata files are pinned by SHA-256 and Git base identity and are never rewritten or duplicated as new executions.

## Observation adapter and bounds

Independently validate each original corpus with its retained verifier. For each row, reuse its mechanism-independent trace reconstruction, then derive an observation stream from the ordered initial state, prefix calls, child boundaries, settled state, closure, final state and publication-control state. Each observation contains a controller ordinal time, the currently observed call history and the application projection used in Phase 22.

Parent call intervals and child start/terminal intervals follow the original verifier's clock rules. Replies appear only at observed completion; code-73 exits end a call without a reply. Inputs/start times and completed endpoints never change. Call history is append-only. Snapshot times are nondecreasing; the adapter does not substitute wall-clock latency. Check adapter observation counts and separate local-prefix results against the original reconstruction.

The domain is at most **five call identities and sixteen observations per history**. Reject malformed or out-of-bound traces rather than pruning them into a positive verdict. Exact JSON types matter, including booleans versus integers. Malformed schema and well-formed but inconsistent outcomes are different failures.

## Evolving frontier

Begin with the unchanged abstract initial state. A candidate retains its abstract state, applied caller identities, the answer predicted when each applied call took effect, permanent omissions of ended no-reply calls, an ordered witness and its observation cuts. Extend candidates through each observation interval; never undo or reassign a prior effect.

Only invoked calls can take effect. Completed calls must reproduce their exact replies before their observed completion; an applied pending call's predicted answer must match any later reply. A crashed/no-reply call may be included before observed termination or permanently omitted if it has no committed effect in that explanation. Unapplied pending calls may remain deferred. Busy is the inherited exact no-effect reply; the original trace checker separately justifies actual writer contention. Preserve branches for no-effect historical reads, so a reply after retirement can describe an earlier valid lookup.

Explore every bounded candidate extension consistent with invocation/response order and deadlines. Accept an observation only when its projected state matches. Candidate equivalence must preserve state, applied/predicted identity, omissions and timing constraints; do not merge alternatives merely because their current state is equal. Keep one surviving whole-history witness when available and retain the first exhausted-frontier observation otherwise. No arbitrary frontier-size cutoff may discard candidates.

## Separate oracle and certificate checker

Implement a structurally different bounded oracle: enumerate included/omitted no-reply calls, full operation orders and nondecreasing observation cuts. It uses the unchanged specification and exact final replies, not the frontier algorithm, implementation events or transaction witnesses. Respect invocation availability, completed-call real-time order and effect/termination deadlines at every cut.

Run both algorithms on every retained history and every abstract control, and require agreement. For each positive frontier verdict, retain a certificate containing one call order, predicted answers, chosen effect times, observation cuts and omitted/deferred IDs. Independently replay that certificate against every observation. Never treat a single terminal-state match or a collection of unrelated local witnesses as the whole-history certificate.

## Deliberate abstract controls

Freeze twelve exact synthetic observation streams in `experiments/tasks/joint-eval-v1/controls.json`. They are abstract checker controls, not observed SQLite failures. Their local-prefix expectations are checked with the unchanged checker during construction; joint expectations are fixed before the new algorithms exist.

Two controls deliberately pass every separate snapshot check but have no joint witness: swapping which identical caller produced an already-visible grant after a later invocation, and forgetting an already-visible pending effect when its caller exits. Other controls cover empty history, visible pending effect with the correct later reply, identical-producer branching resolved in either direction, late replay after retirement, delayed busy, crashes with/without effects, changed request intention and an already-invalid reply. No control label is an input to either algorithm.

## Measures and acceptance

Report by original corpus, treatment and original order/placement: retained/validated/infrastructure histories, observation count, original local verdict, joint verdict, local-pass/joint-fail gaps, processed joint observations, peak frontier size, oracle agreement and positive certificate validation. Report controls separately, including expected-versus-observed local/joint verdicts. Do not pool synthetic controls with retained mechanism outcomes.

Acceptance requires complete pinned corpora and source/freeze identities; original trace/adapter/local agreement; frontier/oracle agreement for every well-formed case; valid certificates for every positive result; expected control outcomes and both planned local/joint gaps; and joint witnesses for every transactional-treatment history. Weak-arm failures stay visible. If the stronger test finds no additional retained-history failures, report that directly; control sensitivity is not evidence of a new application flaw.

Run the full unit suite, complete reanalysis, independent verification and retained Phase 23/24 verification. Reanalysis artifacts bind each source row/line and derived observation digest without replacing the original evidence.

## Limits

Known, curated retained histories; unchanged sequential specification; coherent observer snapshots; at most five operations and sixteen observations; controller-ordered process boundaries. The oracle and certificate checker share the abstract specification, and the adapter relies on retained trace validation. This does not prove arbitrary histories, authenticate callers, establish host/storage/power durability, fairness, database-byte bounds or lifetime work. No new live-process execution count is created by replaying these files.
