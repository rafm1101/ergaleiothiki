---
type: Conventions
title: "Coding conventions for ergaleiothiki"
status: draft
date: 2026-12-16
revision: 1
---

# Coding conventions

These rules apply to new and touched code in `ergaleiothiki/` and its tests. Existing code is not renamed in bulk. They are adapted from the conventions of apollon (revision 5); the differences are listed in section 7.

The tools enforce what they can (`pyproject.toml`, `.pre-commit-config.yaml`). This document covers what they cannot.

## 1. Tools

| Tool | Role |
| :--- | :--- |
| `ruff format` | Formatter |
| `ruff check` | Linter and import order |
| `mypy` | Type checker |
| `vulture` | Dead code; the public API is listed in `vulture_whitelist.py` |
| `docsig` | Docstrings against signatures |
| `import-linter` | Layering and dependency contracts in `pyproject.toml` |
| `nbstripout` | No outputs in committed notebooks |

Code is done when all pass with no suppressions. If one is unavoidable, it names the rule, and the line before it says why (the suppression itself stays on the line it suppresses).

## 2. Names

### 2.1 Functions start with a verb

Choose the verb by what the function does. If none fits, prefer a plain English verb over a vague one (`handle`, `process`, `do`, `manage` are not allowed).

| Verb | Meaning | Returns |
| :--- | :--- | :--- |
| `read_` / `write_` | Bytes or text from or to a medium (file, network) | text or bytes / None |
| `load_` / `save_` | Like read and write, plus parsing or serializing | an object / None |
| `parse_` | Text into a structure, no I/O | the structure; raises on invalid input |
| `render_` / `format_` | A structure into text, no I/O | text |
| `compute_` | A pure calculation | the value |
| `build_` | Assemble an in-memory object from parts | the object |
| `create_` / `delete_` | Make or remove an external resource (file, folder, process) | the resource handle / None |
| `find_` | Search that may fail | the item or None |
| `get_` | Lookup that must succeed | the item; raises otherwise |
| `list_` | Enumerate | a collection |
| `select_` / `filter_` | Choose a subset | a collection |
| `count_` | Count | an int |
| `extract_` | Take a part out of a whole | the part |
| `convert_` | Change format A into format B | the converted value |
| `merge_` | Combine several into one | the combination |
| `resolve_` | Follow a reference to its target | the target |
| `check_` | Judge against rules | findings; never raises for a failed rule |
| `validate_` | Enforce rules | None; raises on the first violation |
| `apply_` | Apply a change to a state | the new state or None |
| `run_` | Execute a process or a pipeline step | its result |
| `fetch_` / `send_` | Network request / message | the response / None |
| `report_` | Write progress or results for a person | None or a status code |

Predicates are named `is_`, `has_` or `can_` and return `bool`. Exceptions to the verb rule: `main`, test functions (`test_<behaviour>`), properties (nouns, because they read as attributes), and dunder methods.

### 2.2 Variables, parameters, attributes

- Descriptive nouns: `tile_ids`, `missing_tiles`, `radius_km`. Collections are plural; a mapping is named for what it maps (`product_of_tile`).
- Units go into the name. SI units and their common multiples use their usual symbols (`radius_km`, `timeout_s`, `size_kb`); the angle in degrees is `_deg` (`tile_size_deg`); other units are written out (`size_bytes`, `budget_tokens`).
- Booleans read as statements: `is_passing`, `has_sidecar`. Boolean parameters are keyword-only (after `*`).
- No abbreviations, with two exceptions: single letters in comprehensions and short loops over an obvious range, and the accepted acronyms below. Abbreviations such as `ctx`, `cfg` or `tmp` are spelled out.
- Accepted acronyms: `id`, `url`, `http`, `json`, `csv`, `md5`, `sha`, and the domain terms `dem`, `crs`, `epsg`, `gcs`, `ccs`, `utm`. `ds` (dataset) and `da` (data array) are accepted for local variables, by analogy with `df`. Each domain term is defined in `GLOSSARY.md`.
- Constants are `UPPER_SNAKE_CASE` at module level; a magic number gets a named constant, and its source goes into a comment on the line before it.
- Module names start with a verb when the module is a command, and are nouns when it is a library.

### 2.3 Imports

- `import` of a module or a `from` import of a public name are both accepted. Order and layout are left to ruff (isort), which combines the names of one module on one line (`from iris.datasets.tiles import Tile, TileSchema`); they are not formatted by hand. Prefer the module form where a bare name would be ambiguous (`import dataclasses`, `import pathlib`).
- A local name must not equal the name of an imported module.

## 3. Types and data

