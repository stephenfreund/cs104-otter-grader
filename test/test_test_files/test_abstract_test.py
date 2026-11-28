"""Tests for ``otter.test_files.abstract_test``"""

import pytest
import random

from dataclasses import asdict
from unittest import mock

from otter.test_files.abstract_test import TestCase, TestCaseResult, TestFile


class MockTestFile(TestFile):
    """A ``TestFile`` for testing the ABC's methods."""

    _test_cases: list[TestCase]

    @classmethod
    def from_file(cls, path):
        return cls(path, path, cls._test_cases)

    @classmethod
    def from_metadata(cls, s, path):
        return cls(path, path, cls._test_cases)

    def run(self, global_environment):
        tcrs: list[TestCaseResult] = []
        for i, tc in enumerate(self.test_cases):
            passed = global_environment[tc.name]
            tcrs.append(TestCaseResult(tc, None if passed else ":(", passed))
        self.test_case_results = tcrs


@pytest.fixture(autouse=True)
def reset_mock_test_file():
    MockTestFile._test_cases = [
        TestCase("q1", "q1 body", False, 1, None, None),
        TestCase("q1H", "q1 body", True, 1, None, None),
        TestCase("q2", "q2 body", False, 1, "q2 success", None),
        TestCase("q2H", "q2 body", True, 2, "q2H success", None),
        TestCase("q3", "q3 body", False, 0, None, "q3 failure"),
        TestCase("q3H", "q3 body", True, 1, None, "q3H failure"),
    ]


def make_test_case(**kwargs):
    return TestCase(
        **{
            "name": "q1",
            "body": "q1 body",
            "points": 1,
            "hidden": False,
            "success_message": None,
            "failure_message": None,
            **kwargs,
        },
    )


def test_repr():
    """Tests ``TestFile.__repr__``: a tick or a cross for each test case (CS104)"""
    tf = MockTestFile.from_file("foo")
    tf.run({"q1": False, "q1H": True, "q2": True, "q2H": False, "q3": False, "q3H": True})
    assert repr(tf) == (
        "\n❌ q1 q1 body      :(\n"
        "✅ q1H q1 body\n"
        "✅ q2 q2 success\n"
        "\n❌ q2H q2 body      :(\n"
        "\n❌ q3 q3 failure      :(\n"
        "✅ q3H q3 body\n"
    )


@pytest.mark.parametrize(
    "test_cases_override, test_case_results, want",
    [
        (
            [
                TestCase("q1", "q1 body", False, 1, None, None),
                TestCase("q1H", "q1 body", True, 1, None, None),
            ],
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            (
                "<strong><p><pre style='display: inline;'>foo</pre> results:</p>"
                '<font color="#a03196"><ul style="list-style: none;">'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q1 q1 body</samp></li>'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q1H q1 body</samp></li>'
                '<li style="padding: 10px 0 0 0;">🙀 <samp>This part has hidden tests -- check you answers carefully!</samp></li>'
                "</ul></font></strong>"
            ),
        ),
        (
            None,
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            (
                "<strong><p><pre style='display: inline;'>foo</pre> results:</p>"
                '<font color="#a03196"><ul style="list-style: none;">'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q1 q1 body</samp></li>'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q1H q1 body</samp></li>'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q2 q2 success</samp></li>'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q2H q2H success</samp></li>'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q3 q3 body</samp></li>'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q3H q3 body</samp></li>'
                '<li style="padding: 10px 0 0 0;">🙀 <samp>This part has hidden tests -- check you answers carefully!</samp></li>'
                "</ul></font></strong>"
            ),
        ),
        (
            None,
            {
                "q1": False,
                "q1H": True,
                "q2": True,
                "q2H": False,
                "q3": False,
                "q3H": False,
            },
            (
                "<strong><p><pre style='display: inline;'>foo</pre> results:</p>"
                '<font color="#a03196"><ul style="list-style: none;">'
                '<li style="padding: 10px 0 0 0;">❌ <samp>q1 q1 body</samp><pre style="color:#a03196;">      :(</pre></li>\n'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q1H q1 body</samp></li>'
                '<li style="padding: 10px 0 0 0;">✅ <samp>q2 q2 success</samp></li>'
                '<li style="padding: 10px 0 0 0;">❌ <samp>q2H q2 body</samp><pre style="color:#a03196;">      :(</pre></li>\n'
                '<li style="padding: 10px 0 0 0;">❌ <samp>q3 q3 failure</samp><pre style="color:#a03196;">      :(</pre></li>\n'
                '<li style="padding: 10px 0 0 0;">❌ <samp>q3H q3H failure</samp><pre style="color:#a03196;">      :(</pre></li>\n'
                '<li style="padding: 10px 0 0 0;">🙀 <samp>This part has hidden tests -- check you answers carefully!</samp></li>'
                "</ul></font></strong>"
            ),
        ),
    ],
)
def test_repr_html(test_cases_override, test_case_results, want):
    """Tests ``TestFile._repr_html_``"""
    if test_cases_override is not None:
        MockTestFile._test_cases = test_cases_override
    random.seed(42)
    tf = MockTestFile.from_file("foo")
    tf.run(test_case_results)
    assert tf._repr_html_() == want


