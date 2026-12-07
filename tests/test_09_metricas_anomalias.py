import unittest

from main import metricas_clasificacion


class TestMetricasAnomalias(unittest.TestCase):
    def test_matriz_confusion_y_baseline(self):
        reales = [0, 0, 0, 0, 1, 1]
        pred =   [0, 0, 0, 1, 1, 0]
        met = metricas_clasificacion(reales, pred)
        self.assertEqual(met["cm"], [[3, 1], [1, 1]])
        self.assertAlmostEqual(met["acc"], 4 / 6)
        self.assertAlmostEqual(met["acc_mayoritario"], 4 / 6)
        self.assertEqual(met["clase_mayoritaria"], 0)
        self.assertAlmostEqual(met["por_estado"][0]["precision"], 3 / 4)
        self.assertAlmostEqual(met["por_estado"][0]["recall"], 3 / 4)
        self.assertAlmostEqual(met["por_estado"][1]["precision"], 1 / 2)
        self.assertAlmostEqual(met["por_estado"][1]["recall"], 1 / 2)
        self.assertAlmostEqual(met["por_estado"][1]["f1"], 0.5)


if __name__ == "__main__":
    unittest.main()
