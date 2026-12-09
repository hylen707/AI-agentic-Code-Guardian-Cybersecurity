# Phase 26: external trace structure, API semantics and source identity

[Documentation index](README.md) · [Frozen protocol](TRACE_PROTOCOL.md) · [Normative contract](TRACE_CONTRACT.md) · [Manifest](../experiments/tasks/trace-eval-v1/manifest.json) · [Thirty controls](../experiments/tasks/trace-eval-v1/controls.json)

## Question and result

Phase 25's two searches share an API transition function and its observation adapter. Phase 26 defines an external event contract, implements its transitions as a separate immutable machine, and exports directly from the original retained rows. Does that implementation agree on every history and certificate, and what does a valid record say about observation completeness?

All **5,832 retained histories** export as valid external records. They contain **104,056 derived events** and **56,968 snapshots**, including repeated observations. Every independently decoded observation digest and every whole-history verdict agrees with Phase 25. Transactional admission remains consistent in **1,944/1,944 histories**; all **5,160 positive retained certificates** replay successfully in the separate model. No new retained discrepancy was found; all 672 earlier inconsistent histories stay inconsistent.

All **705 tests** pass, including **34 new regressions**. Independent recomputation passes six acceptance criteria and revalidates Phase 25 and its original corpora. This is known-data analysis and interchange validation. It adds no new mechanism execution dataset.

Thirty frozen controls distinguish **twelve invalid records**, **three structurally valid but inconsistent histories**, and **fifteen consistent supplied records**. Two of those consistent records omit or coherently rewrite source content and fail source comparison. Internal consistency alone cannot establish a complete or truthful observation record.

## Frozen contract and retained evidence

