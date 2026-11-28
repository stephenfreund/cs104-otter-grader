# Syncing with upstream

This repository is the CS104 fork of [ucbds-infra/otter-grader](https://github.com/ucbds-infra/otter-grader).
It keeps the package name `otter-grader` and is installed from GitHub, never from PyPI. This file
lists every deliberate difference from upstream, so that a merge of a later upstream release
knows what to keep. The plan behind the fork is `docs/foundation-plan.md` in
[cs104-toolbox](https://github.com/stephenfreund/cs104-toolbox).

## Where the fork stands

| | |
| --- | --- |
| Upstream base | `master` at `6fdd986` (14 November 2026), 20 commits past the `v7.0.0` tag |
| Old CS104 fork | `cs104williams/cs104-otter-grader`, not merged: its features were re-applied by hand |
| Fork version | 1.0.2, the fork's own numbering (`otter/version.py`, `pyproject.toml`) |
| Python | 3.12 and 3.13 |

## How to sync

Once a year, in early summer:

1. `git fetch upstream`, then merge `upstream/master` into a branch. Each feature below is its own
   small commit, so conflicts should be few.
2. If upstream bumps its version, keep the fork's (`otter/version.py`, `pyproject.toml`); the
   generated environments install the fork from its tag (`otter.version.pip_requirement`).
3. Keep `release.yml` deleted, and keep `foundation` among the branches CI runs on.
4. Run `poetry lock`, then the tests: `pytest -m "not docker" test` locally, or CI, which also
   has R. The Docker tests run weekly on GitHub.
5. Re-read this file, and carry over each fix listed under "Fixes from cs104williams".

## Deliberate differences

### Test cases

- **`submit_only` cases** (`otter/assign/tests_manager.py`, `TestCase.submit_only`): a test cell
  whose first line is a comment naming `SUBMIT_ONLY`, or whose test config sets
  `submit_only: true`, is left out of students' tests like a hidden case, but is not hidden in the
  autograder's results. Tests: `test/test_assign/test_cs104.py`.
- **`has_hidden`** (`tests_manager.py`, `ok_test.py`, `exception_test.py`, `TestFile.has_hidden`):
  a question with hidden cases records `has_hidden` in its test files, students' copies included,
  so the results can say so. Written only when true; R's test files have no place for it. Goldens
  of questions with hidden cases carry it.
- **Points stay with their cases** when hidden or `submit_only` cases are left out of students'
  tests (`write_tests`). Upstream paired the remaining cases with the first points in the list.
  This is a bug fix worth offering upstream.
- **A course's `check` sees its statements as text** (`_rewrite_checks` in `ok_test.py`, 1.0.2):
  when the graded namespace's `check` has a `rewrite` (cs104's does), each doctest example is
  rewritten by it before it runs, as the notebook rewrites a cell. So `check(len(numbers) == 3)`
  with `numbers` still `...` reports the blank, not Python's `TypeError`. Otter never imports
  cs104; a failing rewrite leaves the example as written. Tests: `test/test_test_files/test_ok_test.py`.

### Results display (`otter/test_files/abstract_test.py`)

- **A tick or a cross per test case**, in `_repr_html_` (purple, a list), `__repr__`, and
  `summary`: a passed case shows its success message, or else the statement it checks (the last
  line after `>>>`, `TestCase.default_message`); a failed case shows its own failure message, or
  else the statement and, indented below, what it got (after `Got:`) or the last line of the
  exception.
- **A question with hidden cases** ends with "🙀 This part has hidden tests -- check you answers
  carefully!" in the HTML.
- **The summary of a question whose cases all pass** is the single line
  `q1 results:  ✅ All test cases passed!`, without success messages. The summary of all questions
  (`GradingResults.summary`) ends in a newline.
- **OK-format test cases are named `q1.1:`**, not `q1 - 1` (`ok_test.py`).
- **HTML is escaped**; the old fork's was not, and it left a `<samp>` unclosed.
- Upstream's tests of the display, `otter check`, `otter run`, and the execution log expect the
  fork's output. The R fixtures in `test/test_run/test_integration.py` were updated by reasoning
  and need R to run.
- Phase 3 of the plan changes this display to show `check`'s own explanation.

### Packaging and installation

- **The fork installs itself.** The environment `otter generate` builds installs
  `otter-grader[grading,plugins] @ git+https://github.com/stephenfreund/cs104-otter-grader@v<version>`,
  and Colab notebooks `%pip install` the same (`otter/version.py`, `generate/__init__.py`,
  `assign/cell_factory.py`). The tag must exist before an autograder of that version can install.
  The environment goldens name it.
- **jupytext is optional**, in the `r` extra, imported only for R Markdown and Quarto assignments
  (`assign/r_adapter/rmarkdown_converter.py`).
- **Python 3.12 or later** (`pyproject.toml`, `environment.yml`); CI tests 3.12 and 3.13.
- **`release.yml` is removed**, so the fork is never published to PyPI.
- **CI** (`run-tests.yml`, `check-formatting.yml`) also runs on the `foundation` branch.

- **The solutions PDF falls back to LaTeX** when Playwright's Chromium is not installed
  (`otter/assign/__init__.py`), as the old fork did when `wkhtmltopdf` was missing. The HTML
  exporter raises `ChromiumNotFoundError` for this, and restores nbconvert's template even when it
  fails (`otter/export/exporters/via_html.py`).

### Wording

- **The banner** printed by `otter --version` and the autograder reads `cs104` before the version
  (`otter/version.py`).
- **`otter export`** says it runs a submission "against public test cases"
  (`otter/check/notebook.py`).
- **`LICENSE`** adds a copyright line for the CS104 changes below Berkeley's.

## Not carried over from the old fork

- `show_hidden_before_published`: added and removed again in the old fork (`8e5a2fe6`).
- The environment fixes (`jupyter_server`, `nb_conda_kernels`): upstream has both.
- The exponential slowdown fix (`4c6db049`): upstream made the same fix (`f5d8d133`).
- The `pkg_resources` and `IPythonInputSplitter` changes: upstream no longer uses either.
- The `check_str` special case in the display (decision 8), and the old fork's reformatting.

## Fixes from cs104williams

Bug fixes made to `cs104williams/cs104-otter-grader` during Spring 2027 (decision 21), each to be
carried over before Fall 2027.

| Date | cs104williams commit | What | Carried here |
| --- | --- | --- | --- |
| | | (none yet) | |
