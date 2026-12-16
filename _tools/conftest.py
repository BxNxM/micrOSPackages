"""Shared, opt-in micrOS dependencies for package tests.

Import the micros fixture from _tools.conftest in a package test module.
Register dependencies with micros.module(), then
load core modules with micros.core() before importing the package under test.
Set MICROS_TEST_SOURCE to a micrOS/source directory to exercise real core files.
"""
import importlib.util
import os
from pathlib import Path
import sys
from types import ModuleType

import pytest


class Micros:
    def __init__(self, monkeypatch):
        self._patch = monkeypatch

    def module(self, name, **attributes):
        """Register a module with only the attributes the test supplies."""
        module = ModuleType(name)
        vars(module).update(attributes)
        self._patch.setitem(sys.modules, name, module)
        return module

    def load(self, name, path):
        """Import a fresh module and restore any previous binding at teardown."""
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        self._patch.setitem(sys.modules, name, module)
        spec.loader.exec_module(module)
        return module

    def core(self, name):
        mocks = Path(__file__).parent / 'tests' / 'mocks'
        source = Path(os.environ.get('MICROS_TEST_SOURCE', mocks))
        return self.load(name, source / f'{name}.py')


@pytest.fixture
def micros(monkeypatch):
    return Micros(monkeypatch)
