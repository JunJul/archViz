"""Checks on the installed package and the test setup."""

from importlib.metadata import metadata, requires

import pytest

import archviz


def test_package_imports() -> None:
    assert archviz.__name__ == "archviz"


def test_torch_is_the_only_required_dependency() -> None:
    assert requires("archviz") == ["torch>=2.15"]


def test_python_floor() -> None:
    assert metadata("archviz")["Requires-Python"] == ">=3.11"


def test_gpu_marker_is_registered(pytestconfig: pytest.Config) -> None:
    markers = pytestconfig.getini("markers")
    assert any(marker.startswith("gpu:") for marker in markers)
