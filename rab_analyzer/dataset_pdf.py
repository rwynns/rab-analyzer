"""Extract expense detail from the research PDFs and retain source locations."""

from dataclasses import dataclass
from pathlib import Path
import re

import pdfplumber
from pdfplumber.utils.exceptions import PdfminerException


@dataclass(frozen=True)
class PdfExpenseRow:
    document_id: str
    source_path: Path
    origin: str
    page: int
    row: str
    group_id: str
    group_label: str
    item_name: str
    quantity: int
    unit: str
    unit_price: int
    total: int
    review_reason: str | None = None


class PdfExpenseError(ValueError):
    """The PDF could not be read as a complete expense source."""


_GROUP = re.compile(r"(\d+)\.\s+(.+)")
_ITEM = re.compile(r"(\d+)\.(\d+)")
_SUBTOTAL = re.compile(r"SUBTOTAL SEGMEN\s+(\d+)\s+(\S+)")
_GRAND_TOTAL = re.compile(r"GRAND TOTAL\b|TOTAL ESTIMASI ANGGARAN\b")
_RUPIAH = re.compile(r"\bRp\s+([0-9.]+)\s*$")
_INTEGER = re.compile(r"[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+")


def read_pdf(path: str | Path) -> list[PdfExpenseRow]:
    """Read the numbered segments of the audited, text-based PDF layout."""
    path = Path(path)
    page_number = None
    try:
        with pdfplumber.open(path) as document:
            reader = _ExpenseReader(path)
            for page in document.pages:
                page_number = page.page_number
                reader.read_page(page)
    except (OSError, PdfminerException) as error:
        location = f", page {page_number}" if page_number is not None else ""
        raise PdfExpenseError(f"{path.name}{location}: PDF could not be read: {error}") from error
    if reader.group is not None:
        reader.fail("missing subtotal for segment " + reader.group[0])
    if not reader.rows:
        raise PdfExpenseError(f"{path.name}: no expense detail rows found")
    if reader.grand_total is not None:
        total_page, expected = reader.grand_total
        if sum(row.total for row in reader.rows) != expected:
            reader.page_number = total_page
            reader.fail("item costs do not match the printed grand total")
    return reader.rows


class _ExpenseReader:
    def __init__(self, path):
        self.path = path
        self.rows = []
        self.group = None
        self.group_start = 0
        self.group_ids = set()
        self.page_number = None
        self.grand_total = None

    def fail(self, reason):
        raise PdfExpenseError(f"{self.path.name}, page {self.page_number}: {reason}")

    def read_page(self, page):
        self.page_number = page.page_number
        # The simulation watermark is drawn with glyphs several times taller than table text.
        page = page.filter(lambda obj: obj["object_type"] != "char" or obj["size"] < 30)
        lines = page.extract_text_lines(return_chars=False)
        headings = [(line["bottom"], match.groups()) for line in lines
                    if (match := _GROUP.fullmatch(line["text"]))]
        subtotals = [(line["top"], line["text"]) for line in lines
                     if line["text"].startswith("SUBTOTAL SEGMEN")]

        headers = []
        for table in page.find_tables():
            cells = table.extract()[0]
            if (len(cells) == 6 and cells[0] == "NO" and (cells[1] or "").startswith("URAIAN")
                    and cells[2:] == ["VOL", "SATUAN", "HARGA SATUAN (IDR)", "JUMLAH (IDR)"]):
                bounds = table.rows[0].cells
                columns = [cell[0] for cell in bounds] + [bounds[-1][2]]
                headers.append((bounds[0][1], columns))
        headers.sort(key=lambda header: header[0])

        # A header can recur on the following page while its segment is still open.
        for index, (top, columns) in enumerate(headers):
            next_top = headers[index + 1][0] if index + 1 < len(headers) else page.bbox[3]
            segment = next((group for bottom, group in reversed(headings)
                            if 0 <= top - bottom <= 30), None)
            if segment is not None and segment != self.group:
                if self.group is not None:
                    self.fail(f"missing subtotal before segment {segment[0]}")
                if segment[0] in self.group_ids:
                    self.fail(f"duplicate segment {segment[0]}")
                self.group = segment
                self.group_start = len(self.rows)
                self.group_ids.add(segment[0])
            if self.group is None:
                self.fail(f"expense table at y={top:.0f} has no segment heading")
            subtotal = next(((y, line) for y, line in subtotals if top < y < next_top), None)
            # Include the ruled bottom edge of the last detail row.
            bottom = min(subtotal[0] if subtotal else next_top, page.bbox[3])
            self.read_table(page, columns, top, bottom)
            if subtotal:
                self.close_segment(subtotal[1])

        for index, line in enumerate(lines):
            if _GRAND_TOTAL.match(line["text"]):
                amount = _RUPIAH.search(line["text"])
                if not amount and index:
                    amount = _RUPIAH.fullmatch(lines[index - 1]["text"])
                if amount:
                    self.grand_total = (self.page_number, self.integer(amount[1], "grand total"))

    def read_table(self, page, columns, top, bottom):
        region = page.crop((columns[0] - 1, top - 1, columns[-1] + 1, bottom))
        # The event PDFs draw cell borders as separate shapes. Keep the header's
        # column boundaries while using the visible horizontal rules for row heights.
        tables = region.extract_tables({
            "vertical_strategy": "explicit",
            "explicit_vertical_lines": columns,
            "snap_y_tolerance": 1,
            "intersection_x_tolerance": 1,
            "intersection_y_tolerance": 1,
        })
        for table in tables:
            for cells in table:
                number = _ITEM.fullmatch(cells[0] or "")
                if not number:
                    continue
                group_id, label = self.group
                expected = len(self.rows) - self.group_start + 1
                if number.groups() != (group_id, str(expected)):
                    self.fail(f"item {number[0]} appears where {group_id}.{expected} was expected")
                if len(cells) != 6 or any(not cell for cell in cells):
                    self.fail(f"item {number[0]} has missing or misaligned columns")
                _, name, quantity, unit, price, total = (" ".join(cell.split()) for cell in cells)
                self.rows.append(PdfExpenseRow(
                    self.path.stem, self.path, self.path.parent.name, self.page_number,
                    number[0], group_id, label, name, self.integer(quantity, number[0]),
                    unit, self.integer(price, number[0]), self.integer(total, number[0]),
                ))

    def close_segment(self, line):
        group_id = self.group[0]
        subtotal = _SUBTOTAL.fullmatch(line)
        if not subtotal or subtotal[1] != group_id:
            self.fail(f"unexpected subtotal for segment {group_id}: {line}")
        rows = self.rows[self.group_start:]
        if not rows:
            self.fail(f"segment {group_id} has no expense detail rows")
        if sum(row.total for row in rows) != self.integer(subtotal[2], f"segment {group_id}"):
            self.fail(f"item costs do not match the printed subtotal for segment {group_id}")
        self.group = None

    def integer(self, value, location):
        if not _INTEGER.fullmatch(value):
            self.fail(f"invalid numeric cell at {location}: {value!r}")
        return int(value.replace(".", ""))
