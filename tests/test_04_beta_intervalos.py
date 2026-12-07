import math
import unittest

from estimacion_perdida import PosteriorBeta


class TestBetaIntervalos(unittest.TestCase):
    def test_beta_uniforme_analitico(self):
        p = PosteriorBeta(1.0, 1.0)
        lo, hi = p.intervalo(nivel=0.95, puntos=1000)
        self.assertAlmostEqual(lo, 0.025, delta=1e-4)
        self.assertAlmostEqual(hi, 0.975, delta=1e-4)

    def test_beta_2_1_analitico(self):
        # CDF(t) = t^2 => cuantiles sqrt(0.025) y sqrt(0.975)
        p = PosteriorBeta(2.0, 1.0)
        lo, hi = p.intervalo(nivel=0.95, puntos=2000)
        self.assertAlmostEqual(lo, math.sqrt(0.025), delta=1e-3)
        self.assertAlmostEqual(hi, math.sqrt(0.975), delta=1e-3)

    def test_beta_1_2_analitico(self):
        # CDF(t) = 1 - (1 - t)^2 => cuantiles 1 - sqrt(0.975) y 1 - sqrt(0.025)
        p = PosteriorBeta(1.0, 2.0)
        lo, hi = p.intervalo(nivel=0.95, puntos=2000)
        self.assertAlmostEqual(lo, 1.0 - math.sqrt(0.975), delta=1e-3)
        self.assertAlmostEqual(hi, 1.0 - math.sqrt(0.025), delta=1e-3)

    def test_simetria_y_validacion_intervalo(self):
        p = PosteriorBeta(5.0, 5.0)
        lo, hi = p.intervalo(nivel=0.90, puntos=1000)
        self.assertAlmostEqual(lo + hi, 1.0, delta=1e-4)
        with self.assertRaises(ValueError):
            p.intervalo(nivel=1.0)
        with self.assertRaises(ValueError):
            p.intervalo(puntos=5)


if __name__ == "__main__":
    unittest.main()
