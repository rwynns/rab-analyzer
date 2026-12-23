"""Read the dataset and its traceable preprocessing results for the web views."""

from pathlib import PurePosixPath
from sqlite3 import Row

from .transactions import build_transactions


EVENTS = {
    "BOB": ("Battle of Bengawan (BOB)", "Tinju"),
    "BNG": ("BNG Promotions", "Tinju"),
    "BWG": ("Boyolali Wani Gelut (BWG)", "Tinju dan kickboxing"),
    "RAB Amateur & Exhibition Boxing Fight": ("Amateur Boxing & Exhibition Fight Night", "Tinju"),
    "RAB Conference & Hackathon 2026": ("Bandung Tech Summit & Hackathon 2026", "Konferensi"),
    "RAB Event Boxing WFN #1": ("Warga Fight Night 1", "Tinju"),
    "RAB Kejuaraan Tinju Amatir Pelajar Semarang (2 Hari - Under 100 Juta)": (
        "Kejuaraan Tinju Amatir Pelajar Semarang", "Tinju",
    ),
    "RAB Kejuaraan Tinju Amatir SMA SMK Kota Madiun 2026": (
        "Kejuaraan Tinju Amatir Pelajar SMA/SMK Kota Madiun 2026", "Tinju",
    ),
    "RAB Professional Boxing Championship": ("Professional Boxing Championship", "Tinju"),
    "RAB_01_FunRun_2026": ("Bandung Fun Run 5K", "Lari"),
    "RAB_02_Charity_Ride_2026": ("Gowes Charity Ride", "Bersepeda"),
    "RAB_03_Turnamen_Futsal_2026": ("Turnamen Futsal Antar-Kampus", "Futsal"),
    "RAB_04_Open_Badminton_2026": ("Open Badminton Championship", "Bulu tangkis"),
    "RAB_05_Liga_Basket_3x3_2026": ("Liga Basket 3x3 Pelajar", "Bola basket"),
}

ORIGINS = {"rab-event": "RAB Asli", "rab-simulasi": "RAB Sintetis"}
STATUSES = {"eligible": "Siap dipakai", "review": "Perlu ditinjau", "excluded": "Dikecualikan"}
REASONS = {
    "blank_name": "Nama item kosong",
    "summary_row": "Baris ringkasan",
    "contingency": "Pos cadangan Excel",
    "decoration_alignment": "Pasangan nama dan nominal perlu diperiksa",
    "missing_total": "Total biaya kosong",
    "zero_total_or_quantity": "Kuantitas atau total biaya nol",
}


def read_data_views(connection, document_id, group_id):
    context = {
        "documents": [], "document": None, "expense_rows": [], "transactions": {},
        "origins": ORIGINS, "statuses": STATUSES, "reasons": REASONS,
        "selected_group": None, "preprocessing_rows": [], "all_transactions": [],
    }
    # Keep the three views on the same dataset even if an import commits mid-request.
    with connection:
        connection.execute("BEGIN")
        if not connection.execute(
            "SELECT 1 FROM sqlite_schema WHERE type = 'table' AND name = 'preprocessed_rows'"
        ).fetchone():
            return context

        cursor = connection.cursor()
        cursor.row_factory = Row
        documents = {}
        for row in cursor.execute(
            """
            SELECT d.document_id, d.source_path, d.origin,
                   SUM(CASE WHEN typeof(r.total) IN ('integer', 'real') THEN r.total END) AS total
            FROM source_documents AS d LEFT JOIN expense_rows AS r USING (document_id)
            GROUP BY d.document_id ORDER BY d.origin, d.source_path
            """
        ):
            key = row["document_id"]
            title, category = EVENTS.get(key, (key, "—"))
            documents[key] = dict(row, title=title, category=category,
                                  filename=PurePosixPath(row["source_path"]).name)
        document = documents.get(document_id)
        context["documents"] = list(documents.values())
        context["document"] = document
        context["transactions"] = {origin: [] for origin in ORIGINS}
        context["all_transactions"] = build_transactions(connection)
        for transaction in context["all_transactions"]:
            if document is None or transaction.document_id == document_id:
                context["transactions"][transaction.origin].append(transaction)

        if document:
            context["selected_group"] = group_id
            context["expense_rows"] = cursor.execute(
                """
                SELECT r.*, g.group_label, pg.display_label, p.normalized_name, p.status, p.reason
                FROM expense_rows AS r
                JOIN expense_groups AS g USING (document_id, group_id)
                JOIN preprocessed_groups AS pg USING (document_id, group_id)
                JOIN preprocessed_rows AS p USING (document_id, row_order)
                WHERE r.document_id = ?
                ORDER BY r.row_order
                """,
                (document_id,),
            ).fetchall()
            context["preprocessing_rows"] = [
                row for row in context["expense_rows"] if group_id is None or row["group_id"] == group_id
            ]
    return context


def local_number(value):
    if isinstance(value, (int, float)):
        if value == int(value):
            return f"{int(value):,}".replace(",", ".")
        return f"{value:,}".translate(str.maketrans(",.", ".,"))
    return "—" if value is None else value
