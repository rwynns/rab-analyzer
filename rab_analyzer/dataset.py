"""Prepare the local research dataset from the audited source inventory."""

from pathlib import Path
import sqlite3

import click
from flask import current_app
from flask.cli import with_appcontext

from .dataset_pdf import read_pdf
from .dataset_xlsx import ExpenseRow, read_xlsx
from .db import get_db
from .preprocessing import clean_expense, display_group_label


_INVENTORY = {
    "rab-event": (
        "BNG.xlsx",
        "BOB.xlsx",
        "BWG.xlsx",
        "RAB Amateur & Exhibition Boxing Fight.pdf",
        "RAB Conference & Hackathon 2026.pdf",
        "RAB Event Boxing WFN #1.pdf",
        "RAB Kejuaraan Tinju Amatir Pelajar Semarang (2 Hari - Under 100 Juta).pdf",
        "RAB Kejuaraan Tinju Amatir SMA SMK Kota Madiun 2026.pdf",
        "RAB Professional Boxing Championship.pdf",
    ),
    "rab-simulasi": (
        "RAB_01_FunRun_2026.pdf",
        "RAB_02_Charity_Ride_2026.pdf",
        "RAB_03_Turnamen_Futsal_2026.pdf",
        "RAB_04_Open_Badminton_2026.pdf",
        "RAB_05_Liga_Basket_3x3_2026.pdf",
    ),
}


def _read_source(path):
    reader = read_xlsx if path.suffix == ".xlsx" else read_pdf
    rows = reader(path)
    if not rows:
        raise ValueError("no expense detail rows found")

    groups = {}
    values = []
    cleaned = []
    for order, row in enumerate(rows, start=1):
        if (row.document_id != path.stem or row.origin != path.parent.name
                or row.source_path != path):
            raise ValueError(f"inconsistent document reference at extracted row {order}")
        if not all(isinstance(value, str) and value.strip()
                   for value in (row.group_id, row.group_label)):
            raise ValueError(f"missing group at extracted row {order}")
        if groups.setdefault(row.group_id, row.group_label) != row.group_label:
            raise ValueError(f"conflicting labels for group {row.group_id}")

        if isinstance(row, ExpenseRow):
            location = (row.sheet, row.row, row.name_cell, None, None)
        else:
            location = (None, None, None, row.page, row.row)
        name = row.item_name if row.item_name is not None else ""
        values.append((
            row.document_id, order, row.group_id, name, row.quantity,
            row.unit, row.unit_price, row.total, *location, row.review_reason,
        ))
        result = clean_expense(name, row.quantity, row.total, row.review_reason)
        cleaned.append((row.document_id, order, result.normalized_name, result.status, result.reason))
    return groups, values, cleaned


def _replace_dataset(connection, documents, groups, rows, cleaned):
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with connection:
        # Start the transaction inside the script so the rebuild and schema share one commit.
        connection.executescript("BEGIN IMMEDIATE;\n" + schema)
        connection.execute("DELETE FROM source_documents")
        connection.executemany(
            "INSERT INTO source_documents (document_id, source_path, origin) VALUES (?, ?, ?)",
            documents,
        )
        connection.executemany(
            "INSERT INTO expense_groups (document_id, group_id, group_label) VALUES (?, ?, ?)",
            groups,
        )
        connection.executemany(
            """
            INSERT INTO expense_rows (
                document_id, row_order, group_id, item_name, quantity, unit, unit_price,
                total, sheet, sheet_row, name_cell, page, item_number, review_reason
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        connection.executemany(
            "INSERT INTO preprocessed_groups (document_id, group_id, display_label) VALUES (?, ?, ?)",
            ((document_id, key, display_group_label(label)) for document_id, key, label in groups),
        )
        connection.executemany(
            """
            INSERT INTO preprocessed_rows (document_id, row_order, normalized_name, status, reason)
            VALUES (?, ?, ?, ?, ?)
            """,
            cleaned,
        )


@click.command("prepare-dataset")
@with_appcontext
def prepare_dataset():
    """Import the audited Excel and PDF sources into SQLite."""
    root = Path(current_app.config["DATASET_ROOT"])
    documents = []
    groups = []
    rows = []
    cleaned = []
    counts = []
    errors = []
    for origin, filenames in _INVENTORY.items():
        for filename in filenames:
            relative_path = Path(origin) / filename
            path = root / relative_path
            try:
                source_groups, source_rows, source_cleaned = _read_source(path)
            except Exception as error:
                # Workbook and PDF readers can raise different format errors. Report each source.
                errors.append(f"{relative_path.as_posix()}: {error}")
                continue
            documents.append((path.stem, relative_path.as_posix(), origin))
            groups.extend((path.stem, key, label) for key, label in source_groups.items())
            rows.extend(source_rows)
            cleaned.extend(source_cleaned)
            counts.append((relative_path.as_posix(), len(source_rows)))
    if errors:
        raise click.ClickException("Dataset import failed.\n" + "\n".join(errors))

    try:
        _replace_dataset(get_db(), documents, groups, rows, cleaned)
    except (sqlite3.Error, OSError) as error:
        raise click.ClickException(f"SQLite import failed: {error}") from error

    for source, count in counts:
        click.echo(f"{source}: {count}")
    click.echo(f"Imported {len(documents)} documents, {len(groups)} groups, {len(rows)} expense rows.")
    statuses = [result[3] for result in cleaned]
    click.echo(
        f"Preprocessing: {statuses.count('eligible')} eligible, "
        f"{statuses.count('review')} for review, {statuses.count('excluded')} excluded."
    )
