"""Build one transaction per nonempty document expense group."""

from dataclasses import dataclass
from itertools import groupby
from operator import itemgetter
from sqlite3 import Connection


@dataclass(frozen=True)
class Transaction:
    document_id: str
    source_path: str
    origin: str
    group_id: str
    group_label: str
    items: tuple[str, ...]


def build_transactions(connection: Connection) -> list[Transaction]:
    """Read the current eligible items as a single snapshot for analysis and display."""
    rows = connection.execute(
        """
        SELECT DISTINCT d.document_id, d.source_path, d.origin,
                        r.group_id, g.display_label, p.normalized_name
        FROM preprocessed_rows AS p
        JOIN expense_rows AS r USING (document_id, row_order)
        JOIN preprocessed_groups AS g USING (document_id, group_id)
        JOIN source_documents AS d USING (document_id)
        WHERE p.status = 'eligible'
        ORDER BY d.source_path, r.group_id, p.normalized_name
        """
    )
    return [
        Transaction(*group, items=tuple(row[5] for row in items))
        for group, items in groupby(rows, key=itemgetter(0, 1, 2, 3, 4))
    ]
