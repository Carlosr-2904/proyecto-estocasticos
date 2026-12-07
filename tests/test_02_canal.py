import math
import unittest

from canal import CanalGilbertElliott, a_observaciones


class TestCanal(unittest.TestCase):
    def test_cantidades_teoricas_y_simulacion(self):
        c = CanalGilbertElliott(0.05, 0.20, 0.01, 0.50, 20.0, 3.0, 80.0, 20.0, seed=42)
        pi = c.distribucion_estacionaria()
        self.assertAlmostEqual(pi[0], 0.8, places=12)
        self.assertAlmostEqual(pi[1], 0.2, places=12)
        self.assertAlmostEqual(c.tasa_perdida_real(), 0.8 * 0.01 + 0.2 * 0.50, places=12)
        est, per, lat = c.simular(200)
        self.assertEqual(len(est), 200)
        self.assertEqual(len(per), 200)
        self.assertEqual(len(lat), 200)
        for p, l in zip(per, lat):
            if p == 1:
                self.assertIsNone(l)
            else:
                self.assertGreaterEqual(l, 1.0)
        obs = a_observaciones(per, lat)
        self.assertEqual(len(obs), 200)

    def test_box_muller_media_y_desv(self):
        c = CanalGilbertElliott(0.5, 0.5, 0.0, 0.0, 50.0, 4.0, 50.0, 4.0, seed=123)
        muestras = [c._normal_box_muller(50.0, 4.0) for _ in range(4000)]
        media = sum(muestras) / len(muestras)
        sd = math.sqrt(sum((x - media) ** 2 for x in muestras) / len(muestras))
        self.assertAlmostEqual(media, 50.0, delta=0.3)
        self.assertAlmostEqual(sd, 4.0, delta=0.3)

    def test_validacion_parametros(self):
        with self.assertRaises(ValueError):
            CanalGilbertElliott(0.0, 0.0, 0.1, 0.2, 20.0, 3.0, 80.0, 20.0)
        with self.assertRaises(ValueError):
            CanalGilbertElliott(-0.1, 0.2, 0.1, 0.2, 20.0, 3.0, 80.0, 20.0)
        with self.assertRaises(ValueError):
            CanalGilbertElliott(0.1, 0.2, 1.2, 0.2, 20.0, 3.0, 80.0, 20.0)
        with self.assertRaises(ValueError):
            CanalGilbertElliott(0.1, 0.2, 0.1, 0.2, 20.0, 0.0, 80.0, 20.0)
        c = CanalGilbertElliott(0.1, 0.2, 0.1, 0.2, 20.0, 3.0, 80.0, 20.0, seed=1)
        with self.assertRaises(ValueError):
            c.simular(-5)


if __name__ == "__main__":
    unittest.main()
