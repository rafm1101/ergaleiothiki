---
type: ADR
id: "0001"
title: "Record decisions as ADRs"
status: active
provisional: false
date: 2026-12-16
replaces: []
superseded_by: null
depends_on: []
evidence: []
blocked_by: []
---

# ADR-0001: Record decisions as ADRs

## Context
ergaleiothiki and iris are developed by one person and consumed through a private index. Several decisions are open before the work on CRS-aware coordinates can start: the CRS model, the meaning of a box, the layering of the package. They are written down first, with the measurements that still decide them.

## Decision
1. A decision that code relies on, or that changes behaviour users see, is recorded as an ADR in `docs/adr/` before the code relies on it. The file is `NNNN-short-slug.md` and follows `TEMPLATE.md`.
2. IDs are four digits, sequential per repository and never reused. A reference to another repository is written `repo:ID`, for example `iris:0004`.
3. Statuses are `draft`, `active`, `superseded`, `retired` and `withdrawn`. Only the human sets `active`.
4. A draft with open gates has `provisional: true` and `blocked_by` lists the gates. Each gate is measurable, names its evidence source and says what happens if the condition fails.
5. Code and other documents rely only on the firm parts of a provisional ADR.
6. An ADR is at most one page. Measurements go to the file named in `evidence`, not into the ADR.
7. A decision is changed by a new ADR that lists the old one in `replaces`. The old one gets `superseded_by` and the status `superseded`. A decision that was never activated and is dropped is `withdrawn`.
8. `docs/adr/README.md` lists every ADR with its status, and the decisions that are planned but not yet written.

## Activation criteria (decision boundary)
**Firm now:** items 1 to 8. This ADR has no gates.

**Active when:** the human sets `status: active`.

## Rationale
Decisions made in a chat or in a plan are lost when the context is lost. A short file per decision stays with the code, can be cited from tests and pull requests, and shows what was known when it was made. Gates keep unfinished decisions from being treated as settled.

## Consequences
Pro: decisions are findable and citable; provisional decisions are visibly provisional.
Con: a small writing cost per decision; the index must be kept in step.

## Alternatives considered
- Decisions only in the plan documents: the plan ends with the initiative, the ADRs stay.
- One ADR sequence across both repositories: couples the repositories; `repo:ID` references are enough.

## Related
`TEMPLATE.md`; `../ARCHITECTURE.md` (decision hierarchy).
