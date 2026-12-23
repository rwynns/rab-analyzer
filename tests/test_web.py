from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rab_analyzer import create_app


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
        transactions = page.split('id="transaksi"', 1)[1].split('id="fp-growth"', 1)[0]
        self.assertIn("5 transaksi", transactions)
        self.assertIn("tim medis &amp; ambulans", transactions)
        self.assertIn("group=5", transactions)
        self.assertNotIn("Transaksi RAB Asli", transactions)

        page = self.page(view="preprocessing", doc="RAB_01_FunRun_2026", group="5")
        preprocessing = page.split('id="preprocessing"', 1)[1].split('id="transaksi"', 1)[0]
        self.assertIn("5 baris · Kelompok 5", preprocessing)
        self.assertIn("Hlm. 2 · item 5.2", preprocessing)
        self.assertNotIn("Air mineral rute", preprocessing)
