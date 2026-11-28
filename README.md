# Otter-Grader: the CS104 fork

[![Run tests](https://github.com/stephenfreund/cs104-otter-grader/actions/workflows/run-tests.yml/badge.svg?branch=foundation)](https://github.com/stephenfreund/cs104-otter-grader/actions/workflows/run-tests.yml)

This is the fork of Berkeley's [Otter-Grader](https://github.com/ucbds-infra/otter-grader) used by
CSCI 104 (Data Science and Computing for All) at Williams College. It keeps the package name
`otter-grader`, and its banner reads `cs104` before the version.

## Installation

Install it from GitHub; `pip install otter-grader` installs Berkeley's instead.

```
pip install "otter-grader[grading,plugins] @ git+https://github.com/stephenfreund/cs104-otter-grader@v1.0.0"
```

It needs Python 3.12 or later. Autograders made with `otter generate` (or `otter assign`), and
notebooks that run on Colab, install this fork from the same tag.

## How it differs from Berkeley's

- **`submit_only` test cases.** A test cell whose first line is `# SUBMIT_ONLY`, or whose test
  config sets `submit_only: true`, is left out of the student's own tests, like a hidden case,
  but is run and shown when the work is submitted.
- **The results say when a question has hidden tests**, from a `has_hidden` entry `otter assign`
  writes into each test file, students' copies included.
- **Results are a tick or a cross per test case**, with the case's success or failure message, or
  else the statement it checks and what it got:

  ```
  p3.1 results:
      ❌ p3.1.1: check(x == 5)
            ValueError: `x` should not be `...`
  ```

  Test cases are named `q1.1:`, `q1.2:`, ..., and `otter export` says it runs the public test
  cases.
- **Fixes:** a question's per-case points stay with their cases when hidden cases are left out of
  students' tests, the HTML of the results is escaped, and the solutions PDF falls back to LaTeX
  when Playwright's Chromium isn't installed.
- **jupytext is optional**, needed only for R Markdown and Quarto assignments
  (`pip install "otter-grader[r] @ ..."`).
- **Versions:** the fork numbers its own releases, starting at 1.0.0 on upstream's `master` after
  7.0.0. It is never published to PyPI.

[`SYNCING.md`](SYNCING.md) lists every difference, what was not carried over from the earlier
CS104 fork, and how the fork is kept up to date with upstream. The plan behind the fork is
[`docs/foundation-plan.md`](https://github.com/stephenfreund/cs104-toolbox/blob/foundation/docs/foundation-plan.md)
in cs104-toolbox.

## Developing

```
poetry install --with dev,test --all-extras
pytest -m "not docker" test     # the Docker tests run weekly on GitHub
make format                     # isort and black, which CI checks
```

## Berkeley's Otter-Grader

Otter Grader is a light-weight, modular open-source autograder developed by the Data Science
Education Program at UC Berkeley. It is designed to work with classes at any scale by abstracting
away the autograding internals in a way that is compatible with any instructor's assignment
distribution and collection pipeline. Otter supports local grading through parallel Docker
containers, grading using the autograder platforms of 3rd party learning management systems (LMSs),
the deployment of an Otter-managed grading virtual machine, and a client package that allows
students to run public checks on their own machines. Otter is designed to grade Python scripts and
Jupyter Notebooks, and is compatible with a few different LMSs, including Canvas and Gradescope.

Its documentation is at [otter-grader.rtfd.io](https://otter-grader.rtfd.io); apart from the
differences above, it describes this fork too. See also its [`CONTRIBUTING.md`](CONTRIBUTING.md)
and [`CHANGELOG.md`](CHANGELOG.md).

The fork is distributed under the same BSD 3-Clause license ([`LICENSE`](LICENSE)).
