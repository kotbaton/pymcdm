# Runs the examples from docstrings (doctests) as a part of the `unittest` suite.
#
# Thanks to the `load_tests` protocol, `python -m unittest` discovers this module
# and adds the doctests of all modules of the `pymcdm` package to the test suite.
import doctest
import importlib
import pkgutil
import warnings

import matplotlib
matplotlib.use('Agg')  # no windows: some examples call plt.show()
import matplotlib.pyplot as plt

import pymcdm


def _modules():
    """ All modules of the package, which docstring examples are tested. """
    yield pymcdm
    for info in pkgutil.walk_packages(pymcdm.__path__, 'pymcdm.'):
        yield importlib.import_module(info.name)


_warnings_context = None


def _set_up(_):
    # Every docstring starts with a clean matplotlib state (no figures
    # left by the previous example, so `plt.gca()` does not reuse them).
    plt.close('all')
    # UserWarnings from examples are expected (e.g. `plt.show()` on the
    # non-interactive backend, or the validators' warnings), so hide them.
    global _warnings_context
    _warnings_context = warnings.catch_warnings()
    _warnings_context.__enter__()
    warnings.simplefilter('ignore', UserWarning)


def _tear_down(_):
    _warnings_context.__exit__(None, None, None)
    plt.close('all')


def load_tests(loader, tests, pattern):
    for module in _modules():
        tests.addTests(doctest.DocTestSuite(module, setUp=_set_up, tearDown=_tear_down))
    return tests
