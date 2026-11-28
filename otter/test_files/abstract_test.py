"""Abstract test objects for providing a schema to write and parse test cases"""

import html

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, replace
from textwrap import dedent, indent
from typing import Any, Optional, Union


def _indent_output(text: str) -> str:
    """The output of a failed test case, indented below the line naming it."""
    return indent(dedent(text), "      ")


def _check_arguments(statement: str) -> Optional[str]:
    """For a statement that is one call of check(...), the text inside its parentheses; else None."""
    if not (statement.startswith("check(") and statement.endswith(")")):
        return None
    inner = statement[len("check(") : -1]
    depth = 0
    for character in inner:
        depth += {"(": 1, "[": 1, "{": 1, ")": -1, "]": -1, "}": -1}.get(character, 0)
        if depth < 0:
            return None  # check(a) and (b): not one call
    return inner.strip() if depth == 0 else None


_MARKS = ("✅", "❌", "– ")


def _trim_check_report(output: str) -> str:
    """
    check's printed report, without its heading, and without the statement's own line when there
    is only one, since the test case's line already names it (decision 43).
    """
    # doctest writes an empty line of output as <BLANKLINE>.
    lines = [
        "" if line.strip() == "<BLANKLINE>" else line for line in output.strip("\n").split("\n")
    ]
    if not lines or not lines[0].strip().startswith("Not yet:"):
        return output
    lines = lines[1:]
    while lines and not lines[0].strip():
        lines = lines[1:]
    statements = [
        i
        for i, line in enumerate(lines)
        if line.strip().startswith(_MARKS) and line.startswith("  ") and not line.startswith("   ")
    ]
    if len(statements) == 1:
        lines = lines[: statements[0]] + lines[statements[0] + 1 :]
    return dedent("\n".join(lines)).strip("\n") + "\n"


@dataclass
class TestCase:
    """
    A dataclass representing a single test case in a test file.
    """

    name: str
    """the name of the test case"""

    body: Any
    """the code for the test case"""

    hidden: bool
    """whether this test case is hidden from students"""

    points: Optional[Union[int, float]]
    """the point value of this test case"""

    success_message: Optional[str]
    """a message to show to students if this test cases passes"""

    failure_message: Optional[str]
    """a message to show to students if this test cases fails"""

    submit_only: bool = False
    """whether this test case is left out of students' tests and run only on submission"""

    def default_message(self) -> str:
        """
        The statement this test case checks, shown as its message: its last statement, without the
        output it expects. For check(...), the statements it checks (CS104, decision 43).
        """
        body = str(self.body)
        if ">>> " not in body:
            return body.strip()  # not a doctest, such as an R test: its code as it is
        last = body.split(">>> ")[-1].split("\n")
        lines = [last[0]] + [line[4:] for line in last[1:] if line.startswith("... ")]
        statement = " ".join(line.strip() for line in lines).strip()
        inner = _check_arguments(statement)
        return inner if inner is not None else statement


@dataclass
class TestCaseResult:
    """
    A dataclass representing the results of running a test case.
    """

    test_case: TestCase
    """the test case"""

    message: Optional[str]
    """an error message if the test case failed"""

    passed: bool
    """whether the test case was passed"""


