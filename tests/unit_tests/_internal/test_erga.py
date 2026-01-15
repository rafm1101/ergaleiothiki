import logging
import pkgutil
import sys
import types

import pytest

from ergaleiothiki._internal.erga import _ensure_all
from ergaleiothiki._internal.erga import _import_members_from_module
from ergaleiothiki._internal.erga import _recurse_import
from ergaleiothiki._internal.erga import _should_import


def test_ensure_all_creates_list():
    module = types.ModuleType("ensure.module")
    assert not hasattr(module, "__all__")
    result = _ensure_all(module)
    assert hasattr(module, "__all__")
    assert result == []


def test_ensure_all_returns_existing():
    module = types.ModuleType("ensure.module")
    module.__all__ = ["dummy_item"]
    result = _ensure_all(module)
    assert result == ["dummy_item"]


@pytest.mark.parametrize("include_private,expected", [(False, False), (True, True)])
def test_should_import_private(dummy_module, include_private, expected):
    function = dummy_module._private_function
    result = _should_import("_private_function", function, dummy_module.__name__, include_private, ("function",))
    assert result is expected


@pytest.mark.parametrize(
    "typ,expected",
    [
        ("function", True),
        ("class", False),
        ("instance", False),
    ],
)
def test_should_import_matches_types(dummy_module, typ, expected):
    function = dummy_module.public_function
    result = _should_import("public_function", function, dummy_module.__name__, False, (typ,))
    assert result is expected


@pytest.mark.parametrize(
    "typ,expected",
    [
        ("class", True),
        ("function", False),
        ("instance", False),
    ],
)
def test_should_import_matches_class(dummy_module, typ, expected):
    cls = dummy_module.DummyClass
    result = _should_import("DummyClass", cls, dummy_module.__name__, False, (typ,))
    assert result is expected


def test_import_members_from_module_imports_public_function(dummy_module):
    target_module = types.ModuleType("target.module")
    logger = logging.getLogger("testlogger")
    members = _import_members_from_module(
        parent_module=target_module,
        module=dummy_module,
        include_private=False,
        types=("function",),
        logger=logger,
    )
    assert "public_function" in members
    assert hasattr(target_module, "public_function")
    assert target_module.public_function() == 42
    assert "_private_function" not in members
    assert not hasattr(target_module, "_private_function")


def test_import_members_from_module_imports_class(dummy_module):
    target_module = types.ModuleType("target.module")
    logger = logging.getLogger("testlogger")
    members = _import_members_from_module(
        parent_module=target_module,
        module=dummy_module,
        include_private=False,
        types=("class",),
        logger=logger,
    )
    assert "DummyClass" in members
    assert hasattr(target_module, "DummyClass")


def test_recurse_import(monkeypatch, dummy_module):
    package_name = "test_package"
    package = types.ModuleType(package_name)
    package.__path__ = []
    sys.modules[package_name] = package
    sys.modules[f"{package_name}.dummy"] = dummy_module

    def fake_iter_modules(*_args, **_kwargs):
        yield None, f"{package_name}.dummy", False

    monkeypatch.setattr(pkgutil, "iter_modules", fake_iter_modules)

    target_mod = types.ModuleType("target.module")
    logger = logging.getLogger("testlogger")

    members = _recurse_import(
        current_module=target_mod,
        package_name=package_name,
        package_path=package.__path__,
        include_private=False,
        types=("function", "class"),
        recursive=False,
        logger=logger,
    )

    assert "public_function" in members
    assert "DummyClass" in members
    assert hasattr(target_mod, "public_function")
    assert hasattr(target_mod, "DummyClass")

    del sys.modules[package_name]
    del sys.modules[f"{package_name}.dummy"]
