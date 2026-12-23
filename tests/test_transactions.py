from contextlib import closing
from pathlib import Path
import sqlite3
import unittest

from rab_analyzer.transactions import Transaction, build_transactions


SCHEMA = Path(__file__).resolve().parents[1] / "rab_analyzer" / "schema.sql"


class BuildTransactionsTests(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(SCHEMA.read_text(encoding="utf-8"))

    def add_group(self, document_id, origin, group_id, label):
        self.db.execute(
            "INSERT OR IGNORE INTO source_documents VALUES (?, ?, ?)",
            (document_id, f"{origin}/{document_id}.pdf", origin),
        )
        self.db.execute(
            "INSERT INTO expense_groups VALUES (?, ?, ?)", (document_id, group_id, label),
        )
        self.db.execute(
            "INSERT INTO preprocessed_groups VALUES (?, ?, ?)", (document_id, group_id, label),
        )

    def add_item(self, document_id, group_id, row, page, item, status="eligible"):
        self.db.execute(
            """
            INSERT INTO expense_rows (document_id, row_order, group_id, item_name, page, item_number)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (document_id, row, group_id, item, page, f"{group_id}.{row}"),
        )
        normalized = None if status == "excluded" else item
        reason = {"eligible": None, "review": "missing_total", "excluded": "summary_row"}[status]
        self.db.execute(
            "INSERT INTO preprocessed_rows VALUES (?, ?, ?, ?, ?)",
            (document_id, row, normalized, status, reason),
        )

    def test_deduplicates_items_across_pages_in_the_same_group(self):
        self.add_group("Run", "rab-simulasi", "1", "Konsumsi")
        self.add_item("Run", "1", 1, 1, "air mineral")
        self.add_item("Run", "1", 2, 2, "air mineral")
        self.add_item("Run", "1", 3, 2, "makan siang")
        self.assertEqual(build_transactions(self.db), [
            Transaction("Run", "rab-simulasi/Run.pdf", "rab-simulasi", "1", "Konsumsi",
                        ("air mineral", "makan siang")),
        ])

    def test_preserves_distinct_groups_that_share_a_label_and_item(self):
        self.add_group("Boxing", "rab-event", "1", "Konsumsi")
        self.add_group("Boxing", "rab-event", "2", "Konsumsi")
        self.add_group("Run", "rab-simulasi", "1", "Konsumsi")
        self.add_item("Boxing", "1", 1, 1, "air mineral")
        self.add_item("Boxing", "2", 2, 1, "air mineral")
        self.add_item("Run", "1", 1, 1, "air mineral")
        transactions = build_transactions(self.db)
        self.assertEqual([(row.document_id, row.group_id) for row in transactions],
                         [("Boxing", "1"), ("Boxing", "2"), ("Run", "1")])
        self.assertEqual([row.items for row in transactions], [("air mineral",)] * 3)

    def test_uses_only_eligible_items_and_omits_empty_groups(self):
        self.assertEqual(build_transactions(self.db), [])
        self.add_group("Boxing", "rab-event", "1", "Konsumsi")
        self.add_group("Boxing", "rab-event", "2", "Operasional")
        self.add_item("Boxing", "1", 1, 1, "air mineral")
        self.add_item("Boxing", "1", 2, 1, "makan siang", status="review")
        self.add_item("Boxing", "1", 3, 1, "subtotal", status="excluded")
        self.add_item("Boxing", "2", 4, 1, "konsumsi panitia", status="review")
        self.assertEqual([(tx.group_id, tx.items) for tx in build_transactions(self.db)],
                         [("1", ("air mineral",))])
