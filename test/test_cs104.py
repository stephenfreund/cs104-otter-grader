"""Tests for what the CS104 fork changes outside ``otter assign`` and the test files."""

from otter.version import __version__, LOGO_WITH_VERSION


def test_the_banner_marks_the_fork():
    assert LOGO_WITH_VERSION.splitlines()[-1].split() == ["cs104", f"v{__version__}"]


def test_otter_installs_the_fork_not_berkeleys():
    """The autograder and Colab install this fork from its tag, not otter-grader from PyPI."""
    from otter.version import FORK_URL, pip_requirement

    assert __version__ == "1.0.2"
    assert FORK_URL == "https://github.com/stephenfreund/cs104-otter-grader"
    assert pip_requirement("grading,plugins") == (
        "otter-grader[grading,plugins] @ git+https://github.com/stephenfreund/cs104-otter-grader@v1.0.2"
    )
    assert (
        pip_requirement()
        == "otter-grader @ git+https://github.com/stephenfreund/cs104-otter-grader@v1.0.2"
    )
