import collections.abc
import importlib
import inspect
import logging
import pkgutil
import types
import typing

ImportableType = typing.TypeVar | types.ModuleType


def _ensure_all(module: types.ModuleType) -> list[str]:
    """Add `__all__` attribute if that one has not been created yet."""
    if not hasattr(module, "__all__"):
        setattr(module, "__all__", typing.cast(list[str], []))
    return typing.cast(list[str], module.__all__)


def _should_import(name: str, obj: ImportableType, module_name: str, include_private: bool, types: tuple):
    if not include_private and name.startswith("_"):
        return False
    if not include_private and name.startswith("expose_"):
        return False
    if "function" in types and inspect.isfunction(obj):
        return getattr(obj, "__module__", None) == module_name
    if "class" in types and inspect.isclass(obj):
        return getattr(obj, "__module__", None) == module_name
    if "instance" in types and not (inspect.isfunction(obj) or inspect.isclass(obj) or inspect.ismodule(obj)):
        return True
    return False


def _import_members_from_module(
    parent_module: types.ModuleType,
    module: types.ModuleType,
    include_private: bool,
    types: tuple,
    logger: logging.Logger,
):
    """Import all members from a module of given `types`."""
    members = [
        name
        for name, object in inspect.getmembers(module)
        if _should_import(name, object, module.__name__, include_private, types)
    ]
    for member_name in members:
        setattr(parent_module, member_name, getattr(module, member_name))
    if members:
        logger.info(f"Imported members {members} from module {module.__name__}.")
    return members


def _recurse_import(
    current_module: types.ModuleType,
    package_name: str,
    package_path: collections.abc.MutableSequence[str],
    include_private: bool,
    types: tuple,
    recursive: bool,
    logger: logging.Logger,
):
    """Import subpackages/modules."""
    all_members = []
    for finder, name, is_package in pkgutil.iter_modules(package_path, prefix=package_name + "."):
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError:
            logger.info(f"Skipping module {name} due to missing dependencies.")
            continue
        except Exception as exception:
            raise exception
        if is_package:
            logger.info(f"Import subpackage {name}.")
            if recursive:
                all_members.extend(
                    _recurse_import(current_module, name, module.__path__, include_private, types, recursive, logger)
                )
        else:
            members = _import_members_from_module(current_module, module, include_private, types, logger)
            all_members.extend(members)
    return all_members
