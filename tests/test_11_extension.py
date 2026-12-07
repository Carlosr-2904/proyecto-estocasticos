import unittest

from canal import CanalTresEstados, canal_tres_base, a_observaciones
import hmm


class TestExtension(unittest.TestCase):
    def test_canal_tres_estados(self):
        c = canal_tres_base(seed=7)
        pi = c.distribucion_estacionaria()
        self.assertAlmostEqual(sum(pi), 1.0, places=12)
        self.assertTrue(all(x > 0.0 for x in pi))
        est, per, lat = c.simular(300)
        self.assertEqual(len(est), 300)
        self.assertTrue(set(est) <= {0, 1, 2})
        for p, l in zip(per, lat):
            if p == 1:
                self.assertIsNone(l)
            else:
                self.assertGreaterEqual(l, 1.0)
        with self.assertRaises(ValueError):
            CanalTresEstados([[1, 0, 0], [0, 1, 0], [0.2, 0.2, 0.2]], (0, 0, 0), (1, 2, 3), (1, 1, 1))

    def test_desempate_por_perdida_si_medias_casi_iguales(self):
        m = hmm.ModeloCanal(
            [0.4, 0.6],
            [[0.9, 0.1], [0.2, 0.8]],
            [0.40, 0.05],
            [30.2, 30.0],
            [5.0, 4.0],
        )
        ordenado = m.ordenado()
        self.assertAlmostEqual(ordenado.p[0], 0.05)
        self.assertAlmostEqual(ordenado.mu[0], 30.0)

    def test_puntaje_condicional_marca_perdidas(self):
        m = hmm.ModeloCanal([0.5, 0.5], [[0.9, 0.1], [0.2, 0.8]], [0.1, 0.5], [20.0, 80.0], [3.0, 10.0])
        obs = [(0, 20.0), (1, 0.0), (0, 81.0)]
        estados = [0, 0, 1]
        puntajes = hmm.puntajes_latencia_condicional(m, obs, estados)
        self.assertEqual(len(puntajes), 3)
        self.assertIsNone(puntajes[1])
        self.assertGreater(puntajes[0], hmm.log_pdf_estado(m, 0, 80.0))


if __name__ == "__main__":
    unittest.main()
