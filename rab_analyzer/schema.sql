CREATE TABLE IF NOT EXISTS source_documents (
    document_id TEXT PRIMARY KEY,
    source_path TEXT NOT NULL UNIQUE,
    origin TEXT NOT NULL CHECK (origin IN ('rab-event', 'rab-simulasi'))
) STRICT;

CREATE TABLE IF NOT EXISTS expense_groups (
    document_id TEXT NOT NULL REFERENCES source_documents(document_id) ON DELETE CASCADE,
    group_id TEXT NOT NULL,
    group_label TEXT NOT NULL,
    PRIMARY KEY (document_id, group_id)
) STRICT;

CREATE TABLE IF NOT EXISTS expense_rows (
    document_id TEXT NOT NULL,
    row_order INTEGER NOT NULL CHECK (row_order > 0),
    group_id TEXT NOT NULL,
    item_name TEXT NOT NULL,
    quantity ANY,
    unit TEXT,
    unit_price ANY,
    total ANY,
    sheet TEXT,
    sheet_row INTEGER CHECK (sheet_row > 0),
    name_cell TEXT,
    page INTEGER CHECK (page > 0),
    item_number TEXT,
    review_reason TEXT,
    PRIMARY KEY (document_id, row_order),
    FOREIGN KEY (document_id, group_id) REFERENCES expense_groups(document_id, group_id) ON DELETE CASCADE,
    CHECK (
        (sheet IS NOT NULL AND sheet_row IS NOT NULL AND name_cell IS NOT NULL
            AND page IS NULL AND item_number IS NULL)
        OR
        (sheet IS NULL AND sheet_row IS NULL AND name_cell IS NULL
            AND page IS NOT NULL AND item_number IS NOT NULL)
    )
) STRICT;

CREATE TABLE IF NOT EXISTS preprocessed_groups (
    document_id TEXT NOT NULL,
    group_id TEXT NOT NULL,
    display_label TEXT NOT NULL,
    PRIMARY KEY (document_id, group_id),
    FOREIGN KEY (document_id, group_id) REFERENCES expense_groups(document_id, group_id) ON DELETE CASCADE
) STRICT;

CREATE TABLE IF NOT EXISTS preprocessed_rows (
    document_id TEXT NOT NULL,
    row_order INTEGER NOT NULL,
    normalized_name TEXT,
    status TEXT NOT NULL,
    reason TEXT,
    PRIMARY KEY (document_id, row_order),
    FOREIGN KEY (document_id, row_order) REFERENCES expense_rows(document_id, row_order) ON DELETE CASCADE,
    CHECK (
        (status = 'eligible' AND normalized_name IS NOT NULL AND reason IS NULL)
        OR (status = 'review' AND normalized_name IS NOT NULL AND reason IS NOT NULL)
        OR (status = 'excluded' AND normalized_name IS NULL AND reason IS NOT NULL)
    )
) STRICT;
