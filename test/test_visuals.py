# Tests of the visualizations (smoke tests and input validation).
import unittest

import matplotlib
matplotlib.use('Agg')  # no windows
import matplotlib.pyplot as plt

from pymcdm.visuals import comet_2d_plot


class TestComet2DPlot(unittest.TestCase):
    def tearDown(self):
        plt.close('all')

    def test_wrong_number_of_criteria(self):
        # The plot is two-dimensional, so exactly two criteria are required.
        cvalues = [[0, 1], [0, 1], [0, 1]]
        alternatives = [[0.5, 0.5, 0.5]]
        with self.assertRaises(ValueError):
            comet_2d_plot(cvalues, alternatives)
