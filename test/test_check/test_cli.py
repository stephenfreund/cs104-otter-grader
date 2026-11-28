"""Tests for ``otter.check``"""

import contextlib
import os
import pytest

from glob import glob
from io import StringIO
from textwrap import dedent
from unittest import mock

from otter.check import main as check

from ..utils import TestFileManager

FILE_MANAGER = TestFileManager(__file__)


@pytest.fixture(autouse=True)
def cleanup_check_output(cleanup_enabled):
    yield
    if cleanup_enabled and os.path.exists(".OTTER_LOG"):
        os.remove(".OTTER_LOG")


def test_otter_check_script():
    """
    Checks that the script checker works
    """
    # run for each individual test
    for file in glob(FILE_MANAGER.get_path("tests/*.py")):
        # capture stdout
        output = StringIO()
        with contextlib.redirect_stdout(output):
            check(
                FILE_MANAGER.get_path("file0.py"),
                question=os.path.split(file)[1][:-3],
                tests_path=os.path.split(file)[0],
            )

        if os.path.split(file)[1] != "q2.py":
            assert (
                output.getvalue().strip().split("\n")[-1].strip() == "All tests passed!"
            ), "Did not pass test at {}".format(file)

    # run the file for all questions
    output = StringIO()
    with contextlib.redirect_stdout(output):
        check(
            FILE_MANAGER.get_path("file0.py"),
            tests_path=os.path.split(file)[0],
        )

    # CS104: a tick or a cross for each test case, with the statement it checks
    assert output.getvalue().strip() == dedent("""\
            ✅ q1.1: 1 == 1
            True
            ✅ q1.2: 1 == 2
            False


            ❌ q2.1: 1 == 1
            False      True
            ✅ q2.2: print(tqdm.__name__)
            tqdm

            ✅ q3.1: 1 == 1
            True
            ✅ q3.2: 1 == 1
            True

            ✅ q4.1: square(2.5)
            6.25

            ✅ q5.1: negate(True ^ True)
            True"""), "Did not pass correct tests"


def test_otter_check_notebook():
    """
    Checks that the script checker works
    """
    # run for each individual test
    for file in glob(FILE_MANAGER.get_path("tests/*.py")):
        # capture stdout
        output = StringIO()
        with contextlib.redirect_stdout(output):
            check(
                FILE_MANAGER.get_path("test-nb.ipynb"),
                question=os.path.split(file)[1][:-3],
                tests_path=os.path.split(file)[0],
            )

        if os.path.split(file)[1] != "q2.py":
            assert (
                output.getvalue().strip().split("\n")[-1].strip() == "All tests passed!"
            ), "Did not pass test at {}".format(file)

    # run the file for all questions
    output = StringIO()
    with contextlib.redirect_stdout(output):
        check(
            FILE_MANAGER.get_path("test-nb.ipynb"),
            tests_path=os.path.split(file)[0],
        )

    # CS104: a tick or a cross for each test case, with the statement it checks
    assert output.getvalue().strip() == dedent("""\
            ✅ q1.1: 1 == 1
            True
            ✅ q1.2: 1 == 2
            False


            ❌ q2.1: 1 == 1
            False      True
            ✅ q2.2: print(tqdm.__name__)
            tqdm

            ✅ q3.1: 1 == 1
            True
            ✅ q3.2: 1 == 1
            True

            ✅ q4.1: square(2.5)
            6.25

            ✅ q5.1: negate(True ^ True)
            True"""), "Did not pass correct tests"
