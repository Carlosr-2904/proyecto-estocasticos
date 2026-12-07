import random
import unittest

import hmm


class TestHMMValidacion(unittest.TestCase):
    def test_modelo_invalido(self):
        with self.assertRaises(ValueError):
            hmm.ModeloCanal([0.5, 0.6], [[0.9, 0.1], [0.2, 0.8]], [0.1, 0.5], [20.0, 80.0], [3.0, 10.0])
        with self.assertRaises(ValueError):
            hmm.ModeloCanal([0.5, 0.5], [[0.9, 0.2], [0.2, 0.8]], [0.1, 0.5], [20.0, 80.0], [3.0, 10.0])
        with self.assertRaises(ValueError):
            hmm.ModeloCanal([0.5, 0.5], [[0.9, 0.1], [0.2, 0.8]], [0.1, 1.2], [20.0, 80.0], [3.0, 10.0])
        with self.assertRaises(ValueError):
            hmm.ModeloCanal([0.5, 0.5], [[0.9, 0.1], [0.2, 0.8]], [0.1, 0.5], [20.0, 80.0], [0.0, 10.0])

    def test_secuencia_vacia_y_sin_acks(self):
        rng = random.Random(7)
        with self.assertRaises(ValueError):
            hmm.inicializar_aleatorio(rng, [])
        obs_solo_perdidas = [(1, 0.0)] * 10
        m0 = hmm.inicializar_aleatorio(rng, obs_solo_perdidas)
        self.assertEqual(len(m0.mu), 2)
        m1, hist = hmm.baum_welch(obs_solo_perdidas, m0, max_iter=5, pseudo=0.0)
        self.assertEqual(len(m1.pi), 2)
        self.assertTrue(len(hist) >= 1)

    def test_baum_welch_cero_ocupacion_sin_pseudo(self):
        # Estado 1 tiene prob 0 de inicio y prob 0 de transición desde 0
        m = hmm.ModeloCanal([1.0, 0.0], [[1.0, 0.0], [0.5, 0.5]], [0.1, 0.5], [20.0, 80.0], [3.0, 10.0])
        obs = [(0, 20.0), (0, 21.0), (1, 0.0), (0, 19.0)]
        m_out, hist = hmm.baum_welch(obs, m, max_iter=5, pseudo=0.0)
        self.assertAlmostEqual(sum(m_out.A[1]), 1.0, places=6)
        self.assertTrue(len(hist) >= 1)


if __name__ == "__main__":
    unittest.main()
