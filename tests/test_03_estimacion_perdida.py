import unittest

from estimacion_perdida import PosteriorBeta, estimacion_ml


class TestEstimacionPerdida(unittest.TestCase):
    def test_estimacion_ml_valida(self):
        self.assertAlmostEqual(estimacion_ml([0, 1, 0, 1, 0]), 0.4)
        self.assertAlmostEqual(estimacion_ml([0, 0, 0]), 0.0)
        self.assertAlmostEqual(estimacion_ml([1, 1]), 1.0)

    def test_estimacion_ml_invalida(self):
        with self.assertRaises(ValueError):
            estimacion_ml([])
        with self.assertRaises(ValueError):
            estimacion_ml([0, 2, 1])
        with self.assertRaises(ValueError):
            estimacion_ml([0.5, 1])
        with self.assertRaises(ValueError):
            estimacion_ml([True, False])

    def test_posterior_beta_validacion_y_actualizacion(self):
        with self.assertRaises(ValueError):
            PosteriorBeta(0.0, 1.0)
        with self.assertRaises(ValueError):
            PosteriorBeta(1.0, -2.0)
        p = PosteriorBeta(1.0, 1.0)
        p.actualizar(1)
        p.actualizar_lote([0, 0, 1])
        self.assertEqual((p.a, p.b), (3.0, 3.0))
        self.assertAlmostEqual(p.media(), 0.5)
        self.assertAlmostEqual(p.varianza(), (3.0 * 3.0) / (36.0 * 7.0))
        with self.assertRaises(ValueError):
            p.actualizar(2)


if __name__ == "__main__":
    unittest.main()
