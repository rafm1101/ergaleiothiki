import types

import pytest


@pytest.fixture
def dummy_module() -> types.ModuleType:
    """Provide a dummy module w/ a function, a class and a private function."""

    dummy_module = types.ModuleType("testmodule.dummy")

    class DummyClass:
        pass

    def public_function():
        return 42

    def _private_function():
        return 42

    DummyClass.__module__ = dummy_module.__name__
    public_function.__module__ = dummy_module.__name__
    _private_function.__module__ = dummy_module.__name__

    setattr(dummy_module, "DummyClass", DummyClass)
    setattr(dummy_module, "public_function", public_function)
    setattr(dummy_module, "_private_function", _private_function)

    return dummy_module
