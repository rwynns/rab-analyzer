from pathlib import Path
import unittest

from rab_analyzer.dataset_xlsx import read_xlsx


DATA = Path(__file__).resolve().parents[1] / "data" / "rab-event"


class ReadXlsxTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bob, cls.bng, cls.bwg = (
            read_xlsx(DATA / f"{name}.xlsx") for name in ("BOB", "BNG", "BWG")
        )

    def test_bob_reads_canonical_sheet_once_and_keeps_review_candidates(self):
        rows = {item.row: item for item in self.bob}
        self.assertEqual({item.sheet for item in self.bob}, {"PROPOSAL GMEET"})
        self.assertEqual({item.origin for item in self.bob}, {"rab-event"})
        self.assertEqual({item.source_path for item in self.bob}, {DATA / "BOB.xlsx"})
        self.assertEqual({item.document_id for item in self.bob}, {"BOB"})
        self.assertEqual(len(self.bob), 49)
        self.assertEqual(
            [(item.name_cell, item.total) for item in self.bob if item.item_name == "Makan Tamu"],
            [("C57", 1_000_000)],
        )
        self.assertFalse({19, 20, 31, 39, 46, 52, 58, 60, 61} & rows.keys())
        self.assertEqual(rows[22].item_name, "STIKER SPONSOR")
        self.assertEqual(rows[22].total, 0)
        self.assertEqual(rows[22].review_reason, "zero_total_or_quantity")
        self.assertEqual((rows[59].name_cell, rows[59].total), ("B59", 5_000_000))
        self.assertEqual(rows[59].review_reason, "contingency")
        self.assertEqual(sum(item.total for item in self.bob), 79_830_000)

    def test_bng_reads_expenses_and_preserves_zero_blank_and_dash(self):
        rows = {item.row: item for item in self.bng}
        self.assertEqual({item.sheet for item in self.bng}, {"RAB"})
        self.assertEqual(len(self.bng), 44)
        self.assertEqual((rows[9].item_name, rows[9].total), ("BDS Lead", 2_500_000))
        self.assertNotIn("Presale", {item.item_name for item in self.bng})
        self.assertFalse({15, 22, 26, 32, 69, 70, 71} & rows.keys())
        self.assertEqual((rows[28].item_name, rows[28].total), ("Bayaran fighter", 0))
        self.assertIsNone(rows[56].total)
        self.assertEqual(rows[61].total, "-")
        self.assertEqual(sum(item.total for item in self.bng if isinstance(item.total, (int, float))), 40_405_000)

    def test_bwg_preserves_groups_names_and_amount_locations_in_merged_blocks(self):
        self.assertEqual(len(self.bwg), 52)
        self.assertEqual({item.sheet for item in self.bwg}, {"Table 1"})
        self.assertEqual(sum(item.total for item in self.bwg), 97_610_000)
        self.assertFalse({96, 115, 126} & {item.row for item in self.bwg})
        items = {item.item_name: item for item in self.bwg}
        for name, row, total in (("Plaster", 91, 160_000), ("Handuk", 92, 50_000)):
            item = items[name]
            self.assertEqual((item.name_cell, item.group_id, item.row, item.total), ("A90", "C", row, total))
        self.assertEqual((items["Medali"].group_id, items["Salary Wasit"].group_id), ("E", "F"))
        self.assertEqual((items["T-Shirt Panitia"].group_id, items["Fotografer"].group_id), ("G", "H"))
        self.assertEqual(items["T-Shirt Panitia"].group_label, items["Fotografer"].group_label)
        mineral = items["Air Mineral 200ml"]
        self.assertEqual((mineral.quantity, mineral.unit, mineral.unit_price), (20, "Dus", 20_000))

    def test_bwg_salary_and_decoration_amounts_match_audit(self):
        salary = [item for item in self.bwg if item.row == 116]
        self.assertEqual(
            [(item.item_name, item.total) for item in salary],
            [("BPJS", 1_680_000), ("Master of Ceremony (MC)", 1_000_000),
             ("Sologuard", 1_500_000), ("Polsek", 500_000)],
        )
        decoration = [item for item in self.bwg if item.group_id == "A"]
        self.assertEqual([item.row for item in decoration], list(range(66, 80)))
        self.assertEqual({item.name_cell for item in decoration}, {"A65"})
        self.assertEqual({item.review_reason for item in decoration}, {"decoration_alignment"})
        self.assertEqual(sum(item.total for item in decoration), 46_500_000)
        self.assertEqual((decoration[6].item_name, decoration[6].quantity), ("Lighting", 16))
        self.assertIsNone(decoration[-1].quantity)
