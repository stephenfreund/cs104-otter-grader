"""Tests for what the CS104 fork changes in ``otter assign``."""

import nbformat as nbf
import os
import pytest

from otter.assign import main as assign
from otter.utils import dump_yaml


def code_cell(source, output=None):
    """A code cell, with the text a test expects as its output (or none)."""
    cell = nbf.v4.new_code_cell(source)
    cell.pop("id", None)
    if output is not None:
        cell.outputs = [
            nbf.v4.new_output("execute_result", data={"text/plain": output}, execution_count=1)
        ]
        cell.execution_count = 1
    return cell


def raw_cell(source):
    cell = nbf.v4.new_raw_cell(source)
    cell.pop("id", None)
    return cell


def master_notebook(tests, question_config=None, assignment_config=None):
    """A master notebook with one question, q1, whose test cells are ``tests``."""
    question = {"name": "q1", "manual": False, **(question_config or {})}
    nb = nbf.v4.new_notebook()
    nb.cells = [
        raw_cell(
            "# ASSIGNMENT CONFIG\n"
            + dump_yaml({"tests": {"files": True}, **(assignment_config or {})})
        ),
        raw_cell("# BEGIN QUESTION\n" + dump_yaml(question)),
        raw_cell("# BEGIN SOLUTION"),
        code_cell("x = 2 # SOLUTION"),
        raw_cell("# END SOLUTION"),
        raw_cell("# BEGIN TESTS"),
        *tests,
        raw_cell("# END TESTS"),
        raw_cell("# END QUESTION"),
    ]
    nb.nbformat, nb.nbformat_minor = 4, 4
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb.metadata["language_info"] = {"name": "python"}
    return nb


def run_assign(tmp_path, nb):
    nb_path = tmp_path / "master.ipynb"
    nbf.write(nb, nb_path)
    assign(str(nb_path), str(tmp_path / "output"), no_run_tests=True)
    return tmp_path / "output"


def read_test_file(path):
    """The ``test`` dict of an OK-format test file."""
    env = {}
    exec(path.read_text(), env)
    return env["test"]


def cases(output, kind):
    return read_test_file(output / kind / "tests" / "q1.py")["suites"][0]["cases"]


def test_points_stay_with_their_cases_when_hidden_cases_are_left_out(tmp_path):
    """Upstream paired the remaining cases with the first points in the list, not their own."""
    nb = master_notebook(
        [
            code_cell("x == 2", "True"),
            code_cell("# HIDDEN\nx > 1", "True"),
            code_cell("x < 3", "True"),
        ],
        question_config={"points": [1, 2, 3]},
    )
    output = run_assign(tmp_path, nb)
    assert read_test_file(output / "autograder" / "tests" / "q1.py")["points"] == [1, 2, 3]
    assert read_test_file(output / "student" / "tests" / "q1.py")["points"] == [1, 3]
    assert [c["code"] for c in cases(output, "student")] == [">>> x == 2\nTrue", ">>> x < 3\nTrue"]


def test_submit_only_cases_are_left_out_of_students_tests(tmp_path):
    """A # SUBMIT_ONLY case runs on submission, and is shown there, but not in the notebook."""
    nb = master_notebook(
        [
            code_cell("x == 2", "True"),
            code_cell("# SUBMIT_ONLY\nx > 1", "True"),
            code_cell("# HIDDEN\nx < 3", "True"),
        ]
    )
    output = run_assign(tmp_path, nb)
    assert [(c["code"], c["hidden"]) for c in cases(output, "autograder")] == [
        (">>> x == 2\nTrue", False),
        (">>> x > 1\nTrue", False),
        (">>> x < 3\nTrue", True),
    ]
    assert [c["code"] for c in cases(output, "student")] == [">>> x == 2\nTrue"]


def test_submit_only_in_a_test_config(tmp_path):
    nb = master_notebook(
        [
            code_cell("x == 2", "True"),
            code_cell(
                '""" # BEGIN TEST CONFIG\nsubmit_only: true\n""" # END TEST CONFIG\nx > 1', "True"
            ),
        ]
    )
    output = run_assign(tmp_path, nb)
    assert len(cases(output, "autograder")) == 2
    assert [c["code"] for c in cases(output, "student")] == [">>> x == 2\nTrue"]


