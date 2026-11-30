# Copyright (c) 2023-2026 Andrii Shekhovtsov
# Copyright (c) 2022-2026 Bartlomiej Kizielewicz
import unittest
import numpy as np

from pymcdm import methods
from pymcdm.methods.partial import PROMETHEE_I

class TestPROMETHEE_II(unittest.TestCase):
    """ Test output method with reference:
    [1] Zhao, H., Peng, Y., & Li, W. (2013). Revised PROMETHEE II for improving efficiency in emergency response.
    Procedia Computer Science, 17, 181-188.
    """

    def test_output(self):
        body = methods.PROMETHEE_II('usual')
        matrix = np.array([[4, 3, 2],
                           [3, 2, 4],
                           [5, 1, 3]])

        weights = np.array([0.5, 0.3, 0.2])
        types = np.ones(3)

        output = [0.1, -0.3, 0.2]
        output_method = [round(preference, 2) for preference in body(matrix, weights, types)]

        self.assertListEqual(output, output_method)

    def test_repeated_calls_with_p_and_q(self):
        # Preference functions must not be consumed by the first call.
        matrix = np.array([[4., 3., 2.],
                           [3., 2., 4.],
                           [5., 1., 3.]])
        weights = np.array([0.5, 0.3, 0.2])
        types = np.ones(3)
        p = [2, 2, 2]
        q = [0.5, 0.5, 0.5]

        cases = {
            'p and q': dict(p=p, q=q),
            'only p': dict(p=p),
            'only q': dict(q=q),
        }
        for name, kwargs in cases.items():
            for cls in (methods.PROMETHEE_II, PROMETHEE_I):
                with self.subTest(case=name, method=cls.__name__):
                    pf = 'vshape_2' if name == 'p and q' else (
                        'vshape' if name == 'only p' else 'ushape')
                    body = cls(pf, **kwargs)
                    first = body(matrix, weights, types)
                    second = body(matrix, weights, types)
                    np.testing.assert_allclose(second, first)
