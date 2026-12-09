# Phase 26: external trace contract and separate transition model

**Prospective analytical plan:** freeze this protocol, the normative trace contract, manifest and thirty exact controls before implementing the new exporter/parser/model/checker or measuring retained rows. Phase 23/24 execution datasets and Phase 25 analysis are already known. This is a new analysis and interchange check on retained evidence, not new mechanism execution or a blind holdout.

## Question

Does a separately specified external record, with a separate API transition implementation, preserve the Phase 25 whole-history verdicts and certificates? Which input errors are invalid rather than inconsistent, and can a self-consistent but incomplete record be detected without a source anchor?

## Fixed inputs and independence

Use all 5,832 retained Phase 23/24 histories and the source-bound Phase 25 analysis rows. Pin all six raw/metadata artifacts by SHA-256 and compare bytes with base main `1b8077d611ef9f20adafd3c1805a6162c35a6ef4`. Preserve all earlier source, protocols and evidence byte-for-byte. New core code imports only the standard library, never a mechanism, original adapter, `apply_spec`, frontier or original oracle. The new transition representation is immutable and implements the frozen normative contract directly. A separate driver can import the earlier verifier to revalidate retained evidence and establish baselines.

The external exporter reads original initial/prefix/child/settled/closure/final/publication-control data directly. It does not call the old observation adapter. Emit the contract's ordered invoke/return/crash/snapshot events with the original controller clock, preserving call identity, exact input/reply, repeated snapshots and no-reply exits. Decode back to observations and require exact agreement with each pinned Phase 25 observation digest. No output or error history is silently dropped.

## Checks and controls

Use five-call, sixteen-snapshot, twenty-six-event bounds. Reject malformed/out-of-bound data. A schema-valid but model-inconsistent history remains a negative result. Enumerate optional no-reply calls, full orders and observation cuts using the separate immutable model, and compare every verdict with its Phase 25 counterpart. Replay every positive Phase 25 certificate with the new model and external event availability/deadlines. Do not use baseline verdicts, certificates or synthetic labels to steer the new search.

Thirty frozen controls comprise twelve translated Phase 25 semantic cases; twelve malformed wire/lifecycle cases; three formatting-equivalent documents; one live-call tail; and two coherent source-binding changes. The latter deliberately pass standalone API analysis while failing canonical comparison with their supplied source: omitted constraining snapshot and coherent caller/effect rewrite. This expected gap demonstrates an observer trust limit rather than an application failure. All labels are evaluated only after parser/search results are available.

Canonical binding compares event content, not text whitespace or object-key order. Source-anchored retained verification regenerates the complete export from the pinned original row, rejects altered exports even with recomputed analysis archive hashes, and recomputes every stored result. Duplicate JSON keys, nonfinite values, booleans/floats in integer positions, unsupported fields/methods, orphan or repeated completions, backward clocks, sequence gaps and missing terminal snapshots are invalid.

## Measures and acceptance

Report by corpus, treatment and original order/placement: retained/complete/error histories, event and snapshot counts, valid versus invalid records, new model verdicts, baseline disagreements, adapter-digest disagreements, and positive certificate checks. Report synthetic classifications and source-binding expectations separately. Preserve original failure denominators and record any new disagreement without redefining the contract post hoc.

Acceptance: complete pinned input/source/freeze identities and original verification; all 5,832 exports structurally valid and adapter digests equal; new-model verdict agreement on every retained row; every positive original certificate replayed; all thirty control expectations including the two deliberate binding gaps; all transactional histories consistent. Run full unit tests, complete analysis and independent recomputation. If no new retained discrepancy is found, report it directly.

## Limits

Known bounded traces, common high-level contract assumptions, trusted coherent snapshots and controlled process boundaries. Separate source code is not an independent observer or a proof of specification completeness. Standalone schema/model checking cannot establish completeness or truthful origin. Pinned-source equality does not authenticate future external records. No scheduler exhaustiveness, arbitrary-history correctness, fairness, caller authentication, storage/power durability, database-byte or lifetime-work bound follows. No new live-process denominator is created.
