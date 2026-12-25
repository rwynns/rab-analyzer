from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from rab_analyzer import create_app
from rab_analyzer.transactions import Transaction


class DataWebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = Path(cls.enterClassContext(TemporaryDirectory()))
        app = create_app({"DATABASE": directory / "prepared.sqlite3", "TESTING": True})
        result = app.test_cli_runner().invoke(args=["prepare-dataset"])
        if result.exit_code != 0:
            raise AssertionError(result.output)
        cls.client = app.test_client()
        cls.empty_client = create_app({
            "DATABASE": directory / "empty.sqlite3", "TESTING": True,
        }).test_client()

    def page(self, **params):
        response = self.client.get("/", query_string=params)
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    def test_empty_database_displays_import_instructions(self):
        for view in ("dataset", "preprocessing", "transaksi"):
            with self.subTest(view=view):
                response = self.empty_client.get("/", query_string={"view": view})
                self.assertEqual(response.status_code, 200)
                self.assertIn("Dataset belum disiapkan", response.text)
                self.assertIn("prepare-dataset", response.text)
                self.assertNotIn("id=\"add-document\"", response.text)

    def test_dataset_lists_real_documents_and_source_rows(self):
        page = self.page(doc="BOB")
        self.assertEqual(page.count("data-document="), 14)
        self.assertIn("Battle of Bengawan (BOB)", page)
        self.assertIn("79.830.000", page)
        self.assertIn("STIKER SPONSOR", page)
        self.assertIn("PROPOSAL GMEET · baris 22 (C22)", page)
        self.assertIn("Lihat preprocessing", page)

    def test_preprocessing_preserves_names_and_review_reasons(self):
        page = self.page(view="preprocessing", doc="BOB")
        preprocessing = page.split('id="preprocessing"', 1)[1].split('id="transaksi"', 1)[0]
        self.assertIn("T-Shirt panitia", preprocessing)
        self.assertIn("t-shirt panitia", preprocessing)
        self.assertIn("Perlu ditinjau", preprocessing)
        self.assertIn("Kuantitas atau total biaya nol", preprocessing)
        self.assertIn("Lihat transaksi", preprocessing)

    def test_transactions_include_both_origins_and_link_to_group_detail(self):
        page = self.page()
        self.assertIn("51 transaksi", page)
        self.assertIn("28 transaksi", page)
        self.assertNotIn('data-screen="sintetis"', page)
        self.assertNotIn('data-screen="pengaturan"', page)

        page = self.page(view="transaksi", doc="RAB_01_FunRun_2026")
        transactions = page.split('id="transaksi"', 1)[1]
        self.assertIn("5 transaksi", transactions)
        self.assertIn("tim medis &amp; ambulans", transactions)
        self.assertIn("group=5", transactions)
        self.assertNotIn("Transaksi RAB Asli", transactions)

        page = self.page(view="preprocessing", doc="RAB_01_FunRun_2026", group="5")
        preprocessing = page.split('id="preprocessing"', 1)[1].split('id="transaksi"', 1)[0]
        self.assertIn("5 baris · Kelompok 5", preprocessing)
        self.assertIn("Hlm. 2 · item 5.2", preprocessing)
        self.assertNotIn("Air mineral rute", preprocessing)

    def test_analysis_recalculates_with_thresholds_and_renders_directed_rules(self):
        baskets = [("A", "B"), ("A", "B"), ("A",), ("C",)]
        transactions = [
            Transaction("BOB", "rab-event/BOB.xlsx", "rab-event", str(i), "Test", basket)
            for i, basket in enumerate(baskets)
        ]
        with patch("rab_analyzer.data_views.build_transactions", return_value=transactions):
            page = self.page(view="asosiasi", support=50, confidence=60)
            self.assertIn('4 transaksi · <span id="rule-count" aria-live="polite">2 aturan</span>', page)
            self.assertIn('id="rule-search" type="search"', page)
            self.assertIn('<th scope="col">→</th>', page)
            self.assertIn("66,67%", page)
            self.assertIn(">1,33<", page)
            page = self.page(view="asosiasi", support=50, confidence=70)
            self.assertIn('4 transaksi · <span id="rule-count" aria-live="polite">1 aturan</span>', page)
            self.assertNotIn("66,67%", page)
            page = self.page(view="asosiasi", support=51, confidence=60)
            self.assertIn("Tidak ada aturan yang memenuhi ambang ini.", page)
            self.assertNotIn('id="rule-search"', page)

    def test_comparison_and_scenario_switch_use_imported_data(self):
        page = self.page(view="perbandingan")
        self.assertIn("<td>51</td><td>28</td>", page)
        self.assertIn("<td>2</td><td>38</td>", page)
        self.assertIn("<td>0</td><td>65</td>", page)
        self.assertIn("Perbandingan RAB Asli dan RAB Sintetis", page)
        self.assertIn("Support dihitung dari jumlah transaksi masing-masing skenario.", page)
        self.assertIn("Lolos hanya di RAB Sintetis", page)
        self.assertIn("Lolos hanya di RAB Asli", page)
        self.assertNotIn("Data gabungan", page)
        page = self.page(view="fp-growth", scenario="rab-simulasi", support=5)
        self.assertIn("28 transaksi · 38 itemset", page)

    def test_analysis_handles_invalid_input_and_unprepared_dataset(self):
        invalid = (
            ({"support": 0}, "Minimum support harus"),
            ({"support": 101}, "Minimum support harus"),
            ({"support": "nan"}, "Minimum support harus"),
            ({"confidence": -1}, "Minimum confidence harus"),
            ({"confidence": "abc"}, "Minimum confidence harus"),
            ({"scenario": "gabungan"}, "Pilih skenario RAB Asli atau RAB Sintetis."),
        )
        for params, message in invalid:
            with self.subTest(params=params):
                response = self.client.get("/", query_string={"view": "asosiasi", **params})
                self.assertEqual(response.status_code, 400)
                self.assertIn(message, response.text)
        response = self.empty_client.get("/", query_string={"view": "perbandingan"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("Dataset belum disiapkan", response.text)
        self.assertNotIn("Ringkasan skenario", response.text)
