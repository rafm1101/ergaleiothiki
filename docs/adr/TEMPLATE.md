---
type: ADR
id: "0000"
title: "Short decision title"
status: draft            # draft | active | superseded | retired | withdrawn
provisional: false       # true while any gate below is open
date: YYYY-MM-DD
replaces: []             # IDs this ADR takes over, for example ["0003"]
superseded_by: null
depends_on: []           # IDs this decision relies on; another repository as "repo:ID", for example "iris:0004"
evidence: []             # spikes and measurements, for example ["spikes/grid-zones.md"]
blocked_by: []           # open gates, for example ["G1", "G2"]; empty when nothing is open
---

# ADR-0000: Short decision title

## Context
What forces and measured facts lead to this decision.

## Decision
Numbered, each item one decision that can be checked.

## Activation criteria (decision boundary)
**Firm now** (implementation may rely on these): list of the decision items that are settled, with their evidence.

**Provisional parts and gates**

| Gate | Condition (measurable) | Evidence source | If the condition fails |
| :--- | :--- | :--- | :--- |
| G1 | | | |

**Active when:** every gate is met, or the human waives it with a written note, and the human sets `status: active` and `provisional: false` (ADR 0001). A draft without gates (`blocked_by: []`) needs only the human's activation.

## Rationale

## Consequences
Pro and con.

## Alternatives considered

## Related
