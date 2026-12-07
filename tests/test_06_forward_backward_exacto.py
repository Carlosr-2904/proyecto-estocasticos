import itertools
import math
import unittest

import hmm


def enumeracion_exhaustiva(m, obs):
    T = len(obs)
    joint_probs = []
    for path in itertools.product((0, 1), repeat=T):
        prob = m.pi[path[0]] * hmm.emision(m, path[0], obs[0])
        for t in range(1, T):
            prob *= m.A[path[t - 1]][path[t]] * hmm.emision(m, path[t], obs[t])
        joint_probs.append((path, prob))
    total = sum(p for _, p in joint_probs)
    gamma_exact = [[0.0, 0.0] for _ in range(T)]
    xi_exact = [[[0.0, 0.0], [0.0, 0.0]] for _ in range(T - 1)]
    for path, p in joint_probs:
        post = p / total
        for t in range(T):
            gamma_exact[t][path[t]] += post
        for t in range(T - 1):
            xi_exact[t][path[t]][path[t + 1]] += post
    return math.log(total), gamma_exact, xi_exact


class TestForwardBackwardExacto(unittest.TestCase):
    def test_enumeracion_exhaustiva_t5(self):
        m = hmm.ModeloCanal([0.7, 0.3], [[0.85, 0.15], [0.25, 0.75]], [0.05, 0.55], [20.0, 75.0], [4.0, 15.0])
        obs = [(0, 19.5), (1, 0.0), (0, 68.0), (0, 22.0), (1, 0.0)]
        ll_ex, g_ex, x_ex = enumeracion_exhaustiva(m, obs)
        alpha, beta, c, B, ll_fb = hmm.forward_backward(m, obs)
        self.assertAlmostEqual(ll_fb, ll_ex, places=10)
        for t in range(len(obs)):
            g_fb = hmm.gamma_en(alpha, beta, t)
            for s in (0, 1):
                self.assertAlmostEqual(g_fb[s], g_ex[t][s], places=10)
        for t in range(len(obs) - 1):
            x_fb = hmm.xi_en(alpha, beta, m.A, B, c, t)
            for i in (0, 1):
                for j in (0, 1):
                    self.assertAlmostEqual(x_fb[i][j], x_ex[t][i][j], places=10)


if __name__ == "__main__":
    unittest.main()
