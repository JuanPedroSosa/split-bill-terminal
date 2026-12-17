import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from split_bill.cli import main

PROJECT_DIR = Path(__file__).resolve().parent.parent


class MainTest(unittest.TestCase):
    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_prints_one_line_per_person(self):
        code, out, _ = self.run_main(["60", "Juan", "Pedro", "Esteban"])
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines(),
            ["Juan: $ 20,00", "Pedro: $ 20,00", "Esteban: $ 20,00"],
        )

    def test_decimal_amount(self):
        code, out, _ = self.run_main(["12,5", "Ana", "Luis"])
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["Ana: $ 6,25", "Luis: $ 6,25"])

    def test_missing_people_prints_usage(self):
        code, out, err = self.run_main(["60"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("uso:", err)

    def test_invalid_amount_reports_error(self):
        code, out, err = self.run_main(["abc", "Ana"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("importe inválido", err)

    def test_duplicate_names_report_error(self):
        code, out, err = self.run_main(["10", "Ana", "Ana"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("repetirse", err)

    def test_empty_name_reports_error(self):
        code, out, err = self.run_main(["10", "Ana", " "])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("vacíos", err)

    def test_remainder_goes_to_first_people(self):
        code, out, _ = self.run_main(["10", "juan", "pedro", "esteban"])
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines(),
            ["juan: $ 3,34", "pedro: $ 3,33", "esteban: $ 3,33"],
        )

    def test_zero_amount(self):
        code, out, _ = self.run_main(["0", "Ana", "Luis"])
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["Ana: $ 0,00", "Luis: $ 0,00"])

    def test_single_person(self):
        code, out, _ = self.run_main(["45,5", "Ana"])
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["Ana: $ 45,50"])


class ModuleEntryPointTest(unittest.TestCase):
    def test_python_m_split_bill(self):
        result = subprocess.run(
            [sys.executable, "-m", "split_bill", "60", "Juan", "Pedro", "Esteban"],
            cwd=PROJECT_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["Juan: $ 20,00", "Pedro: $ 20,00", "Esteban: $ 20,00"],
        )


class WeightedMainTest(unittest.TestCase):
    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_weighted_example(self):
        code, out, err = self.run_main(["60", "Flor", "Juan:2", "Sasha"])
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines(),
            ["Flor: $ 15,00", "Juan: $ 30,00", "Sasha: $ 15,00"],
        )
        self.assertEqual(err, "")

    def test_invalid_weight_fails(self):
        for weight in ["0", "-1", "1.5", "1,5", "abc", "", "١"]:
            with self.subTest(weight=weight):
                code, out, err = self.run_main(["10", "Ana", f"Luis:{weight}"])
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertIn("peso inválido", err)