@pytest.mark.parametrize(
    "total_points, test_cases, want",
    [
        (
            None,
            [
                make_test_case(points=None),
                make_test_case(points=None),
                make_test_case(points=None),
            ],
            [
                make_test_case(points=1 / 3),
                make_test_case(points=1 / 3),
                make_test_case(points=1 / 3),
            ],
        ),
        (
            None,
            [
                make_test_case(points=1),
                make_test_case(points=1),
                make_test_case(points=1),
            ],
            [
                make_test_case(points=1),
                make_test_case(points=1),
                make_test_case(points=1),
            ],
        ),
        (
            2,
            [
                make_test_case(points=None),
                make_test_case(points=None),
                make_test_case(points=None),
            ],
            [
                make_test_case(points=2 / 3),
                make_test_case(points=2 / 3),
                make_test_case(points=2 / 3),
            ],
        ),
        (
            2,
            [
                make_test_case(points=1),
                make_test_case(points=0.5),
                make_test_case(points=0.5),
            ],
            [
                make_test_case(points=1),
                make_test_case(points=0.5),
                make_test_case(points=0.5),
            ],
        ),
        (
            4,
            [
                make_test_case(points=1),
                make_test_case(points=None),
                make_test_case(points=None),
            ],
            [
                make_test_case(points=1),
                make_test_case(points=1.5),
                make_test_case(points=1.5),
            ],
        ),
        (
            4,
            [
                make_test_case(points=1),
                make_test_case(points=3),
                make_test_case(points=None),
            ],
            [
                make_test_case(points=1),
                make_test_case(points=3),
                make_test_case(points=0),
            ],
        ),
        (
            None,
            [
                make_test_case(points=0),
                make_test_case(points=0),
                make_test_case(points=0),
            ],
            [
                make_test_case(points=0),
                make_test_case(points=0),
                make_test_case(points=0),
            ],
        ),
        (
            None,
            [
                make_test_case(points=0),
                make_test_case(points=None),
                make_test_case(points=None),
            ],
            [
                make_test_case(points=0),
                make_test_case(points=0.5),
                make_test_case(points=0.5),
            ],
        ),
        (
            [1, 2, 3],
            [
                make_test_case(points=None),
                make_test_case(points=None),
                make_test_case(points=None),
            ],
            [
                make_test_case(points=1),
                make_test_case(points=2),
                make_test_case(points=3),
            ],
        ),
        (
            [1, 2, 3],
            [
                make_test_case(points=0.5),
                make_test_case(points=0.5),
                make_test_case(points=0.5),
            ],
            [
                make_test_case(points=1),
                make_test_case(points=2),
                make_test_case(points=3),
            ],
        ),
    ],
)
def test_resolve_test_file_points(total_points, test_cases, want):
    """Tests ``TestFile.resolve_test_file_points``"""
    assert TestFile.resolve_test_file_points(total_points, test_cases) == want


def test_resolve_test_file_points_errors():
    """Tests errors in ``TestFile.resolve_test_file_points``"""
    with pytest.raises(
        ValueError, match="Points specified in test has different length than number of test cases"
    ):
        TestFile.resolve_test_file_points([1, 2], [make_test_case()])

    with pytest.raises(TypeError, match="Test spec points has invalid type: <class 'str'>"):
        TestFile.resolve_test_file_points("foo", [])

    with pytest.raises(
        ValueError, match="More points specified in test cases than allowed for test"
    ):
        TestFile.resolve_test_file_points(
            1, [make_test_case(points=2), make_test_case(points=None)]
        )


