import unittest

from rab_analyzer.preprocessing import CleanedExpense, clean_expense, display_group_label


class PreprocessingTests(unittest.TestCase):
    def test_item_aliases_preserve_sizes_and_packages(self):
        for spelling in ("T-Shirt Panitia", "Tshirt Panitia", "  T-Shirt\n  panitia "):
            with self.subTest(spelling=spelling):
                self.assertEqual(clean_expense(spelling, 1, 20, None),
                                 CleanedExpense("t-shirt panitia", "eligible"))
        for item in ("Air Mineral 200ml", "Air Mineral 600ml", "Sound system & MC"):
            with self.subTest(item=item):
                self.assertEqual(clean_expense(item, 1, 20, None).normalized_name, item.lower())

    def test_blank_and_summary_rows_are_excluded(self):
        cases = {
            None: "blank_name",
            " — ": "blank_name",
            "Sub total segmen 2": "summary_row",
            "Grand Total Anggaran Event": "summary_row",
            "Total Pengeluaran Keseluruhan": "summary_row",
            "Rekapitulasi Pengeluaran": "summary_row",
        }
        for name, reason in cases.items():
            with self.subTest(name=name):
                self.assertEqual(clean_expense(name, None, 100, None),
                                 CleanedExpense(None, "excluded", reason))

    def test_unresolved_candidates_keep_their_name_and_reason(self):
        cases = [
            ("STIKER SPONSOR", 0, 0, None, "zero_total_or_quantity"),
            ("Operations", 0, 10, None, "zero_total_or_quantity"),
            ("Lakban", None, None, None, "missing_total"),
            ("Gift", 1, "-", None, "missing_total"),
            ("Biaya tak terduga", None, 100, "contingency", "contingency"),
            ("Lighting", 16, 100, "decoration_alignment", "decoration_alignment"),
        ]
        for name, quantity, total, source_reason, reason in cases:
            with self.subTest(name=name):
                self.assertEqual(clean_expense(name, quantity, total, source_reason),
                                 CleanedExpense(name.lower(), "review", reason))

    def test_costed_pdf_contingency_is_eligible(self):
        item = clean_expense("Biaya tak terduga / contingency", 1, 100, None)
        self.assertEqual(item, CleanedExpense("biaya tak terduga / contingency", "eligible"))

    def test_group_display_label_preserves_acronyms_and_fixes_audited_typo(self):
        self.assertEqual(display_group_label("SDM,  KEAMANAN & PERIZINAN"), "SDM, keamanan & perizinan")
        self.assertEqual(display_group_label("MARCHENDISE"), "Merchandise")
