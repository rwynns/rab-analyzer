"""Extract expense candidates from the three audited research workbooks."""

from dataclasses import dataclass
from pathlib import Path
import re

from openpyxl import load_workbook


CellValue = int | float | str | None


@dataclass(frozen=True)
class ExpenseRow:
    document_id: str
    source_path: Path
    origin: str
    sheet: str
    row: int
    name_cell: str
    group_id: str
    group_label: str
    item_name: str
    quantity: CellValue
    unit: str | None
    unit_price: CellValue
    total: CellValue
    review_reason: str | None


def read_xlsx(path: str | Path) -> list[ExpenseRow]:
    """Read the canonical expense blocks for BOB, BNG, or BWG."""
    path = Path(path)
    document_id = path.stem.upper()
    layouts = {
        "BOB": ("PROPOSAL GMEET", _read_bob),
        "BNG": ("RAB", _read_bng),
        "BWG": ("Table 1", _read_bwg),
    }
    if document_id not in layouts:
        raise ValueError(f"Unsupported RAB workbook: {path.name}")
    sheet_name, extract = layouts[document_id]
    with path.open("rb") as stream:
        workbook = load_workbook(stream, data_only=True, keep_links=False)
    return [
        ExpenseRow(document_id, path, "rab-event", sheet_name, *row)
        for row in extract(workbook[sheet_name])
    ]


def _candidate(
    row, name_cell, group_id, label, name, quantity, unit, unit_price, total,
    review_reason=None,
):
    if review_reason is None:
        if total is None or total == "-":
            review_reason = "missing_total"
        elif total == 0 or quantity == 0:
            review_reason = "zero_total_or_quantity"
    return (
        row, name_cell, group_id, label, name, quantity, unit, unit_price, total,
        review_reason,
    )


def _read_bob(sheet):
    for first, last in ((4, 18), (21, 30), (32, 38), (40, 45), (47, 51), (53, 57)):
        label = sheet[f"B{first}"].value
        for row in range(first, last + 1):
            name_cell = f"C{row}"
            yield _candidate(
                row, name_cell, f"B{first}", label, sheet[name_cell].value,
                *(sheet[f"{column}{row}"].value for column in "EFGH"),
            )
    label = sheet["B59"].value
    yield _candidate(
        59, "B59", "B59", label, label, None, None, sheet["G59"].value,
        sheet["H59"].value, "contingency",
    )


def _read_bng(sheet):
    # Fighter Fee is supporting evidence. Its inclusion and mapping are pending.
    for header, last in (
        (6, 14), (16, 21), (23, 25), (27, 31), (33, 37),
        (39, 45), (47, 52), (54, 57), (59, 63), (65, 68),
    ):
        label = sheet[f"B{header}"].value
        for row in range(header + 1, last + 1):
            name, quantity, unit_price, total = (
                sheet[f"{column}{row}"].value for column in "BCDE"
            )
            yield _candidate(
                row, f"B{row}", f"B{header}", label, name, quantity, None,
                unit_price, total,
            )


def _split_unit_price(text, price=None):
    if isinstance(text, str) and price is None:
        match = re.fullmatch(r"(\D+?)\s+([\d.]+)", text)
        if match:
            return match[1], int(match[2].replace(".", ""))
    return text, price


def _read_bwg(sheet):
    decoration_names = (
        "Sewa Venue", "Welcome Gate", "Photoboth", "Billboard", "Transport",
        "persewaan Riging (12m x 12m x 8m)", "Lighting", "Parled", "Beam",
        "Genset 60 Kva", "Sound System", "Tenda Lipat (3x3)",
        "Tenda Sarnavil (5x5)", "Tenda Tamu VIP",
    )
    _, group_heading, source_names = sheet["A65"].value.splitlines()
    if source_names.split() != " ".join(decoration_names).split():
        raise ValueError("BWG decoration item list differs from the audited A65 layout")
    _, decoration_label = group_heading.split(maxsplit=1)
    # The source stores only thirteen quantities for the fourteen named items.
    quantities = [int(value) for value in sheet["O65"].value.splitlines()[1:]]
    for row, quantity in enumerate(quantities, start=66):
        if quantity * sheet[f"R{row}"].value != sheet[f"V{row}"].value:
            raise ValueError(f"BWG decoration quantity does not reconcile at row {row}")
    quantities.extend([None] * (len(decoration_names) - len(quantities)))
    for row, (name, quantity) in enumerate(zip(decoration_names, quantities, strict=True), start=66):
        yield _candidate(
            row, "A65", "A", decoration_label, name, quantity,
            sheet[f"A{row}"].value.splitlines()[-1], sheet[f"R{row}"].value,
            sheet[f"V{row}"].value, "decoration_alignment",
        )

    for header, first, last in (
        (80, 81, 85), (86, 87, 89), (97, 98, 102), (103, 103, 111),
        (112, 112, 113), (117, 118, 120), (121, 122, 124),
    ):
        group_id = sheet[f"A{header}"].value
        label = sheet[f"C{header}"].value.splitlines()[0]
        for row in range(first, last + 1):
            name_cell = f"C{row}"
            name = sheet[name_cell].value.splitlines()[-1]
            unit, price = _split_unit_price(sheet[f"O{row}"].value, sheet[f"R{row}"].value)
            yield _candidate(
                row, name_cell, group_id, label, name, sheet[f"L{row}"].value,
                unit, price, sheet[f"V{row}"].value,
            )
        if group_id == "C":
            for row, name in zip((91, 92), sheet["A90"].value.splitlines(), strict=True):
                yield _candidate(
                    row, "A90", group_id, label, name,
                    *(sheet[f"{column}{row}"].value for column in "AORV"),
                )
        if group_id == "F":
            yield from _read_bwg_salary_details(sheet, label)

    label = sheet["C125"].value
    yield _candidate(
        125, "C125", "I", label, label, None, None, None, sheet["V125"].value,
        "contingency",
    )


def _read_bwg_salary_details(sheet, label):
    name, quantity = sheet["A114"].value.rsplit(maxsplit=1)
    unit, price = _split_unit_price(sheet["O114"].value)
    yield _candidate(
        114, "A114", "F", label, name, int(quantity), unit, price, sheet["V114"].value,
    )
    names = sheet["A116"].value.replace("(MC) Sologuard", "(MC)\nSologuard").splitlines()
    details = sheet["O116"].value.splitlines()
    totals = sheet["W116"].value.splitlines()
    for name, detail, total in zip(names, details, totals, strict=True):
        quantity, terms = detail.split(maxsplit=1)
        unit, price = _split_unit_price(terms)
        if price is None:
            price = int(terms.replace(".", ""))
            unit = None
        yield _candidate(
            116, "A116", "F", label, name, int(quantity), unit, price,
            int(total.replace(".", "")),
        )