@pytest.mark.parametrize(
    "test_case_results, want",
    [
        (
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            True,
        ),
        (
            {
                "q1": True,
                "q1H": False,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            False,
        ),
        (
            {
                "q1": True,
                "q1H": True,
                "q2": False,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            False,
        ),
    ],
)
def test_passed_all(test_case_results, want):
    """Tests ``TestFile.passed_all``"""
    tf = MockTestFile.from_file("foo")
    tf.run(test_case_results)
    assert tf.passed_all == want


@pytest.mark.parametrize(
    "test_case_results, want",
    [
        (
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            True,
        ),
        (
            {
                "q1": True,
                "q1H": False,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            True,
        ),
        (
            {
                "q1": True,
                "q1H": True,
                "q2": False,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            False,
        ),
    ],
)
def test_passed_all_public(test_case_results, want):
    """Tests ``TestFile.passed_all_public``"""
    tf = MockTestFile.from_file("foo")
    tf.run(test_case_results)
    assert tf.passed_all_public == want


@pytest.mark.parametrize(
    "test_cases, want",
    [
        (
            [
                make_test_case(hidden=True),
                make_test_case(hidden=False),
            ],
            False,
        ),
        (
            [
                make_test_case(hidden=False),
                make_test_case(hidden=False),
            ],
            True,
        ),
    ],
)
def test_all_public(test_cases, want):
    """Tests ``TestFile.all_public``"""
    MockTestFile._test_cases = test_cases
    tf = MockTestFile.from_file("foo")
    assert tf.all_public == want


@pytest.mark.parametrize(
    "test_case_results, all_or_nothing, want_grade, want_score, want_possible",
    [
        (
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            False,
            1,
            6,
            6,
        ),
        (
            {
                "q1": True,
                "q1H": False,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            False,
            5 / 6,
            5,
            6,
        ),
        (
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            True,
            1,
            6,
            6,
        ),
        (
            {
                "q1": True,
                "q1H": False,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            True,
            0,
            0,
            6,
        ),
        (
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": False,
                "q3H": True,
            },
            False,
            1,
            6,
            6,
        ),
        (
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                # NOTE: q3 is worth 0 points, but all_or_nothing overrides this, causing the test
                # file to get a score of 0
                "q3": False,
                "q3H": True,
            },
            True,
            0,
            0,
            6,
        ),
    ],
)
def test_grade_score_possible(
    test_case_results, all_or_nothing, want_grade, want_score, want_possible
):
    """Tests ``TestFile.grade``, ``TestFile.score``, and ``TestFile.possible``"""
    tf = MockTestFile.from_file("foo")
    tf.all_or_nothing = all_or_nothing
    tf.run(test_case_results)
    assert tf.grade == want_grade
    assert tf.score == want_score
    assert tf.possible == want_possible


def test_update_score():
    """Tests ``TestFile.update_score``"""
    tf = MockTestFile.from_file("foo")
    tf.run(
        {
            "q1": True,
            "q1H": True,
            "q2": True,
            "q2H": True,
            "q3": True,
            "q3H": True,
        }
    )
    assert tf.score == 6
    tf.update_score(1)
    assert tf.score == 1


def test_to_dict():
    """Tests ``TestFile.to_dict``"""
    tf = MockTestFile.from_file("foo")
    tf.run(
        {
            "q1": True,
            "q1H": False,
            "q2": True,
            "q2H": True,
            "q3": True,
            "q3H": True,
        }
    )
    assert tf.to_dict() == {
        "score": 0,
        "possible": 6,
        "name": "foo",
        "path": "foo",
        "test_cases": [asdict(tc) for tc in MockTestFile._test_cases],
        "all_or_nothing": True,
        "test_case_results": [
            {
                "test_case": asdict(tc),
                "message": None if tc.name != "q1H" else ":(",
                "passed": tc.name != "q1H",
            }
            for tc in MockTestFile._test_cases
        ],
    }


@pytest.mark.parametrize(
    "test_cases_override, test_case_results, public_only, want",
    [
        (
            [
                TestCase("q1", "q1 body", False, 1, None, None),
                TestCase("q1H", "q1 body", True, 1, None, None),
            ],
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            False,
            "foo results:  ✅ All test cases passed!",
        ),
        (
            None,
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            False,
            "foo results:  ✅ All test cases passed!",
        ),
        (
            None,
            {
                "q1": False,
                "q1H": True,
                "q2": True,
                "q2H": False,
                "q3": False,
                "q3H": False,
            },
            False,
            (
                "foo results:\n"
                "    ❌ q1 q1 body\n"
                "          :(\n"
                "\n"
                "    ❌ q2H q2 body\n"
                "          :(\n"
                "\n"
                "    ❌ q3 q3 failure\n"
                "          :(\n"
                "\n"
                "    ❌ q3H q3H failure\n"
                "          :("
            ),
        ),
        (
            [
                TestCase("q1", "q1 body", False, 1, None, None),
                TestCase("q1H", "q1 body", True, 1, None, None),
            ],
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            True,
            "foo results:  ✅ All test cases passed!",
        ),
        (
            None,
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": True,
                "q3": True,
                "q3H": True,
            },
            True,
            "foo results:  ✅ All test cases passed!",
        ),
        (
            None,
            {
                "q1": True,
                "q1H": True,
                "q2": True,
                "q2H": False,
                "q3": True,
                "q3H": True,
            },
            True,
            "foo results:  ✅ All test cases passed!",
        ),
        (
            None,
            {
                "q1": False,
                "q1H": True,
                "q2": True,
                "q2H": False,
                "q3": False,
                "q3H": False,
            },
            True,
            (
                "foo results:\n"
                "    ❌ q1 q1 body\n"
                "          :(\n"
                "\n"
                "    ❌ q3 q3 failure\n"
                "          :("
            ),
        ),
    ],
)
def test_summary(test_cases_override, test_case_results, public_only, want):
    """Tests ``TestFile.summary``"""
    if test_cases_override is not None:
        MockTestFile._test_cases = test_cases_override
    random.seed(42)
    tf = MockTestFile.from_file("foo")
    tf.run(test_case_results)
    assert tf.summary(public_only=public_only) == want


# CS104: the results display


DOCTEST_FAILURE = "Failed example:\n    check(x < 3)\nExpected:\n    True\nGot:\n    False\n"
EXCEPTION_FAILURE = (
    "Failed example:\n    check(y == 1)\nException raised:\n    Traceback (most recent call last):\n"
    "      ...\n    NameError: name 'y' is not defined\n"
)


def results_for(*cases):
    """A test file whose results are ``cases``: (test case, passed, message) triples."""
    tf = MockTestFile("q1", "q1", [tc for tc, _, _ in cases])
    tf.test_case_results = [TestCaseResult(tc, message, passed) for tc, passed, message in cases]
    return tf


def test_the_default_message_is_the_statement_checked():
    tc = TestCase("q1.1:", ">>> x = 3\n>>> x < 3\nTrue", False, 1, None, None)
    assert tc.default_message() == "x < 3"  # without the output it expects
    assert TestCase("q1.1:", ">>> check(x < 3)", False, 1, None, None).default_message() == "x < 3"


def test_a_failure_shows_what_the_test_got():
    tf = results_for(
        (make_test_case(name="q1.1:", body=">>> check(x < 3)"), False, DOCTEST_FAILURE)
    )
    assert tf.summary() == "q1 results:\n    ❌ q1.1: x < 3\n          False"
    assert '<pre style="color:#a03196;">      False\n</pre>' in tf._repr_html_()


def test_an_exception_shows_its_last_line():
    tf = results_for(
        (make_test_case(name="q1.1:", body=">>> check(y == 1)"), False, EXCEPTION_FAILURE)
    )
    assert (
        tf.summary()
        == "q1 results:\n    ❌ q1.1: y == 1\n          NameError: name 'y' is not defined"
    )


def test_a_failure_message_the_same_as_the_success_message_still_shows_the_output():
    tc = make_test_case(
        name="q1.1:", body=">>> check(x < 3)", success_message="x", failure_message="x"
    )
    tf = results_for((tc, False, DOCTEST_FAILURE))
    assert tf.summary() == "q1 results:\n    ❌ q1.1: x\n          False"


def test_html_is_escaped():
    tf = results_for((make_test_case(name="q1.1:", body=">>> check(x < 3 and y > 1)"), True, None))
    html = tf._repr_html_()
    assert "<samp>q1.1: x &lt; 3 and y &gt; 1</samp>" in html


def test_no_hidden_line_without_hidden_cases():
    tf = results_for((make_test_case(name="q1.1:"), True, None))
    assert "hidden tests" not in tf._repr_html_()
    tf.has_hidden = True
    assert (
        "🙀 <samp>This part has hidden tests -- check you answers carefully!</samp>"
        in tf._repr_html_()
    )


# CS104: tests that are check(...) calls (decisions 13, 43, 44)

CHECK_REPORT = (
    "Failed example:\n    check(x == 2)\nExpected:\n      ✅ x == 2\nGot:\n"
    "    Not yet: 0 of 1 check passed.\n    <BLANKLINE>\n      ❌ x == 2\n"
    "            x             is   3\n            it should be       2\n"
)


def test_a_check_test_is_named_by_its_statement():
    tc = TestCase("q1.1:", ">>> check(x == 2)\n  ✅ x == 2\n", False, 1, None, None)
    assert tc.default_message() == "x == 2"
    tc = TestCase(
        "q1.1:", ">>> check(0 <= p <= 1, p > 0.5, hint='a proportion')", False, 1, None, None
    )
    assert tc.default_message() == "0 <= p <= 1, p > 0.5, hint='a proportion'"
    tc = TestCase("q1.1:", ">>> check(a) and check(b)", False, 1, None, None)
    assert tc.default_message() == "check(a) and check(b)"


def test_a_passing_check_test():
    tf = results_for(
        (make_test_case(name="q1.1:", body=">>> check(x == 2)\n  ✅ x == 2\n"), True, None)
    )
    assert repr(tf) == "✅ q1.1: x == 2\n"


def test_a_failed_check_shows_its_report_trimmed():
    tf = results_for(
        (
            make_test_case(name="q1.1:", body=">>> check(x == 2)\n  ✅ x == 2\n"),
            False,
            CHECK_REPORT.replace("<BLANKLINE>", ""),
        )
    )
    assert tf.summary() == (
        "q1 results:\n"
        "    ❌ q1.1: x == 2\n"
        "          x             is   3\n"
        "          it should be       2"
    )


def test_a_failure_message_goes_above_the_report():
    tc = make_test_case(
        name="q1.1:", body=">>> check(x == 2)\n  ✅ x == 2\n", failure_message="x should be 2"
    )
    tf = results_for((tc, False, CHECK_REPORT.replace("<BLANKLINE>", "")))
    assert tf.summary() == (
        "q1 results:\n"
        "    ❌ q1.1: x should be 2\n"
        "          x             is   3\n"
        "          it should be       2"
    )


def test_several_statements_keep_their_marks():
    report = (
        "Failed example:\n    check(x > 0, x > 5)\nExpected:\n      ✅ x > 0\n      ✅ x > 5\nGot:\n"
        "    Not yet: 1 of 2 checks passed.\n\n      ✅ x > 0\n      ❌ x > 5\n"
        "            x                       is   3\n"
    )
    tc = make_test_case(name="q1.1:", body=">>> check(x > 0, x > 5)\n  ✅ x > 0\n  ✅ x > 5\n")
    tf = results_for((tc, False, report))
    assert tf.summary() == (
        "q1 results:\n"
        "    ❌ q1.1: x > 0, x > 5\n"
        "          ✅ x > 0\n"
        "          ❌ x > 5\n"
        "                x                       is   3"
    )


def test_a_failed_check_report_from_doctest_with_a_blankline():
    tf = results_for(
        (make_test_case(name="q1.1:", body=">>> check(x == 2)\n  ✅ x == 2\n"), False, CHECK_REPORT)
    )
    assert "<BLANKLINE>" not in tf.summary()
    assert tf.summary().endswith(
        "    ❌ q1.1: x == 2\n          x             is   3\n          it should be       2"
    )
