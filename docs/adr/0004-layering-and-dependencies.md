---
type: ADR
id: "0004"
title: "Layering and dependency policy"
status: active
provisional: false
date: 2026-12-17
replaces: []
superseded_by: null
depends_on: []
evidence: []
blocked_by: []
---

# ADR-0004: Layering and dependency policy

## Context
`perdix` (coordinate objects) and `atlas` (earth functions) depend on each other's constants today, and `_internal.autoimport` imports every submodule when the package is imported; it configures logging as a side effect. iris consumes ergaleiothiki and must not depend on its internals.

## Decision
1. Runtime dependencies are the standard library only. `pyproj` and `geopandas` are development or optional test dependencies.
2. Layers, top depends on bottom: `ergaleiothiki.atlas`, then `ergaleiothiki.perdix`, then `ergaleiothiki.crs | ergaleiothiki.geodesy` (independent leaves). `crs` holds the table and its rules (ADR 0002), `geodesy` the maths and the ellipsoid constants (ADR 0003). An import-linter `layers` contract enforces it.
3. No autoimport. Each `__init__` lists its exports explicitly in `__all__`. Importing a package changes nothing: no logging configuration, no environment, no files. Modules log through `logging.getLogger(__name__)` and add no handlers.
4. The CRS table is package data, read with `importlib.resources`; a test builds the wheel and checks that it contains the table.
5. Other packages import only what a package exports in its `__init__`. iris enforces this with a contract test.

## Activation criteria (decision boundary)
**Firm now:** items 1 to 5 (no open gate). Activation by the human.

## Rationale
Leaves without dependencies keep the maths testable and the import cheap. The autoimport side effect already broke an iris test once (root logging handler).

## Consequences
Pro: no cycle, no side effect at import, a checked boundary. Con: the move to `crs` and `geodesy` touches imports in tests; explicit exports must be kept in step.

## Alternatives considered
Keep the two packages and extract nothing (the cycle stays); a single module (the table and the maths would share a file).

## Related
ADR 0002, ADR 0003; the iris side is in `docs/ARCHITECTURE.md` of iris.