class TestFile(ABC):
    """
    An (abstract) single test file for Otter. This ABC defines how test results are represented and
    sets up the instance variables tracked by tests. Subclasses should implement the abstract class
    method ``from_file`` and the abstract instance method ``run``.

    Args:
        name (``str``): the name of test file
        path (``str``): the path to the test file
        test_cases (``list[TestCase]``): a list of parsed tests to be run
        all_or_nothing (``bool``): whether the test should be graded all-or-nothing across cases
    """

    name: str
    """the name of test file"""

    path: str
    """the path to the test file"""

    test_cases: list[TestCase]
    """a list of parsed tests to be run"""

    all_or_nothing: bool
    """whether the test should be graded all-or-nothing across cases"""

    test_case_results: list[TestCaseResult]
    """a list of results for the test cases in ``test_cases``"""

    _score: Optional[Union[int, float]]
    """an override for the overall score for this test file"""

    has_hidden: bool
    """whether the question has hidden test cases, which a student's own tests leave out"""

    @staticmethod
    def _failure(tcr: "TestCaseResult") -> tuple[str, Optional[str]]:
        """
        What to show for a failed test case: its message, and the output under it (or ``None``
        when there is none). A failure message of its own goes above the output.
        """
        tc = tcr.test_case
        output = tcr.message or ""
        if "\nGot:\n" in output:
            output = _trim_check_report(
                dedent(output[output.index("\nGot:\n") + len("\nGot:\n") :])
            )
        elif "\nException raised:\n" in output:
            output = output.strip().split("\n")[-1]
        # An instructor's failure message goes above the output, not instead of it (decision 44).
        return (tc.failure_message if tc.failure_message is not None else tc.default_message()), (
            output if output.strip() else None
        )

    @staticmethod
    def _success(tcr: "TestCaseResult") -> str:
        """What to show for a passed test case: its success message, or the statement it checks."""
        tc = tcr.test_case
        return tc.success_message if tc.success_message is not None else tc.default_message()

    def _repr_html_(self):
        li_style = "padding: 10px 0 0 0;"
        ret = (
            f"<strong><p><pre style='display: inline;'>{html.escape(self.name)}</pre> results:</p>"
        )
        ret += '<font color="#a03196"><ul style="list-style: none;">'
        for tcr in self.test_case_results:
            name = html.escape(tcr.test_case.name)
            if tcr.passed:
                message = html.escape(self._success(tcr))
                ret += f'<li style="{li_style}">✅ <samp>{name} {message}</samp></li>'
            else:
                message, output = self._failure(tcr)
                message = html.escape(message)
                if output is None:
                    ret += f'<li style="{li_style}">❌ <samp>{name} {message}</samp></li>'
                else:
                    ret += (
                        f'<li style="{li_style}">❌ <samp>{name} {message}</samp>'
                        f'<pre style="color:#a03196;">{html.escape(_indent_output(output))}</pre></li>\n'
                    )
        if self.has_hidden:
            ret += (
                f'<li style="{li_style}">🙀 <samp>This part has hidden tests -- check you answers '
                "carefully!</samp></li>"
            )
        return ret + "</ul></font></strong>"

    def __repr__(self):
        ret = ""
        for tcr in self.test_case_results:
            if tcr.passed:
                ret += f"✅ {tcr.test_case.name} {self._success(tcr)}\n"
            else:
                message, output = self._failure(tcr)
                if output is None:
                    ret += f"\n❌ {tcr.test_case.name} {message.strip()}\n"
                else:
                    ret += f"\n❌ {tcr.test_case.name} {message}{_indent_output(output.strip())}\n"
        return ret

    def __init__(
        self,
        name: str,
        path: str,
        test_cases: list[TestCase],
        all_or_nothing: bool = True,
        has_hidden: bool = False,
    ):
        self.name = name
        self.path = path
        self.test_cases = test_cases
        self.all_or_nothing = all_or_nothing
        self.test_case_results = []
        self._score = None
        self.has_hidden = has_hidden or any(tc.hidden for tc in test_cases)

    @staticmethod
    def resolve_test_file_points(
        total_points: Optional[Union[int, float, list[Union[int, float]]]],
        test_cases: list[TestCase],
    ) -> list[TestCase]:
        """
        Determine the point value for each test case in a question based on the specified question
        point total, if any, and a list of test cases.

        See :ref:`_test_files_python_resolve_point_values` for details on how point values are
        determined.

        Args:
            total_points (``int | float | list[int | float] | None``): the total point value for the
                question or a list of test case point values
            test_cases (``list[TestCase]``): the test cases in the question

        Returns:
            ``list[TestCase]``: a deep copy of ``test_cases`` with each test case's ``points`` field
                set to its resolved point value
        """
        if isinstance(total_points, list):
            if len(total_points) != len(test_cases):
                raise ValueError(
                    "Points specified in test has different length than number of test cases"
                )
            test_cases = [replace(tc, points=pt) for tc, pt in zip(test_cases, total_points)]
            total_points = None

        elif total_points is not None and not isinstance(total_points, (int, float)):
            raise TypeError(f"Test spec points has invalid type: {type(total_points)}")

        point_values = []
        for test_case in test_cases:
            if test_case.points is not None:
                assert type(test_case.points) in (
                    int,
                    float,
                ), f"Invalid point type: {type(test_case.points)}"
                point_values.append(test_case.points)

            else:
                point_values.append(None)

        pre_specified = sum(p for p in point_values if p is not None)
        if total_points is not None:
            if pre_specified > total_points:
                raise ValueError("More points specified in test cases than allowed for test")

            else:
                try:
                    per_remaining = (total_points - pre_specified) / sum(
                        1 for p in point_values if p is None
                    )
                except ZeroDivisionError:
                    per_remaining = 0.0

        else:
            if pre_specified == 0 and all(p in (0, None) for p in point_values):
                # if only zeros specified, assume test worth 1 pt and divide amongst nonzero cases
                try:
                    per_remaining = 1 / sum(p is None for p in point_values)
                except ZeroDivisionError:
                    per_remaining = 0.0

            else:
                # assume all other tests are worth 0 points
                per_remaining = 0.0

        point_values = [p if p is not None else per_remaining for p in point_values]
        return [replace(tc, points=p) for tc, p in zip(test_cases, point_values)]

    @property
    def passed_all(self) -> bool:
        """whether all test cases in this test file were passed"""
        return all(tcr.passed for tcr in self.test_case_results)

    @property
    def passed_all_public(self) -> bool:
        """whether all public test cases in this test file were passed"""
        return all(tcr.passed for tcr in self.test_case_results if not tcr.test_case.hidden)

    @property
    def all_public(self) -> bool:
        """whether all test cases in this test file are public"""
        return all(not tc.hidden for tc in self.test_cases)

    @property
    def grade(self) -> float:
        """the percentage of points earned in this test file"""
        if self.all_or_nothing and not self.passed_all:
            return 0
        elif self.all_or_nothing and self.passed_all:
            return 1
        else:
            return sum(tcr.test_case.points for tcr in self.test_case_results if tcr.passed) / sum(
                tc.points for tc in self.test_cases
            )

    @property
    def score(self) -> Union[int, float]:
        """the total points earned in this test file"""
        if self._score is not None:
            return self._score
        if self.all_or_nothing:
            return self.grade * self.possible
        return sum(tcr.test_case.points for tcr in self.test_case_results if tcr.passed)

    @property
    def possible(self) -> Union[int, float]:
        """the total points possible in this test file"""
        return sum(tc.points for tc in self.test_cases)

    def update_score(self, new_score: Union[int, float]):
        """
        Override the score for this test file to a specified value.

        Args:
            new_score (``int | float``): the new score
        """
        self._score = new_score

    def to_dict(self):
        """
        Convert this ``TestFile`` to a JSON-serializable ``dict``.

        Returns:
            ``dict[str, Any]``: the dictionary representation of this ``TestFile``
        """
        return {
            "score": self.score,
            "possible": self.possible,
            "name": self.name,
            "path": self.path,
            "test_cases": [asdict(tc) for tc in self.test_cases],
            "all_or_nothing": self.all_or_nothing,
            "test_case_results": [asdict(tcr) for tcr in self.test_case_results],
        }

    def summary(self, public_only: bool = False) -> str:
        """
        Generate a plaintext string summarizing the results of each test case in this test file.

        Args:
            public_only (``bool``): whether only public test cases should be included in the summary

        Returns:
            ``str``: the summary
        """
        if (not public_only and self.passed_all) or (public_only and self.passed_all_public):
            return f"{self.name} results:  ✅ All test cases passed!"

        tcrs = self.test_case_results
        if public_only:
            tcrs = [tcr for tcr in tcrs if not tcr.test_case.hidden]

        tcr_summaries = []
        for tcr in tcrs:
            if not tcr.passed:
                message, output = self._failure(tcr)
                if output is None:
                    smry = f"❌ {tcr.test_case.name} {message}"
                else:
                    smry = f"❌ {tcr.test_case.name} {message}\n{_indent_output(output)}"
                tcr_summaries.append(smry.strip())

        return f"{self.name} results:\n" + indent("\n\n".join(tcr_summaries), "    ")

    @classmethod
    @abstractmethod
    def from_file(cls, path: str) -> "TestFile":
        """
        Create a ``TestFile`` from the contents of the provided file path.

        Args:
            path (``str``): the test file path

        Returns:
            ``TestFile``: the initialized test file
        """
        ...

    @classmethod
    @abstractmethod
    def from_metadata(cls, s: Any, path: str) -> "TestFile":
        """
        Parse a test file from data stored in a notebook's metadata.

        Args:
            s (``Any``): the test file contents from the notebook metadata
            path (``str``): the path to the notebook

        Returns:
            ``TestFile``: the parsed test file.
        """
        ...

    @abstractmethod
    def run(self, global_environment: dict[str, Any]):
        """
        Run the test cases in this test file.

        Args:
            global_environment (``dict[str, Any]``): the environment to run the test cases against
        """
        ...
