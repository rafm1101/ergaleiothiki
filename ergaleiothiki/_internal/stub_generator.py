import importlib
import logging
import os
import pkgutil
import typing

from ergaleiothiki._internal import autoimport
from ergaleiothiki._internal import erga

LOGGER = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def generate_stubs_for_package(  # noqa: DOC
    package_name: str,
    package_path: typing.Sequence[str],
    include_private: bool = False,
    types: autoimport.ExposeTypeTuples = ("function", "class", "instance"),
) -> None:
    """Generate `__init__.pyi`

    Parameters
    ----------
    package_name
        Name of the package.
    package_path
        Single element list of the search path.
    include_private
        If `True`, include also private functions.
    types
        Which type of objects to include, e.g. `function`, `class`, `instance`.
    """
    LOGGER.info(f"Check package {package_name}")
    try:
        importlib.import_module(package_name)
    except ModuleNotFoundError as exception:
        LOGGER.error(f"Module {package_name} konnte nicht importiert werden: {exception}")
        return

    stub_lines = []
    all_exports = []

    # Submodule und Subpackages ermitteln
    for finder, name, is_pkg in pkgutil.iter_modules(package_path, prefix=package_name + "."):
        LOGGER.info(f"Check module {package_name}.")
        try:
            sub_mod = importlib.import_module(name)
        except ModuleNotFoundError as exception:
            LOGGER.warning(f"Submodule {name} konnte nicht importiert werden: {exception}")
            continue

        exports = erga._ensure_all(sub_mod)  # Nutze dein bestehendes _ensure_all für __all__

        if is_pkg:
            # Subpackage: importiere alles per star-import
            stub_lines.append(f"from {name} import *")
            all_exports.append(name.split(".")[-1])  # Subpackage-Name zu __all__

            # Rekursiv Stub generieren
            if hasattr(sub_mod, "__path__"):
                generate_stubs_for_package(name, sub_mod.__path__, include_private, types)
        else:
            # Modul: importiere explizit alle Exporte
            for exp in exports:
                stub_lines.append(f"from {name} import {exp}")
            all_exports.extend(exports)

    # __all__ mit allen exportierten Namen
    all_exports_unique = sorted(set(all_exports))
    stub_lines.append("")
    stub_lines.append(f"__all__: list[str] = {all_exports_unique}")

    # Schreibe die __init__.pyi Datei
    stub_file = os.path.join(package_path[0], "__init__.pyi")
    with open(stub_file, "w", encoding="utf-8") as f:
        content = "\n".join(stub_lines)
        f.write(content)
    LOGGER.info(f"Stub geschrieben: {stub_file}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        root_package = sys.argv[1]
    else:
        root_package = "iris"  # Default, wenn nichts angegeben

    # Pfad des root-Pakets bestimmen
    root_mod = importlib.import_module(root_package)
    if not hasattr(root_mod, "__path__"):
        LOGGER.error(f"{root_package} ist kein Package (kein __path__)")
        sys.exit(1)

    generate_stubs_for_package(root_package, root_mod.__path__)
