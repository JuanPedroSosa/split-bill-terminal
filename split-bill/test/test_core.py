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
        for text in ["abc", "", "12,345", "-5", "1,2,3", "12,", "12.", ".5", ",5", "١٢", "１２"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_amount(text)

    def test_ignores_surrounding_whitespace(self):
        self.assertEqual(parse_amount(" 12,50 "), 1250)

    def test_large_amount(self):
        self.assertEqual(parse_amount("1000000,01"), 100000001)


class SplitTest(unittest.TestCase):
    def test_even_split(self):
        self.assertEqual(
            split(6000, ["Juan", "Pedro", "Esteban"]),
            {"Juan": 2000, "Pedro": 2000, "Esteban": 2000},
        )

    def test_remainder_goes_to_first_people(self):
        self.assertEqual(split(1000, ["A", "B", "C"]), {"A": 334, "B": 333, "C": 333})

    def test_two_leftover_cents_go_to_first_two(self):
        self.assertEqual(split(1001, ["A", "B", "C"]), {"A": 334, "B": 334, "C": 333})

    def test_shares_sum_to_total_for_three_people(self):
        total = parse_amount("10")
        shares = split(total, ["juan", "pedro", "esteban"])
        self.assertEqual(sum(shares.values()), total)

    def test_shares_sum_to_total_for_any_split(self):
        for total in range(0, 200):
            for people_count in range(1, 8):
                people = [f"p{i}" for i in range(people_count)]
                with self.subTest(total=total, people=people_count):
                    self.assertEqual(sum(split(total, people).values()), total)

    def test_single_person_pays_everything(self):
        self.assertEqual(split(1250, ["Ana"]), {"Ana": 1250})

    def test_rejects_empty_people(self):
        with self.assertRaises(ValueError):
            split(1000, [])

    def test_rejects_duplicate_names(self):
        with self.assertRaises(ValueError):
            split(1000, ["Ana", "Ana"])

    def test_rejects_duplicate_names_differing_in_spaces(self):
        with self.assertRaises(ValueError):
            split(1000, ["Ana", " Ana "])

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            split(1000, ["Ana", ""])

    def test_rejects_blank_name(self):
        with self.assertRaises(ValueError):
            split(1000, ["Ana", "   "])

    def test_strips_names(self):
        self.assertEqual(split(1000, [" Ana ", "Luis"]), {"Ana": 500, "Luis": 500})

    def test_keeps_input_order(self):
        self.assertEqual(list(split(1000, ["Zoe", "Ana", "Luis"])), ["Zoe", "Ana", "Luis"])


class FormatPesosTest(unittest.TestCase):
    def test_formats_cents_with_comma(self):
        self.assertEqual(format_pesos(1250), "$ 12,50")

    def test_pads_cents(self):
        self.assertEqual(format_pesos(1205), "$ 12,05")

    def test_zero(self):
        self.assertEqual(format_pesos(0), "$ 0,00")
