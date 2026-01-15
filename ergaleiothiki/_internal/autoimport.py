import importlib
import logging
import pkgutil
import sys
import typing

from .erga import _ensure_all
from .erga import _recurse_import

LOGGER = logging.getLogger(__name__)

ExposeTypes = typing.Literal["function", "class", "instance"]
ExposeTypeTuples = typing.Union[
    tuple[ExposeTypes], tuple[ExposeTypes, ExposeTypes], tuple[ExposeTypes, ExposeTypes, ExposeTypes]
]


def check_imports_for_package(
    package_name: str,
    package_path: typing.Sequence[str],
) -> dict[str, list[str]]:
    """Try to load all submodules and subpackages of a given package, and list those causing errors.

    Parameters
    ----------
    package_name
        Name of the package.
    package_path
        Path of the package. Wrapped in a list.

    Return
    ------
    failed_imports
        Failed imports and the related exception.
    """
    failed_imports = {}
    for finder, name, is_package in pkgutil.iter_modules(package_path, prefix=package_name + "."):
        try:
            importlib.import_module(name)
        except Exception as exception:
            failed_imports[name] = [str(type(exception)), str(exception)]
    return failed_imports


def expose_members(
    package_name: str,
    package_path: list[str],
    types: ExposeTypeTuples = ("function",),
    recursive: bool = False,
    include_private: bool = False,
) -> None:
    """Import all members of a given type (function, class) from all modules of a given package.

    Parameters
    ----------
    package_name
        Name of the package.
    package_path
        Path of the package. Wrapped in a list.
    types
        Types to import, e.g. 'function', 'class'.
    recursive
        If `True`, search through subpackages.
    include_private
        If `True`, import also private types.
    """
    parent_module = sys.modules[package_name]
    exports = _recurse_import(parent_module, package_name, package_path, include_private, types, recursive, LOGGER)

    parent_module_all_ensured = _ensure_all(parent_module)
    parent_module_all_ensured.clear()
    parent_module_all_ensured.extend(exports)

    LOGGER.info(f"Imported members from {package_name}: {exports}.")


def expose_subpackages(package_name: str, package_path: list[str]) -> None:
    """Import all direct subpackages of a given package.

    Parameters
    ----------
    package_name
        Name of the package.
    package_path
        Path to the package.
    """
    parent_module = sys.modules[package_name]
    exports = _ensure_all(parent_module)

    for _, name, is_package in pkgutil.iter_modules(package_path):
        if is_package:
            full_name = f"{package_name}.{name}"
            LOGGER.info(f"Import subpackage {full_name}")
            submodule = importlib.import_module(full_name)
            setattr(parent_module, name, submodule)
            exports.append(name)

    # LOGGER.info(f"Imported subpackages in {package_name}: {exports}")
