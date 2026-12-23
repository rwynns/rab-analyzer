from collections import Counter
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from rab_analyzer import create_app
from rab_analyzer.dataset_pdf import PdfExpenseError, read_pdf
from rab_analyzer.mining import compare_scenarios
from rab_analyzer.transactions import build_transactions


class PrepareDatasetTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.database = Path(directory) / "test.sqlite3"
        self.runner = create_app({"DATABASE": self.database}).test_cli_runner()

    def run_import(self):
        return self.runner.invoke(args=["prepare-dataset"])

    def snapshot(self):
        with closing(sqlite3.connect(self.database)) as connection:
            return tuple(connection.iterdump())

    def test_import_is_repeatable_and_preserves_source_references(self):
        result = self.run_import()
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn("rab-event/BOB.xlsx: 49", result.output)
        self.assertIn("rab-simulasi/RAB_01_FunRun_2026.pdf: 20", result.output)
        self.assertIn("Imported 14 documents, 85 groups, 356 expense rows.", result.output)
        before = self.snapshot()

        result = self.run_import()
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(self.snapshot(), before)

        with closing(sqlite3.connect(self.database)) as connection:
            origins = connection.execute(
                """
                SELECT d.origin, COUNT(DISTINCT d.document_id), COUNT(*)
                FROM source_documents AS d JOIN expense_rows AS r USING (document_id)
                GROUP BY d.origin
                """
            ).fetchall()
            self.assertEqual(origins, [("rab-event", 9, 266), ("rab-simulasi", 5, 90)])
            self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])
            amounts = connection.execute(
                """
                SELECT sheet, sheet_row, name_cell, total FROM expense_rows
                WHERE document_id = 'BNG' AND sheet_row IN (28, 56, 61)
                ORDER BY sheet_row
                """
            ).fetchall()
            self.assertEqual(amounts, [("RAB", 28, "B28", 0), ("RAB", 56, "B56", None),
                                       ("RAB", 61, "B61", "-")])
            shared_source_row = connection.execute(
                """
                SELECT item_name FROM expense_rows
                WHERE document_id = 'BWG' AND sheet_row = 116 ORDER BY row_order
                """
            ).fetchall()
            self.assertEqual(shared_source_row, [
                ("BPJS",), ("Master of Ceremony (MC)",), ("Sologuard",), ("Polsek",),
            ])
            pdf_location = connection.execute(
                """
                SELECT d.source_path, r.page, r.item_number, g.group_label, r.item_name
                FROM expense_rows AS r
                JOIN source_documents AS d USING (document_id)
                JOIN expense_groups AS g USING (document_id, group_id)
                WHERE r.document_id = 'RAB_01_FunRun_2026' AND r.item_number = '5.2'
                """
            ).fetchone()
            self.assertEqual(pdf_location, (
                "rab-simulasi/RAB_01_FunRun_2026.pdf", 2, "5.2",
                "SDM, KEAMANAN & PERIZINAN", "Tim medis & ambulans",
            ))
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM preprocessed_groups").fetchone(), (85,))
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM preprocessed_rows").fetchone(), (356,))
            candidates = connection.execute(
                """
                SELECT r.document_id, r.sheet_row, r.item_name, p.normalized_name, p.status, p.reason
                FROM expense_rows AS r JOIN preprocessed_rows AS p USING (document_id, row_order)
                WHERE (r.document_id = 'BOB' AND r.sheet_row IN (22, 36, 59))
                   OR (r.document_id = 'BWG' AND r.sheet_row IN (98, 99, 118))
                ORDER BY r.document_id, r.sheet_row
                """
            ).fetchall()
            self.assertEqual(candidates, [
                ("BOB", 22, "STIKER SPONSOR", "stiker sponsor", "review", "zero_total_or_quantity"),
                ("BOB", 36, "T-Shirt panitia", "t-shirt panitia", "eligible", None),
                ("BOB", 59, "BIAYA TAK TERDUGA", "biaya tak terduga", "review", "contingency"),
                ("BWG", 98, "Air Mineral 200ml", "air mineral 200ml", "eligible", None),
                ("BWG", 99, "Air Mineral 600ml", "air mineral 600ml", "eligible", None),
                ("BWG", 118, "T-Shirt Panitia", "t-shirt panitia", "eligible", None),
            ])
            group_labels = connection.execute(
                """
                SELECT g.group_id, g.group_label, p.display_label FROM expense_groups AS g
                JOIN preprocessed_groups AS p USING (document_id, group_id)
                WHERE g.document_id = 'BWG' AND g.group_id IN ('G', 'H') ORDER BY g.group_id
                """
            ).fetchall()
            self.assertEqual(group_labels, [("G", "MARCHENDISE", "Merchandise"),
                                            ("H", "MARCHENDISE", "Merchandise")])

            transactions = build_transactions(connection)
            self.assertEqual(Counter(tx.origin for tx in transactions),
                             {"rab-event": 51, "rab-simulasi": 28})
            comparison = compare_scenarios(transactions, min_support=0.05, min_confidence=0.6)
            self.assertEqual(len(comparison.original.source_paths), 9)
            self.assertEqual(len(comparison.synthetic.source_paths), 5)
            self.assertEqual(comparison.original.analysis.transaction_count, 51)
            self.assertEqual(comparison.synthetic.analysis.transaction_count, 28)
            self.assertEqual(Counter(rule.status for rule in comparison.rules), {"appeared": 65})
            bwg = {tx.group_id: tx for tx in transactions if tx.document_id == "BWG"}
            self.assertEqual(bwg["C"].items, ("glove", "handuk", "headguard", "plaster", "shinguard"))
            self.assertEqual(bwg["D"].items,
                             ("air mineral 200ml", "air mineral 600ml", "makan h-1", "makan hari-h", "makan tamu"))
            sources = connection.execute(
                """
                SELECT r.group_id, p.normalized_name, r.name_cell, r.sheet_row
                FROM expense_rows AS r JOIN preprocessed_rows AS p USING (document_id, row_order)
                WHERE r.document_id = 'BWG' AND r.group_id IN ('C', 'D')
                ORDER BY r.sheet_row
                """
            ).fetchall()
            self.assertEqual(sources, [
                ("C", "glove", "C87", 87), ("C", "headguard", "C88", 88),
                ("C", "shinguard", "C89", 89), ("C", "plaster", "A90", 91),
                ("C", "handuk", "A90", 92), ("D", "air mineral 200ml", "C98", 98),
                ("D", "air mineral 600ml", "C99", 99), ("D", "makan h-1", "C100", 100),
                ("D", "makan hari-h", "C101", 101), ("D", "makan tamu", "C102", 102),
            ])

    def test_failed_source_keeps_the_last_valid_dataset(self):
        first = self.run_import()
        self.assertEqual(first.exit_code, 0, first.output)
        before = self.snapshot()

        def read_with_failure(path):
            if path.name == "RAB_05_Liga_Basket_3x3_2026.pdf":
                raise PdfExpenseError("page 2: invalid numeric cell")
            return read_pdf(path)

        with patch("rab_analyzer.dataset.read_pdf", side_effect=read_with_failure):
            result = self.run_import()
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn(
            "rab-simulasi/RAB_05_Liga_Basket_3x3_2026.pdf: page 2: invalid numeric cell",
            result.output,
        )
        self.assertEqual(self.snapshot(), before)

    def test_failure_during_sqlite_write_rolls_back_the_replacement(self):
        first = self.run_import()
        self.assertEqual(first.exit_code, 0, first.output)
        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.execute(
                """
                CREATE TRIGGER fail_test_insert BEFORE INSERT ON preprocessed_rows
                WHEN NEW.document_id = 'BWG'
                BEGIN
                    SELECT RAISE(ABORT, 'test write failure');
                END
                """
            )
        before = self.snapshot()

        result = self.run_import()
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("SQLite import failed: test write failure", result.output)
        self.assertEqual(self.snapshot(), before)
