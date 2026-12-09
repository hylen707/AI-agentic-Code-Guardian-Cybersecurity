# Documentation

CodeGuardian studies the continuity between an authorization decision and the object, content, committed state, or request intent eventually used, recovered, or repeated. Start with the route matching your purpose.

| Purpose | Reading route |
|---|---|
| Understand the research | [Project overview](../README.md) → [research statement](RESEARCH_STATEMENT.md) → [threat model and limits](LIMITATIONS.md) |
| Reproduce a result | [Experiment guide](../experiments/README.md) → relevant manifest/protocol below → [evidence map](EVIDENCE.md) |
| Review the implementation | [Architecture](ARCHITECTURE.md) → [source guide](../src/README.md) → [evaluation standards](EXPERIMENT_PLAN.md) |
| Audit a claim | [Evidence map](EVIDENCE.md) → raw records and summary → corresponding findings |

## Research and evaluation

| Document | Responsibility |
|---|---|
| [Research statement](RESEARCH_STATEMENT.md) | Abstract, technical argument, contribution, and attribution |
| [Threat model and limits](LIMITATIONS.md) | Controlled adversarial actions, trusted components, assumptions, and validity threats |
| [Evidence map](EVIDENCE.md) | Claim → conditions and denominator → raw records and summary → interpretation |
| [Study map and evaluation standards](EXPERIMENT_PLAN.md) | Outcome definitions, controls, and requirements for future protocols |
| [Architecture](ARCHITECTURE.md) | Component interfaces, execution order, and trust boundaries |
| [Experiment guide](../experiments/README.md) | Environment, executable commands, expected outputs, and provenance |

## Study-specific methods and results

