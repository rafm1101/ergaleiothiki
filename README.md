# Ergaleiothiki

## Overview

Ergaleiothiki is the collection of tools, one of which is ergaleio. As such, the repository holds low level tools with almost no dependencies.

## Structure

### Actual

- `atlas`: Earth-related computations.
  - `earth`: Square in GCS coordinates, distance between two locations.
- `kiklos`: Circular conversions.
- `perdix`: Built-in basic types.
  - `coordinates`: 
    - `LocationGCS`, `AreaGCS` and the factory `AreaGCSFactory` between.
    - `LocationCCS`, `AreaCCS` and the factory `AreaCCSFactory` between.
- `tididi`:
  - `validate_numerics`: Validate numerical array inputs.

### Guidelines

## Observed code sweets and sours

### Tagging

1. Atm, the package is registered in a locally hosted registry. Tag the package:

```bash
git tag -a <version> -m "<message>"
git push origin <version>
```
2. Build the package from this tag.

```bash
poetry build
```
3. Move files to `nemea-index/docs/simple/<package>/<version>/.
4. Update index files.

### Environment

<!--
1. `netcdf4`: The update from `1.7.2` to `1.7.3` made reading `netcdf` files more rigorous causing troubles reading own `netcdf` files. Solve this issue for allowing further updates.
-->

### Linting

1. `@typing.overload`:
   - `mypy` does not distinguish between `np.array` and `pd.DataFrame`, but `mypy` needs a subclassing hierarchy. Resolve (ignore) by `# type: ignore[overload-cannot-match]` at subsequent overloads.
   - `mypy` does not distingiush between `pd.Series` and `pd.DataFrame`. If static types are not that relevant, use `PANDA = typing.TypeVar("PANDA", pd.Series, pd.DataFrame)`.
   - `flake8` does not like ellipses on the same line as the function definition. Resolve (ignore) by `# noqa: E704`. Needs to follow `mypy` ignores.
2. Function signature not correctly identified by `mypy`. Resolve (ignore) by `# type: ignore [call-arg]`.
3. `docsig`: To skip checks on docstrings _temporarily_, use the directive `# docsig: disable`.

## Structure

### Package

1. Circular imports:
   - Functions that are used package internally in e.g. fundamental objects _and_ externally may easily create circular imports. Avoid by:
     - Creating private functions that carry the domain logic but rely on native Python objects in private modules.
     - Letting higher-level objects rely on the private functions.
     - Creating public functions that consume higher-level objects, and call the related private funtion.
   - Example: `perdix.LocationGCSFactory` and `atlas._earth._compute_square_around_center`.
2. Numerical functions:
   - In case numpy array are consumed, prefer the following preparations:
     1. Broadcast to numpy float arrays to ensure dealing with arrays and numbers (not objects).
     1. Validate finiteness and not NaN.
     1. Validate non-negativity if applicable (that validation assumes arrays containing numbers).


### Objects