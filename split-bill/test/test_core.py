import unittest

from split_bill.core import format_pesos, parse_amount, split


class ParseAmountTest(unittest.TestCase):
    def test_comma_with_two_decimals(self):
        self.assertEqual(parse_amount("12,50"), 1250)

    def test_comma_with_one_decimal(self):
        self.assertEqual(parse_amount("12,5"), 1250)

    def test_integer(self):
        self.assertEqual(parse_amount("60"), 6000)

    def test_dot_separator(self):
        self.assertEqual(parse_amount("12.05"), 1205)

    def test_zero(self):
        self.assertEqual(parse_amount("0"), 0)

    def test_rejects_invalid_text(self):
        for text in ["abc", "", "12,345", "-5", "1,2,3", "12,"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_amount(text)


class SplitTest(unittest.TestCase):
    def test_even_split(self):
        self.assertEqual(
            split(6000, ["Juan", "Pedro", "Esteban"]),
            {"Juan": 2000, "Pedro": 2000, "Esteban": 2000},
        )

    def test_remainder_is_not_distributed(self):
        self.assertEqual(split(1000, ["A", "B", "C"]), {"A": 333, "B": 333, "C": 333})

    def test_single_person_pays_everything(self):
        self.assertEqual(split(1250, ["Ana"]), {"Ana": 1250})

    def test_rejects_empty_people(self):
        with self.assertRaises(ValueError):
            split(1000, [])

    def test_rejects_duplicate_names(self):
        with self.assertRaises(ValueError):
            split(1000, ["Ana", "Ana"])


class FormatPesosTest(unittest.TestCase):
    def test_formats_cents_with_comma(self):
        self.assertEqual(format_pesos(1250), "$ 12,50")

    def test_pads_cents(self):
        self.assertEqual(format_pesos(1205), "$ 12,05")

    def test_zero(self):
        self.assertEqual(format_pesos(0), "$ 0,00")