- Every function has full type hints. `Any` only for decoded, not yet validated JSON, behind a named alias (`JsonValue`).
- Data the package owns (tiles, areas, locations, records read from sidecars) is `@dataclasses.dataclass(frozen=True, slots=True)`. Existing dataclasses are not changed to add `slots`. Mutable dataclasses only where a record is built up step by step, and then not shared.
- **Why `slots=True`** (owner 2026-12-16). A slotted instance has no `__dict__`: it holds exactly its declared fields, so an attribute that is not declared cannot be added by accident, which matters most for the mutable records. It also uses less memory and reads attributes slightly faster, which counts where many small records are created, such as tiles or products of a catalogue result. The cost: `functools.cached_property` does not work (compute the value in `__post_init__` or in a function), `weakref` needs `weakref_slot=True`, and a subclass of a slotted dataclass must be slotted too. Python 3.13 handles `dataclasses.replace`, copying and pickling of frozen slotted dataclasses.
- Untrusted input (a catalogue reply, a file a person edited) stays decoded JSON until a check has walked it and reported every problem. Only then is it converted into dataclasses.
- Closed sets of values are `enum.Enum` or a `Literal`, not bare strings, inside the package. At the boundary the string form is kept.

## 4. Structure

- A module has no side effects on import: no logging configuration, no reading of `.env` or the environment, no network, no file access. Values that depend on the environment are read by a function when they are needed.
- Library code does not print and does not configure logging. It uses `LOGGER = logging.getLogger(__name__)`. Never log a token, a header value or any secret.
- Paths use `pathlib.Path`; text files are read and written with `encoding="utf-8"`.
- Exceptions are specific. No bare `except` and no `except Exception` without re-raising; errors that are part of the result (a missing tile, a failed rule) are values, not exceptions, unless the caller asked for an exception.
- Absence is stated, never silent. A function that can return less than was asked for says so in its result or fails when the caller asked it to.
- A function does one thing; complexity at most 12. Split by rule or step.
- Public and private: a name without a leading underscore is the module's API; everything else starts with `_`. Keep the API small. Other packages import public names only.

## 5. Docstrings and comments

- Docstrings follow the numpy style, without types: the types are in the signature. The summary line is in the imperative ("Load …", "Compute …").
- Public functions, methods and classes have a full docstring: a summary, what the function does beyond the summary where that matters, and the sections `Parameters`, `Returns` and, where it raises on purpose, `Raises`. Each parameter gets a sentence that says what it means for the caller (its role, its unit, what `None` means), not its type.
- A class docstring describes the class. Each field of a public dataclass gets an attribute docstring, a string literal on the line after the field. The numpy `Attributes` section is not used.
- Private functions may have a one-line docstring.
- Comments are avoided: a name or a smaller function says it better. Where a comment is needed (a source, a reason the code cannot show), it stands on its own line before the code, never at the end of a line. Suppressions (`# noqa`, `# type: ignore`) are the exception, as they bind to their line.
- Section dividers are not used; the order of the module and its names give the structure.

## 6. Tests

- Tests live below `tests/` and follow the package structure: `tests/unit_tests/<package path>/test_<module>.py` for the behaviour of a module. ergaleiothiki has unit tests only; the behaviour that other code relies on (the coordinate objects and the box factories) is changed only through an ADR.
- Test names are `test_<function_name>` for the plain case and `test_<function_name>_given_<condition>` for the others.
- Tests run offline. HTTP is mocked (`httpx.MockTransport`); no test needs a token, a network or a data lake. Tests that touch the environment set it explicitly and never read a developer's `.env`.
- Behaviour at import time (logging, environment, dependencies) is tested in a fresh interpreter, because the test process has already imported the package.
- A characterisation test pins what the code does today. A defect found while writing it is a test marked `xfail(strict=True)` that states the intended behaviour and names the work package that fixes it; when the fix lands the test passes, strict mode fails it, and the marker is removed.
- A detector or rule is tested with a valid case and a mutation per rule, and with a control case it must not fire on.
- A rewrite of existing logic is checked for equal results on recorded inputs before the old version is removed.

## 7. Deviations from the apollon conventions

| Topic | apollon | here | Why |
| :--- | :--- | :--- | :--- |
| Imports | Import modules, not names | Both forms, layout by ruff | Existing code and downstream use import names (`from ergaleiothiki.perdix import AreaGCS`); rewriting them gains little |
| Acronyms | A fixed list | Extended by the domain terms above | They are the vocabulary of the field |
| Tool settings | Listed in the document | In `pyproject.toml` only | One place to change |
| vulture | Confidence at least 80 | Whitelist of the public API | Public functions are unused inside the package |