def test_submit_only_points_stay_with_their_cases(tmp_path):
    nb = master_notebook(
        [
            code_cell("x == 2", "True"),
            code_cell("# SUBMIT_ONLY\nx > 1", "True"),
            code_cell("x < 3", "True"),
        ],
        question_config={"points": [1, 2, 3]},
    )
    output = run_assign(tmp_path, nb)
    assert read_test_file(output / "student" / "tests" / "q1.py")["points"] == [1, 3]


def test_a_question_with_hidden_cases_says_so(tmp_path):
    """Students' copies leave the hidden cases out, but record that there are some."""
    nb = master_notebook([code_cell("x == 2", "True"), code_cell("# HIDDEN\nx > 1", "True")])
    output = run_assign(tmp_path, nb)
    for kind in ("student", "autograder"):
        assert read_test_file(output / kind / "tests" / "q1.py")["has_hidden"] is True


def test_a_question_without_hidden_cases_leaves_it_out(tmp_path):
    nb = master_notebook([code_cell("x == 2", "True"), code_cell("# SUBMIT_ONLY\nx > 1", "True")])
    output = run_assign(tmp_path, nb)
    for kind in ("student", "autograder"):
        assert "has_hidden" not in read_test_file(output / kind / "tests" / "q1.py")


def test_an_exception_based_test_file_says_so_too(tmp_path):
    test = "def test_q1(x):\n    assert x == 2\n\ntest_q1(x)"
    hidden = "# HIDDEN\ndef test_q1b(x):\n    assert x > 1\n\ntest_q1b(x)"
    nb = master_notebook(
        [code_cell(test), code_cell(hidden)],
        assignment_config={"tests": {"files": True, "ok_format": False}},
    )
    output = run_assign(tmp_path, nb)
    env = {}
    exec((output / "student" / "tests" / "q1.py").read_text(), env)
    assert env["has_hidden"] is True


def test_jupytext_is_not_needed_for_python_assignments():
    """jupytext is optional, so importing otter (for a Python assignment) must not import it."""
    import subprocess
    import sys

    code = "import sys, otter.assign, otter.check, otter.grade, otter.run; print('jupytext' in sys.modules)"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"


def test_r_markdown_without_jupytext_says_how_to_get_it(monkeypatch, tmp_path):
    import builtins

    from otter.assign.r_adapter import rmarkdown_converter

    real_import = builtins.__import__

    def no_jupytext(name, *args, **kwargs):
        if name == "jupytext":
            raise ImportError("No module named 'jupytext'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_jupytext)
    rmd = tmp_path / "hw.Rmd"
    rmd.write_text("---\ntitle: hw\n---\n\n```{r}\nx <- 1\n```\n")
    with pytest.raises(ImportError, match=r"need jupytext.*otter-grader\[r\]"):
        rmarkdown_converter.read_as_notebook(str(rmd))


def test_the_solutions_pdf_falls_back_to_latex_without_chromium(tmp_path):
    """Without Playwright's Chromium, otter assign makes the solutions PDF via LaTeX."""
    from unittest import mock

    from otter.export.exporters.via_html import ChromiumNotFoundError

    calls = []

    def fake_export(src, dest=None, exporter_type=None, **kwargs):
        calls.append((os.path.basename(dest), exporter_type))
        if exporter_type == "html":
            raise ChromiumNotFoundError("no chromium")

    nb = master_notebook([code_cell("x == 2", "True")], assignment_config={"solutions_pdf": True})
    with mock.patch("otter.assign.export_notebook", side_effect=fake_export):
        run_assign(tmp_path, nb)
    assert calls == [("master-sol.pdf", "html"), ("master-sol.pdf", "latex")]


def test_a_failed_html_export_restores_nbconvert_template(tmp_path):
    import nbconvert

    from unittest import mock

    from otter.export.exporters.via_html import ChromiumNotFoundError, PDFViaHTMLExporter

    nb_path = tmp_path / "nb.ipynb"
    nbf.write(nbf.v4.new_notebook(), nb_path)
    before = nbconvert.TemplateExporter.template_name
    with mock.patch("nbconvert.export", side_effect=RuntimeError("use --allow-chromium-download")):
        with pytest.raises(ChromiumNotFoundError, match="playwright install chromium"):
            PDFViaHTMLExporter.convert_notebook(str(nb_path), str(tmp_path / "nb.pdf"))
    assert nbconvert.TemplateExporter.template_name == before
