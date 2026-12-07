import random
import unittest

import mezcla_gaussiana as mg


class TestGMM(unittest.TestCase):
    def test_dataset_constante_no_colapsa(self):
        datos = [25.0] * 30
        mz, hist, _ = mg.em_mezcla(datos, 2, random.Random(1), max_iter=20)
        self.assertTrue(all(v > 0.0 for v in mz.var))
        self.assertAlmostEqual(hist[-1], mz.loglik(datos), places=8)

    def test_loglik_final_coincide_sin_convergencia(self):
        rng = random.Random(42)
        datos = [rng.gauss(20.0, 3.0) for _ in range(40)] + [rng.gauss(60.0, 5.0) for _ in range(40)]
        mz, hist, _ = mg.em_mezcla(datos, 2, random.Random(3), max_iter=2, tol=1e-12)
        self.assertEqual(len(hist), 3)
        self.assertAlmostEqual(hist[-1], mz.loglik(datos), places=10)

    def test_validaciones_gmm(self):
        rng = random.Random(1)
        with self.assertRaises(ValueError):
            mg.em_mezcla([], 2, rng)
        with self.assertRaises(ValueError):
            mg.em_mezcla([1.0, 2.0], 0, rng)
        with self.assertRaises(ValueError):
            mg.em_mezcla([1.0, 2.0], 3, rng)
        mz = mg.Mezcla([0.5, 0.5], [10.0, 20.0], [2.0, 2.0])
        with self.assertRaises(ValueError):
            mg.mdl(mz, [])
        with self.assertRaises(ValueError):
            mg.umbral_anomalia(mz, [], 0.01)
        with self.assertRaises(ValueError):
            mg.umbral_anomalia(mz, [10.0, 20.0], 1.0)


if __name__ == "__main__":
    unittest.main()
