from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rab_analyzer.dataset_pdf import PdfExpenseError, read_pdf


DATA = Path(__file__).resolve().parents[1] / "data"

# Each case records the manually audited count, printed total and a detail cell.
AUDITED = {
    "RAB Amateur & Exhibition Boxing Fight": (19, 65_250_000, 1, "3.2", "Headguard Protector Merah/Biru (Pelindung Kepala Amatir)", 2_000_000),
    "RAB Conference & Hackathon 2026": (22, 430_950_000, 2, "4.2", "Goodie Bag, T-Shirt Event, Lanyard & Name Tag Peserta", 37_500_000),
    "RAB Event Boxing WFN #1": (23, 60_000_000, 2, "6.2", "Air Mineral & Buah/Pisang Fighter", 900_000),
    "RAB Kejuaraan Tinju Amatir Pelajar Semarang (2 Hari - Under 100 Juta)": (
        17, 90_600_000, 1, "1.3", "Sarung Tinju Tanding Amatir Approved (6 Pasang) & Headguard (4 Set)", 5_500_000,
    ),
    "RAB Kejuaraan Tinju Amatir SMA SMK Kota Madiun 2026": (
        21, 138_450_000, 2, "5.2", "Konsumsi Wasit, Perangkat & Medis (30 Pax x 3 Hari x 2 Kali Makan)", 4_500_000,
    ),
    "RAB Professional Boxing Championship": (
        19, 233_600_000, 1, "1.2", "Sewa Hall Indoor Arena & Air Conditioner Central (2 Hari Setup & Event)", 25_000_000,
    ),
    "RAB_01_FunRun_2026": (20, 80_350_000, 1, "2.2", "Air mineral rute & finish", 3_150_000),
    "RAB_02_Charity_Ride_2026": (18, 71_900_000, 1, "1.2", "Marshal, rambu & marka rute", 3_000_000),
    "RAB_03_Turnamen_Futsal_2026": (18, 55_500_000, 1, "1.3", "Bola pertandingan resmi", 4_200_000),
    "RAB_04_Open_Badminton_2026": (14, 70_500_000, 1, "2.1", "Shuttlecock turnamen (isi 12)", 16_000_000),
    "RAB_05_Liga_Basket_3x3_2026": (20, 71_080_000, 1, "4.3", "Bola resmi 3x3", 2_400_000),
}


class ReadPdfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths = {path.stem: path for path in DATA.rglob("*.pdf")}
        cls.documents = {name: read_pdf(path) for name, path in paths.items()}

    def test_every_pdf_matches_the_audit(self):
        self.assertEqual(self.documents.keys(), AUDITED.keys())
        for name, (count, total, page, row, item_name, amount) in AUDITED.items():
            with self.subTest(document=name):
                rows = self.documents[name]
                self.assertEqual(len(rows), count)
                self.assertEqual(sum(item.total for item in rows), total)
                items = {(item.page, item.row): item for item in rows}
                self.assertEqual(len(items), count)
                item = items[page, row]
                self.assertEqual((item.item_name, item.total), (item_name, amount))
                self.assertEqual(item.document_id, name)
                self.assertEqual(item.source_path.stem, name)
                self.assertEqual(item.group_id, row.split(".")[0])

    def test_origins_groups_and_pages_exclude_recaps(self):
        rows = [row for document in self.documents.values() for row in document]
        self.assertEqual(Counter(row.origin for row in rows), {"rab-event": 121, "rab-simulasi": 90})
        self.assertEqual(len({(row.document_id, row.group_id) for row in rows}), 59)
        for name in ("RAB_02_Charity_Ride_2026", "RAB_04_Open_Badminton_2026"):
            self.assertEqual({row.page for row in self.documents[name]}, {1})

    def test_cost_columns_and_category_are_preserved(self):
        fun_run = {row.row: row for row in self.documents["RAB_01_FunRun_2026"]}
        self.assertEqual((fun_run["2.2"].quantity, fun_run["2.2"].unit, fun_run["2.2"].unit_price),
                         (900, "Botol", 3_500))
        self.assertEqual((fun_run["5.2"].page, fun_run["5.2"].group_label),
                         (2, "SDM, KEAMANAN & PERIZINAN"))
        basket = {row.row: row for row in self.documents["RAB_05_Liga_Basket_3x3_2026"]}
        self.assertEqual(basket["4.3"].group_label, "HADIAH & MERCHANDISE")

    def test_unreadable_pdf_reports_filename(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "unreadable.pdf"
            path.write_bytes(b"broken PDF")
            with self.assertRaisesRegex(PdfExpenseError, r"unreadable\.pdf: PDF could not be read"):
                read_pdf(path)

    def test_pdf_with_no_expense_rows_reports_filename(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "empty.pdf"
            _write_pdf(path, [""])
            with self.assertRaisesRegex(PdfExpenseError, r"empty\.pdf: no expense detail rows found"):
                read_pdf(path)

    def test_repeated_header_on_next_page_keeps_the_open_segment(self):
        first = _table("1.1", "First expense", "1. SEWA")
        second = _table("1.2", "Second expense") + _text(40, 616, "SUBTOTAL SEGMEN 1 2.000")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "split.pdf"
            _write_pdf(path, [first, second])
            rows = read_pdf(path)
        self.assertEqual([(item.page, item.row, item.group_label) for item in rows],
                         [(1, "1.1", "SEWA"), (2, "1.2", "SEWA")])

    def test_misaligned_cost_reports_page_and_item(self):
        page = _table("1.1", "First expense", "1. SEWA", "invalid")
        page += _text(40, 616, "SUBTOTAL SEGMEN 1 1.000")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "misaligned.pdf"
            _write_pdf(path, [page])
            with self.assertRaisesRegex(PdfExpenseError, r"misaligned\.pdf, page 1: invalid numeric cell at 1\.1"):
                read_pdf(path)


def _text(x, y, value):
    value = value.replace("(", r"\(").replace(")", r"\)")
    return f"BT /F1 8 Tf {x} {y} Td ({value}) Tj ET\n"


def _table(number, item, heading="", price="1.000"):
    columns = (40, 70, 255, 300, 350, 455, 555)
    header = ("NO", "URAIAN KEBUTUHAN", "VOL", "SATUAN", "HARGA SATUAN (IDR)", "JUMLAH (IDR)")
    values = (number, item, "1", "Paket", price, "1.000")
    return (
        _text(40, 695, heading)
        + "".join(f"{x} 640 m {x} 680 l S\n" for x in columns)
        + "".join(f"40 {y} m 555 {y} l S\n" for y in (640, 660, 680))
        + "".join(_text(x + 3, 666, value) for x, value in zip(columns, header))
        + "".join(_text(x + 3, 646, value) for x, value in zip(columns, values))
    )


def _write_pdf(path, pages):
    # Minimal text PDF fixture with vector grid lines and no additional dependencies.
    kids = " ".join(f"{4 + index * 2} 0 R" for index in range(len(pages)))
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    for index, contents in enumerate(pages):
        objects.extend((
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {5 + index * 2} 0 R >>",
            f"<< /Length {len(contents)} >>\nstream\n{contents}\nendstream",
        ))
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n{obj}\nendobj\n".encode("ascii"))
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))
    path.write_bytes(pdf)
