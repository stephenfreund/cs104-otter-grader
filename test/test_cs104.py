"""Tests for what the CS104 fork changes outside ``otter assign`` and the test files."""

from otter.version import LOGO_WITH_VERSION, __version__


def test_the_banner_marks_the_fork():
    assert LOGO_WITH_VERSION.splitlines()[-1].split() == ["cs104", f"v{__version__}"]

