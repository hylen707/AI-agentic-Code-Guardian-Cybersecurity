# CodeGuardian observable trace contract v1

This document specifies an external interchange format and an abstract API contract. It does not authenticate an observer or prove that omitted events never occurred. Phase 26 implements this contract separately from the Phase 22/25 specification and adapters.

## Wire format and lifecycle

One UTF-8 JSON object has exactly `schema_version: "codeguardian-trace-v1"` and `events`. Duplicate object keys at any depth, nonfinite numbers and non-UTF-8 strings are invalid. Whitespace, object-key order and equivalent Unicode escapes have no semantic meaning. Canonical identity uses sorted keys, compact separators and literal UTF-8.

Each event has contiguous integer `seq` beginning at zero, nonnegative integer `time`, and `kind`. Time is nondecreasing; event sequence resolves equal times. Integers are exact JSON integers in 0..2^63-1; booleans and floating-point numbers are not integers. At most five call identities, sixteen snapshots and twenty-six events are allowed. Out-of-bound input fails visibly.

| Kind | Additional exact fields | Rule |
|---|---|---|
| `invoke` | `call`, `method`, `input` | A nonempty UTF-8 call ID of at most 128 characters, used once; one supported method and its exact input. |
| `return` | `call`, `output` | An existing live call, ended once; output is a JSON object. Its exact typed content is checked by the API model. |
| `crash` | `call` | An existing live call, ended once without a reply. |
| `snapshot` | `state` | A coherent application projection; no caller lifecycle fields. |

The first event is a snapshot at time zero and the last event is a snapshot. There are no calls before the initial snapshot. Calls can still be pending at the final snapshot. A later reply cannot alter an earlier frame. A schema-valid state or output that contradicts the API contract is **inconsistent**, distinct from an **invalid** wire document.

## Application projection

The exact state fields are `active_recovery_epoch`, `authority`, `publication_epoch`, `grants`, `receipts`. Epochs, authority owner/token and request numeric inputs are positive integers. `publication_epoch` is 1 or 2. Authority has exactly `owner`, `token`. Each grant has exactly `token`, `owner`, `previous`, with nonnegative `previous`. Receipts contain the four replacement input fields and JSON-object `outcome`. Receipt and grant arrays preserve their order. Structural validation does not enforce current-epoch membership or capacity: otherwise unsafe observations would be discarded as malformed.

Initial state: recovery epoch 1; authority owner/token 1/1; publication epoch 1; one grant `(token=1, owner=1, previous=0)`; no receipts. The result capacity is two. Receipts sort by recovery epoch then request ID. Grants append and are never erased by recovery retirement.

## Sequential API transitions

Request IDs are UTF-8 strings of 1..128 characters without control characters. Only the listed input fields are accepted. Responses below have exactly the stated fields. A replacement response always includes its input `recovery_epoch` and `request_id` in addition to `status` and the listed additions.

| Method | Exact input | Transition and response |
|---|---|---|
| `advance_epoch` | `expected_epoch` | Mismatch: no effect, `epoch_conflict` with `active_recovery_epoch`. Match: increment recovery epoch, remove receipts below it; return `advanced` with `previous_epoch`, `active_recovery_epoch`, `removed_receipts`. |
| `migrate_once` | `owner`, `token` | Already at publication epoch 2: no effect, `completed` with `active_epoch: 2`. Otherwise mismatched authority: no effect, `stale_lease` with `active_epoch: 1`. Match: set publication epoch 2; return `migrated` with `active_epoch: 2`, input owner/token. |
| `replace_once` | `recovery_epoch`, `request_id`, `expected_token`, `owner` | Apply the ordered rules below. |

Replacement rules, in order:

1. An epoch below/above the active recovery epoch returns `retired` / `future_epoch` with `active_recovery_epoch`; no receipt or grant.
2. For a current-epoch retained ID, different exact input returns `request_conflict`. Identical input returns `replayed` with the retained original `outcome`. Neither changes authority or results.
3. A fresh ID when two results are retained returns `capacity_exhausted` with `capacity: 2`; it binds no ID.
4. Otherwise persist one original decision. Publication already closed yields outcome `completed` with `active_epoch: 2`. An unexpected token yields outcome `conflict` with the current `lease`. A matching token changes authority to the requested owner and token+1, appends a grant, and yields outcome `reclaimed` with new `lease` and `previous` token.
5. Retain the full input/outcome and return `recorded` with that outcome. Lookup precedes capacity and publication closure. A historical outcome never reinstalls authority.

A returned `busy` is an exact no-effect outcome, with `sqlite_errorcode: 5` and replacement identity fields for `replace_once`. Actual writer contention remains justified by original trace validation, outside this observable API model. A crashed or pending call may have an ordinary transition without a reply; a busy alternative cannot be used to justify a visible mutation.

## One execution explanation

Select all replied calls and any subset of pending/crashed calls. Each included identity takes effect once within its invocation/termination interval. Completed-before-invoked real-time order is preserved. At every snapshot, a nondecreasing cut of this one operation order must reproduce the exact state; all included terminated calls must already have taken effect. Pending calls cannot take effect before invocation. An earlier effect cannot disappear or change producer. Included crashed calls take effect before their observed termination; omitted calls have no effect. Delayed no-effect reads can return an earlier captured result after retirement.

A positive certificate supplies operation IDs, times, predicted answers, observation cuts and omitted/deferred IDs. Check every field and every state/reply against the separate transition model; a terminal-state match is insufficient.

## Binding and trust

Standalone validation answers only whether the supplied record is structurally valid and has an API explanation. Removing a constraining snapshot or coherently rewriting a call and its effects can leave another valid record. A consumer requiring the complete retained observation sequence must additionally compare canonical event content with an independently reconstructed source-bound export. Formatting-only changes preserve that identity; missing or rewritten events do not.

For Phase 26 the trust anchor is the pinned original raw line and its validated corpus, not a caller-supplied digest. The exporter independently derives API endpoints and snapshots directly from retained rows. Comparison with the Phase 25 observation digest checks agreement with its separate adapter. Hashes establish equality to a selected source, not truthful observation, trusted origin or cryptographic authentication of a remote producer.
