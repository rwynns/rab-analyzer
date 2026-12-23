"""Normalize expense candidates while preserving the source data separately."""

from dataclasses import dataclass
import re
import unicodedata


# Exact aliases preserve distinct sizes, variants and bundles from the audit.
ITEM_ALIASES = {
    "tshirt panitia": "t-shirt panitia",
}

_GROUP_ALIASES = {"marchendise": "merchandise"}
_ACRONYMS = {"bpjs", "mc", "pertina", "sdm", "vip"}
_SUMMARY = re.compile(
    r"sub\s*total\b.*|(?:grand\s+)?total(?:\s+(?:pengeluaran|biaya|anggaran)\b.*)?"
    r"|rekap(?:itulasi)?(?:\s+.*)?"
)
_EMPTY = {"", "-", "–", "—"}


@dataclass(frozen=True)
class CleanedExpense:
    normalized_name: str | None
    status: str
    reason: str | None = None


def _normalize(value):
    return " ".join(unicodedata.normalize("NFC", value or "").split()).casefold()


def display_group_label(label: str) -> str:
    normalized = _normalize(label)
    title = _GROUP_ALIASES.get(normalized, normalized).capitalize()
    return re.sub(r"\b\w+\b", lambda match: (
        match[0].upper() if match[0].casefold() in _ACRONYMS else match[0]
    ), title)


def clean_expense(name, quantity, total, source_reason) -> CleanedExpense:
    normalized = _normalize(name)
    if normalized in _EMPTY:
        return CleanedExpense(None, "excluded", "blank_name")
    if _SUMMARY.fullmatch(normalized):
        return CleanedExpense(None, "excluded", "summary_row")

    normalized = ITEM_ALIASES.get(normalized, normalized)
    if source_reason in {"contingency", "decoration_alignment"}:
        return CleanedExpense(normalized, "review", source_reason)
    if total == 0 or quantity == 0:
        return CleanedExpense(normalized, "review", "zero_total_or_quantity")
    if total is None or (isinstance(total, str) and _normalize(total) in _EMPTY):
        return CleanedExpense(normalized, "review", "missing_total")
    return CleanedExpense(normalized, "eligible")