The protocol, normative contract, manifest and exact controls were frozen at [`952ec03`](https://github.com/hylen707/AI-agentic-Code-Guardian-Cybersecurity/commit/952ec039c9881a9ab27fffeb094f8d4eaf74159b), parent Phase 25 main `1b8077d611ef9f20adafd3c1805a6162c35a6ef4`, before the new exporter, parser, model and checker were implemented. Earlier execution outcomes and Phase 25 results were already known. No blind-holdout interpretation is justified.

The manifest pins six retained artifacts: Phase 23/24 raw archives and metadata, plus the Phase 25 analysis archive and metadata. Source verification compares their hashes and bytes with the Git base, compares the four frozen inputs with the freeze commit, and preserves inherited application, worker, transport, adapter, model and verifier source bytes. New analysis records bind the original corpus, row, raw-line digest, case, treatment and original order/placement.

## Three separate obligations

| Obligation | Evidence used | What a pass establishes | Remaining limit |
|---|---|---|---|
| Wire and lifecycle validity | Exact JSON fields, event sequence, call lifecycle and bounds | A record obeys the interchange schema. | It may describe an impossible API result. |
| Observable API consistency | Inputs, exact replies, snapshots and one operation order | The supplied record has a contract explanation. | Its producer may have omitted or rewritten observations. |
| Equality to a complete selected source | Fresh direct export from pinned, validated original rows | Supplied event content matches that source. | The selected observer/source is still trusted. |

The external format has ordered `invoke`, `return`, `crash` and `snapshot` events. Duplicate keys, nonfinite JSON numbers, booleans/floats in integer positions, unsupported fields/methods, reused IDs, orphan or repeated completions, backward clocks, sequence gaps and missing initial/terminal snapshots are invalid. The fixed bounds are **five calls, sixteen snapshots and twenty-six events**; an exceeded bound is a visible failure.

A valid but wrong state or reply is inconsistent rather than malformed. Structural validation deliberately does not discard retired receipt membership or excess logical results. Object-key order, whitespace and equivalent Unicode escapes preserve canonical content. Event sequence resolves equal clock values; a regression ensures a returned call precedes a later invocation even when their integer clocks match. These controller clocks do not measure latency.

## Separate implementation and integration checks

`trace_export.py` derives endpoints and snapshots directly from retained initial, prefix, child-boundary, settled, closure, final and publication-control data. It does not import the old observation adapter. `external_trace.py` decodes each snapshot frame without copying a later reply into an earlier pending history. Its observation projection must match the pinned Phase 25 digest exactly for every row.

`trace_spec.py` implements the normative transition table using an immutable machine and typed retained receipts. It does not import earlier transition logic. Epoch checks precede lookup, lookup precedes capacity and closure, first decisions retain their original outcome, and historical replay never reinstalls authority. Retirement clears old results while grants remain append-only. Exact busy replies are no-effect decisions; the earlier transaction verifier still justifies actual contention.

The new order/cut enumeration receives no baseline verdict, certificate or expected label. It enumerates included no-reply calls and full orders, reproduces exact outputs with the separate machine, and checks feasible nondecreasing snapshot cuts, invocation availability, real-time order and effect deadlines. Certificate replay is a separate path that performs no search. All 5,160 retained positive certificates and nine positive translated semantic-control certificates are checked; the nine control checks are recorded in the unit output and are outside the retained-history denominator.

The independent core uses only new contract code and the standard library. An AST regression rejects imports of the original model, adapter, frontier, oracle, mechanism or harness. The integration driver can import the older verifier to establish a validated baseline, but it cannot steer the new search. Separate source code reduces direct implementation coupling; it does not establish independent observation or eliminate common conceptual assumptions.

## Retained-record results

The consistency column counts complete histories. Events are derived interchange events, snapshots can repeat, and certificates exist only for positive histories. These are not new process counts or independent population samples.

| Corpus | Treatment | Original group | Valid / retained | Events | Snapshots | Consistent / retained | Verdict differences | Valid certificates |
|---|---|---|---:|---:|---:|---:|---:|---:|
| dual-v1 | `erase_only` | ab | 540/540 | 9,012 | 5,052 | 449/540 | 0 | 449 |
| dual-v1 | `erase_only` | ba | 540/540 | 9,012 | 5,052 | 449/540 | 0 | 449 |
| dual-v1 | `cached_floor` | ab | 540/540 | 8,972 | 5,012 | 525/540 | 0 | 525 |
| dual-v1 | `cached_floor` | ba | 540/540 | 8,972 | 5,012 | 525/540 | 0 | 525 |
| dual-v1 | `atomic_floor` | ab | 540/540 | 8,880 | 4,920 | 540/540 | 0 | 540 |
| dual-v1 | `atomic_floor` | ba | 540/540 | 8,880 | 4,920 | 540/540 | 0 | 540 |
| third-v1 | `erase_only` | before | 288/288 | 5,616 | 3,024 | 176/288 | 0 | 176 |
| third-v1 | `erase_only` | between | 288/288 | 5,616 | 3,024 | 172/288 | 0 | 172 |
| third-v1 | `erase_only` | after | 288/288 | 5,616 | 3,024 | 176/288 | 0 | 176 |
| third-v1 | `cached_floor` | before | 288/288 | 5,616 | 3,024 | 236/288 | 0 | 236 |
| third-v1 | `cached_floor` | between | 288/288 | 5,616 | 3,024 | 244/288 | 0 | 244 |
| third-v1 | `cached_floor` | after | 288/288 | 5,616 | 3,024 | 264/288 | 0 | 264 |
| third-v1 | `atomic_floor` | before | 288/288 | 5,544 | 2,952 | 288/288 | 0 | 288 |
| third-v1 | `atomic_floor` | between | 288/288 | 5,544 | 2,952 | 288/288 | 0 | 288 |
| third-v1 | `atomic_floor` | after | 288/288 | 5,544 | 2,952 | 288/288 | 0 | 288 |

There are **zero invalid retained records, analysis/infrastructure errors, adapter-digest disagreements, verdict disagreements or failed positive certificates**. Both source groups of Phase 23 and all three placements of Phase 24 retain their earlier results. Erase-only, cached and transactional admission respectively have 1,422, 1,794 and 1,944 consistent histories out of 1,944 each. All 56,968 snapshots are retained in the interchange output.

## Controls and the observer-completeness boundary

All classifications and source-binding expectations were fixed before implementing the new checker. Labels are evaluated only after the result. A dash means no source anchor is supplied for that control.

| Control | Expected classification | Observed classification | Expected / observed source comparison |
|---|---|---|---|
| `joint_empty` | consistent | consistent | — / — |
| `joint_pending_then_recorded` | consistent | consistent | — / — |
| `joint_producer_a_resolved` | consistent | consistent | — / — |
| `joint_producer_b_resolved` | consistent | consistent | — / — |
| `joint_producer_swap` | inconsistent | inconsistent | — / — |
| `joint_forgotten_effect` | inconsistent | inconsistent | — / — |
| `joint_late_replay` | consistent | consistent | — / — |
| `joint_delayed_busy` | consistent | consistent | — / — |
| `joint_crash_without_effect` | consistent | consistent | — / — |
| `joint_crash_with_effect` | consistent | consistent | — / — |
| `joint_invalid_first_reply` | inconsistent | inconsistent | — / — |
| `joint_changed_intent` | consistent | consistent | — / — |
| `duplicate_invocation` | invalid | invalid | — / — |
| `orphan_return` | invalid | invalid | — / — |
| `duplicate_return` | invalid | invalid | — / — |
| `crash_after_return` | invalid | invalid | — / — |
| `backward_clock` | invalid | invalid | — / — |
| `sequence_gap` | invalid | invalid | — / — |
| `unknown_method` | invalid | invalid | — / — |
| `boolean_time` | invalid | invalid | — / — |
| `float_request_owner` | invalid | invalid | — / — |
| `missing_terminal_snapshot` | invalid | invalid | — / — |
| `duplicate_json_key` | invalid | invalid | — / — |
| `nonfinite_json` | invalid | invalid | — / — |
| `pretty_json` | consistent | consistent | match / match |
| `reordered_object_keys` | consistent | consistent | match / match |
| `escaped_unicode` | consistent | consistent | match / match |
| `live_tail` | consistent | consistent | — / — |
| `unbound_snapshot_omission` | consistent | consistent | different / different |
| `unbound_coherent_rewrite` | consistent | consistent | different / different |

**Omitted constraining snapshot.** The original producer-swap control has a visible A effect before B is invoked, yet later replies assign the original effect to B. The complete record is inconsistent. Removing just that intermediate snapshot leaves a supplied record with a valid B-before-A explanation. Its event sequence is renumbered, so schema validation cannot reveal the omission. Standalone analysis passes; comparison with the selected complete source fails.

**Coherent rewrite.** A second control changes the requested owner and every matching returned/stored/granted owner. Both the original and rewritten records satisfy the API contract. Their canonical source identities differ. A consumer checking only a digest supplied alongside the edited data gains no source guarantee.

**Benign formatting.** Pretty printing, reversed object-key order and Unicode escaping all preserve source comparison. The anchor checks event content rather than byte-for-byte presentation. Invalid lifecycle controls are rejected rather than counted as API contradictions, while the three translated semantic contradictions remain validly encoded negative histories.

## Verification and reproduction

The retained run uses Python 3.12.16 on Linux. All 705 tests pass, including strict schema/lifecycle errors, independent short API path comparisons, immutable state, historical outcomes, source omission with a recomputed archive hash, failure retention and import isolation. New tests also replay the nine positive Phase 25 abstract certificates with the separate model.

```bash
python -m unittest discover -s tests -v
python experiments/run_trace_analysis.py \
  --output /tmp/codeguardian-trace-v1.jsonl.gz \
  --freeze-commit 952ec039c9881a9ab27fffeb094f8d4eaf74159b
python experiments/verify_trace_results.py /tmp/codeguardian-trace-v1.metadata.json
```

For direct retained verification, run `python experiments/verify_trace_results.py experiments/results/2026-12-09-trace-v1.metadata.json`. The base is fixed in the frozen manifest. Both commands verify Phase 25, which revalidates the original Phase 23/24 evidence, then reconstruct the new analysis. The verifier rejects changed sources, pins, frozen inputs, missing/extra rows and altered canonical exports even when an enclosing archive hash has been recomputed. A formatting-only change can preserve content binding.

For standalone interchange use, pass UTF-8 text to `experiments.external_trace.classification(wire)`; it returns `invalid`, `inconsistent` or `consistent`. `matches_source(wire, source_wire)` adds equality to a selected valid source. The consumer must establish that source's trust separately.

| Artifact | Content |
|---|---|
| [External analysis records](../experiments/results/2026-12-09-trace-v1.jsonl.gz) | All 5,832 derived wire documents, source bindings, digests, verdicts and certificate results. |
| [Metadata](../experiments/results/2026-12-09-trace-v1.metadata.json) | Source/freeze/manifest identities, baseline verification, thirty controls and grouped measures. |
| [Independent verification](../experiments/results/2026-12-09-trace-v1-verification.json) | Recomputed results and six acceptance criteria. |
| [Full test output](../experiments/results/2026-12-09-trace-v1-tests.txt) | All 705 passing tests. |
| [Execution record](../experiments/results/2026-12-09-trace-v1-execution.json) | Actual commands, UTC start times, elapsed times and observed exits. |

The compressed derived archive is **807,130 bytes**. Original process streams and artifacts remain byte-identical; follow each analysis row to its pinned original raw line. The full suite exercises fixtures, while the analysis commands create no new live-process experiment denominator.

## Limits and next boundary

Known finite records, at most five calls and sixteen snapshots, controlled process boundaries and a trusted coherent source observer. The new transition implementation and external lifecycle remove direct code reuse at two earlier boundaries, but they can share specification assumptions and mistakes. Matching retained verdicts is bounded corroboration, not an unbounded proof.

Standalone consistency does not prove completeness, truthful origin or authentication. Pinned-source equality establishes which selected record was checked, not that the observer itself reported reality. No new application failure, scheduler completeness, fairness, host/storage/power durability, physical database bound or lifetime-work guarantee is established. A next boundary is the observation-collection pipeline under deliberate dropped, duplicated or delayed events, compared with a separately committed reference record.
