"""Prepare web results using the same mining functions as the research analysis."""

from .data_views import ORIGINS, local_number
from .mining import compare_scenarios, mine_transactions


ANALYSIS_VIEWS = {"fp-growth", "asosiasi", "perbandingan"}


def read_analysis_view(view, query, transactions):
    scenario = query.get("scenario", "rab-event")
    fields = {"support": query.get("support", "5"), "confidence": query.get("confidence", "60")}
    errors = []
    if view != "perbandingan" and scenario not in ORIGINS:
        scenario = "rab-event"
        errors.append("Pilih skenario RAB Asli atau RAB Sintetis.")

    support = _percentage(fields["support"])
    confidence = _percentage(fields["confidence"]) if view != "fp-growth" else 0.0
    if not 0 < support <= 1:
        errors.append("Minimum support harus lebih dari 0% dan maksimal 100%.")
    if not 0 <= confidence <= 1:
        errors.append("Minimum confidence harus antara 0% dan 100%.")

    result = None
    if not errors and transactions:
        if view == "perbandingan":
            result = compare_scenarios(transactions, min_support=support, min_confidence=confidence)
        else:
            result = mine_transactions(
                (transaction.items for transaction in transactions if transaction.origin == scenario),
                min_support=support,
                min_confidence=confidence,
            )
    return {"scenario": scenario, "fields": fields, "errors": errors, "result": result}


def _percentage(value):
    try:
        return float(value) / 100
    except ValueError:
        return float("nan")


def metric_number(value):
    return local_number(round(value, 2))
