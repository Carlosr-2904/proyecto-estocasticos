import unittest

from main import PARAMS_BASE, con, evaluar_hmm, escenario_6


class TestIntegracion(unittest.TestCase):
    def test_hmm_base_y_solapado(self):
        r_base = evaluar_hmm(PARAMS_BASE, 600, 3, 2024, verbose=False)
        self.assertGreater(r_base["acc_suav"], r_base["metricas_suav"]["acc_mayoritario"])
        self.assertGreater(r_base["metricas_suav"]["por_estado"][1]["f1"], 0.7)

        r_sol = evaluar_hmm(con(mu_b=30.0, sd_b=15.0, mu_m=50.0, sd_m=20.0), 800, 3, 2024, verbose=False)
        self.assertIn("cm", r_sol["metricas_suav"])
        self.assertGreater(r_sol["acc_suav"], 0.75)

    def test_escenario_6_ejecuta(self):
        escenario_6()


if __name__ == "__main__":
    unittest.main()
