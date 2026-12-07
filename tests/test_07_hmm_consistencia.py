import random
import unittest

from canal import CanalGilbertElliott, a_observaciones
import hmm


class TestHMMConsistencia(unittest.TestCase):
    def test_gamma_xi_normalizacion_y_marginal(self):
        c_gen = CanalGilbertElliott(0.05, 0.20, 0.01, 0.50, 20.0, 3.0, 80.0, 20.0, seed=99)
        _, per, lat = c_gen.simular(100)
        obs = a_observaciones(per, lat)
        m = hmm.inicializar_aleatorio(random.Random(10), obs)
        alpha, beta, c, B, _ = hmm.forward_backward(m, obs)
        for t in range(len(obs) - 1):
            g = hmm.gamma_en(alpha, beta, t)
            xi_t = hmm.xi_en(alpha, beta, m.A, B, c, t)
            self.assertAlmostEqual(sum(g), 1.0, places=12)
            self.assertAlmostEqual(sum(sum(row) for row in xi_t), 1.0, places=12)
            for i in (0, 1):
                self.assertAlmostEqual(sum(xi_t[i]), g[i], places=10)

    def test_monotonia_em_puro(self):
        c_gen = CanalGilbertElliott(0.05, 0.20, 0.01, 0.50, 20.0, 3.0, 80.0, 20.0, seed=123)
        _, per, lat = c_gen.simular(300)
        obs = a_observaciones(per, lat)
        m0 = hmm.inicializar_aleatorio(random.Random(5), obs)
        _, hist = hmm.baum_welch(obs, m0, max_iter=30, tol=1e-9, pseudo=0.0)
        for i in range(len(hist) - 1):
            self.assertGreaterEqual(hist[i + 1] - hist[i], -1e-7)

    def test_ordenado_invariante(self):
        m = hmm.ModeloCanal([0.2, 0.8], [[0.7, 0.3], [0.1, 0.9]], [0.5, 0.01], [80.0, 20.0], [20.0, 3.0])
        m_ord = m.ordenado()
        self.assertEqual(m_ord.mu, [20.0, 80.0])
        obs = [(0, 21.0), (1, 0.0), (0, 75.0)]
        self.assertAlmostEqual(hmm.forward_backward(m, obs)[4], hmm.forward_backward(m_ord, obs)[4], places=10)


if __name__ == "__main__":
    unittest.main()
