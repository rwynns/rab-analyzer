"""Mine frequent itemsets and direction-specific rules from transaction baskets."""

from collections.abc import Iterable
from dataclasses import dataclass
from math import floor
from numbers import Real

import pandas as pd
from mlxtend.frequent_patterns import association_rules, fpgrowth
from mlxtend.preprocessing import TransactionEncoder


@dataclass(frozen=True)
class FrequentItemset:
    items: tuple[str, ...]
    count: int
    support: float


@dataclass(frozen=True)
class AssociationRule:
    antecedent: tuple[str, ...]
    consequent: tuple[str, ...]
    count: int
    support: float
    confidence: float
    lift: float


@dataclass(frozen=True)
class MiningResult:
    transaction_count: int
    itemsets: tuple[FrequentItemset, ...]
    rules: tuple[AssociationRule, ...]


def mine_transactions(
    transactions: Iterable[Iterable[str]],
    *,
    min_support: float,
    min_confidence: float,
) -> MiningResult:
    """Mine baskets using fractional thresholds. Each input basket counts once."""
    if (isinstance(min_support, bool) or not isinstance(min_support, Real)
            or not 0 < min_support <= 1):
        raise ValueError("min_support must be greater than 0 and at most 1")
    if (isinstance(min_confidence, bool) or not isinstance(min_confidence, Real)
            or not 0 <= min_confidence <= 1):
        raise ValueError("min_confidence must be between 0 and 1")

    baskets = [frozenset(items) for items in transactions]
    total = len(baskets)
    if not any(baskets):
        return MiningResult(total, (), ())

    encoder = TransactionEncoder().fit(baskets)
    matrix = pd.DataFrame(encoder.transform(baskets), columns=encoder.columns_)

    # Use the required integer count, then place the library threshold between
    # attainable supports. FP-Growth multiplies it by total and rounds up.
    minimum_count = floor(min_support * total)
    if minimum_count / total < min_support:
        minimum_count += 1
    frequent = fpgrowth(matrix, min_support=(minimum_count - 0.5) / total, use_colnames=True)
    if frequent.empty:
        return MiningResult(total, (), ())

    counts = {
        items: round(support * total)
        for support, items in frequent.itertuples(index=False, name=None)
    }
    itemsets = tuple(sorted(
        (FrequentItemset(tuple(sorted(items)), count, count / total)
         for items, count in counts.items()),
        key=lambda itemset: (-itemset.count, itemset.items),
    ))

    # Enumerate both directions with mlxtend and derive metrics from integer counts.
    candidates = association_rules(frequent, support_only=True, min_threshold=0,
                                   return_metrics=["support"])
    rules = []
    for left, right in candidates[["antecedents", "consequents"]].itertuples(index=False, name=None):
        count = counts[left | right]
        confidence = count / counts[left]
        if confidence >= min_confidence:
            rules.append(AssociationRule(
                tuple(sorted(left)), tuple(sorted(right)), count, count / total, confidence,
                count * total / (counts[left] * counts[right]),
            ))
    rules.sort(key=lambda rule: (-rule.count, rule.antecedent, rule.consequent))
    return MiningResult(total, itemsets, tuple(rules))