| Stage | Method | Result |
|---|---|---|
| 1. Policy conformance | [v3 case design](../experiments/cases/v3/README.md); v1–v3 overlap | [Verification record](../experiments/results/2026-10-25T16-05-40Z-verification.json) |
| 2. Paired replay | [Replay protocol](REPLAY_PROTOCOL.md) | [Replay findings](REPLAY_FINDINGS.md) |
| 3. Resolved targets | [Gate protocol](GATE_PROTOCOL.md); development and supplemental suites stay separate | [Gate findings](GATE_FINDINGS.md) |
| 4. Hardlink identity | [Identity protocol](IDENTITY_PROTOCOL.md) | [Identity findings](IDENTITY_FINDINGS.md) |
| 5. Pathname replacement | [Replacement protocol](RACE_PROTOCOL.md) | [Replacement findings](RACE_FINDINGS.md) |
| 6. Same-inode content mutation | [Content protocol](CONTENT_PROTOCOL.md) | [Content findings](CONTENT_FINDINGS.md) |
| 7. Approval revisions | [Revision analysis plan](REVISION_PROTOCOL.md); freeze before measurement, after drafts | [Revision findings](REVISION_FINDINGS.md) |
| 8. Publication recovery | [Recovery protocol](RECOVERY_PROTOCOL.md); freeze before implementation | [Recovery findings](RECOVERY_FINDINGS.md) |
| 9. Publication retries | [Retry protocol](RETRY_PROTOCOL.md); freeze before implementation | [Retry findings](RETRY_FINDINGS.md) |
| 10. Receipt retirement | [Retirement protocol](RETIREMENT_PROTOCOL.md); freeze before implementation | [Retirement findings](RETIREMENT_FINDINGS.md) |
| 11. Admission/retirement overlap | [Overlap protocol](OVERLAP_PROTOCOL.md); freeze before implementation | [Overlap findings](OVERLAP_FINDINGS.md) |
| 12. Same-ID caller outcomes | [Caller protocol](CALLER_PROTOCOL.md); freeze before implementation | [Caller findings](CALLER_FINDINGS.md) |
| 13. Resolution/retirement overlap | [Resolution protocol](RESOLUTION_PROTOCOL.md); freeze before implementation | [Resolution findings](RESOLUTION_FINDINGS.md) |
| 14. Compact receipt recovery | [Compaction protocol](COMPACTION_PROTOCOL.md); freeze before implementation | [Compaction findings](COMPACTION_FINDINGS.md) |
| 15. Concurrent source selection | [Selection protocol](SELECTION_PROTOCOL.md); freeze before implementation | [Selection findings](SELECTION_FINDINGS.md) |
| 16. Bounded migration progress | [Progress protocol](PROGRESS_PROTOCOL.md); freeze before implementation | [Progress findings](PROGRESS_FINDINGS.md) |
| 17. Restart accounting and outcome | [Restart protocol](RESTART_PROTOCOL.md); freeze before implementation | [Restart findings](RESTART_FINDINGS.md) |
| 18. Overlapping recovery | [Resume protocol](RESUME_PROTOCOL.md); freeze before implementation | [Resume findings](RESUME_FINDINGS.md) |
| 19. Reusable authority and fencing | [Reclaim protocol](RECLAIM_PROTOCOL.md); freeze before implementation | [Reclaim findings](RECLAIM_FINDINGS.md) |
| 20. Recovery-request results | [Request protocol](REQUEST_PROTOCOL.md); freeze before implementation | [Request findings](REQUEST_FINDINGS.md) |
| 21. Bounded recovery results | [Retention protocol](RETENTION_PROTOCOL.md); freeze before implementation | [Retention findings](RETENTION_FINDINGS.md) |
| 22. Generated recovery histories | [Exploration protocol](EXPLORATION_PROTOCOL.md); grammar frozen before implementation | [Exploration findings](EXPLORATION_FINDINGS.md) |
| 23. Independently paused callers | [Dual protocol](DUAL_PROTOCOL.md); grammar frozen before implementation | [Dual findings](DUAL_FINDINGS.md) |
| 24. Controlled third caller | [Third-caller protocol](THIRD_PROTOCOL.md); grammar frozen before implementation | [Third-caller findings](THIRD_FINDINGS.md) |
| 25. Joint observation witnesses | [Joint-analysis protocol](JOINT_PROTOCOL.md); analysis and controls frozen before implementation | [Joint-analysis findings](JOINT_FINDINGS.md) |
| 26. External trace contract | [Trace protocol](TRACE_PROTOCOL.md) and [contract](TRACE_CONTRACT.md); inputs frozen before implementation | [Trace findings](TRACE_FINDINGS.md) |

## Rationale and history

- [Project rationale](IDEATION_REPORT.md): original motivation and proposed scope; read completed results through the evidence map.
- [Research log](RESEARCH_LOG.md): dated questions, decisions, negative results, and interpretation.
- [Changelog](CHANGELOG.md): implemented changes and their validation.
- [Reflection notes](REFLECTION_NOTES.md): evidence-linked prompts for the author's own account.
- [Documentation benchmark](DOCUMENTATION_BENCHMARK.md): official reference projects, observed documentation patterns, and application decisions.

The README is the entry point; this index owns navigation. The research statement owns the argument, the experiment guide owns execution instructions, and the evidence map owns cross-study artifact lookup. Frozen protocols, measured manifests, and raw evidence retain their historical contents. A later finding refines a claim through a new record rather than silently changing an earlier result.

## Latest prospective analysis

[Phase 26 protocol](TRACE_PROTOCOL.md) and [external contract](TRACE_CONTRACT.md) → [separate-model findings](TRACE_FINDINGS.md) → [source binding and independent checking](TRACE_FINDINGS.md#verification-and-reproduction). Pinned Phase 23/24 histories and Phase 25 certificates are reused without adding live-process counts. Structural validity, API consistency and equality to a selected complete source remain separate obligations. Earlier studies retain their own contracts and evidence.

## Follow-up pilots

[Simultaneous resumption](RESUMPTION_FINDINGS.md) records an exploratory two-process continuation of Phase 17, with its separate response contract, raw evidence, reproduction commands and limits.
