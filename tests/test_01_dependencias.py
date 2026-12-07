import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROHIBITED_MODULES = {"numpy", "scipy", "pandas", "sklearn", "scikit-learn", "torch", "tensorflow", "pytest", "statistics"}
ALLOWED_MODULES = {"math", "random", "os", "sys", "canal", "estimacion_perdida", "hmm", "mezcla_gaussiana", "main", "experimentos"}


class TestDependencias(unittest.TestCase):
    def test_solo_stdlib_permitida_en_codigo_fuente(self):
        for py_file in sorted(ROOT.glob("*.py")):
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        self.assertNotIn(top, PROHIBITED_MODULES, f"{py_file.name}: prohibido {top}")
                        self.assertIn(top, ALLOWED_MODULES, f"{py_file.name}: módulo inesperado {top}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    self.assertNotIn(top, PROHIBITED_MODULES, f"{py_file.name}: prohibido {top}")
                    self.assertIn(top, ALLOWED_MODULES, f"{py_file.name}: módulo inesperado {top}")

    def test_sin_random_gauss_en_canal(self):
        src = (ROOT / "canal.py").read_text(encoding="utf-8")
        self.assertNotIn(".gauss(", src)
        self.assertNotIn(".normalvariate(", src)


if __name__ == "__main__":
    unittest.main()
