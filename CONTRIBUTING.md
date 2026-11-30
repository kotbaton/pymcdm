# Contributing to PyMCDM

In this document we describe some rules on contributing to the PyMCDM library.

## Setting up the development environment

The library requires Python 3.11 or newer. Clone the repository and install the package in the editable mode
together with the development dependencies (`ruff`, `pre-commit`, `coverage`, `build` and `twine`) with one command:

```bash
pip install -e ".[dev]"
```

The dependencies needed only to build the documentation are in a separate group: `pip install -e ".[docs]"`.

## Git hooks (strongly recommended)

The repository contains configuration of the [pre-commit](https://pre-commit.com/) hooks. Git does not activate them
by itself, so after installing the development dependencies run **once**:

```bash
pre-commit install
```

From now on the hooks run on every `git commit`. The first two block the commit if they fail:

* `ruff check` checks the code with the linter (the rules are defined in `pyproject.toml`).
* `tests` runs all tests together with the doctests. It takes a couple of seconds.
* `coverage total` only prints the total test coverage (in %). For the list of files run
  `coverage report --skip-covered --sort=cover`.

In exceptional cases (e.g. a work-in-progress commit) you can skip the hooks with `git commit --no-verify`.

## Running the tests and the linter

* Tests, together with the doctests (examples from docstrings): `python -m unittest` (`pytest` is not required).
* Linter: `ruff check .` (`ruff check --fix .` fixes a part of the findings automatically).
* Coverage: `coverage run -m unittest && coverage report`.

Examples in docstrings are tested, so they must match the real output. Print results as arrays
(`print(np.round(result, 4))`) instead of lists of scalars, and assign the result of the plotting functions
(`ax = boxplot(data)`).

## Continuous integration

Every pull request runs the GitHub Actions workflow (CI): the tests on Python 3.11-3.14 (including NumPy 1.x
and 2.x), the linter and the package build. The coverage report in CI is informational only.

## Checklist for adding the new MCDA method to the library

Suppose you want to add method XYZ to the library.

* Add implementation of the new method to `pymcdm/methods/xyz.py`. Method should be implemented as a class,
  with all parameters in constructor. Method's class should be inherited from `MCDA_Method` (`mcda_METHOD.py`).
  Docstring of the class should contain paper for the reference implementation.

* Add import of the new method in `pymcdm/method/__init__.py` so it could be imported properly with the rest of the method.

* Add the unit test to a new `test/methods/test_xyz.py` file (one file per method, mirroring `pymcdm/methods/xyz.py`).
  See how tests for other methods are made in the `test/methods/` directory. Test should be based on the scientific
  paper with numerical example of the method using.

* Prefer tests based on original authors and original examples. Add at least one unit test that uses a numerical case
  from an earlier/ foundational paper for the method (not only examples from your own work).

* Add a short usage example to the docstring of the method. It is tested as a doctest, so it must match the real output.
  Make sure that `python -m unittest` and `ruff check .` pass before opening a pull request.

* Add the reference and the method acronym and the full name to the `README.md`. Use APA citation style.

* Add the method to the documentation index `docs/pymcdm.methods.rst` in the same manner as existing methods so it appears in built docs.

* Add a brief description to the User Guide similar to other methods and, if relevant,
  include cross-references to module guides such as `docs/modules/european_school.rst`.

## Additional recommendations for new methods addition

* Avoid duplicating existing utilities. For example, if your method requires a normalization that is already 
  implemented (e.g., sum normalization), verify whether a new normalization is truly different.
  If it is redundant, remove the duplicate implementation and its tests.

* Ensure your implementation follows the original paper's definitions and notation where possible.
  State in the method docstring which reference you used as the authoritative source.
