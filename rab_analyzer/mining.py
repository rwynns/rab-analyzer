"""Mine frequent itemsets and direction-specific rules from transaction baskets."""

from collections.abc import Iterable
from dataclasses import dataclass
from math import floor
from numbers import Real
from operator import attrgetter

import pandas as pd
from mlxtend.frequent_patterns import association_rules, fpgrowth
from mlxtend.preprocessing import TransactionEncoder

from .transactions import Transaction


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


@dataclass(frozen=True)
class ScenarioResult:
    source_paths: tuple[str, ...]
    analysis: MiningResult


@dataclass(frozen=True)
class PatternComparison[Pattern: (FrequentItemset, AssociationRule)]:
    original: Pattern | None
    synthetic: Pattern | None

    @property
    def status(self) -> str:
        if self.original is None:
            return "appeared"
        if self.synthetic is None:
            return "disappeared"
        return "retained"

    @property
    def support_change(self) -> float | None:
        if self.original is None or self.synthetic is None:
            return None
        return self.synthetic.support - self.original.support


@dataclass(frozen=True)
class RuleComparison(PatternComparison[AssociationRule]):
    @property
    def confidence_change(self) -> float | None:
        if self.original is None or self.synthetic is None:
            return None
        return self.synthetic.confidence - self.original.confidence

    @property
    def lift_change(self) -> float | None:
        if self.original is None or self.synthetic is None:
            return None
        return self.synthetic.lift - self.original.lift


@dataclass(frozen=True)
class ScenarioComparison:
    min_support: float
    min_confidence: float
    original: ScenarioResult
    synthetic: ScenarioResult
    itemsets: tuple[PatternComparison[FrequentItemset], ...]
    rules: tuple[RuleComparison, ...]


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


def compare_scenarios(
    transactions: Iterable[Transaction],
    *,
    min_support: float,
    min_confidence: float,
) -> ScenarioComparison:
    """Compare RAB Asli and RAB Sintetis using their own transaction counts."""
    scopes = {"rab-event": [], "rab-simulasi": []}
    for transaction in transactions:
        if transaction.origin not in scopes:
            raise ValueError(f"Unknown transaction origin: {transaction.origin!r}")
        scopes[transaction.origin].append(transaction)

    original, synthetic = (
        ScenarioResult(
            tuple(sorted({transaction.source_path for transaction in scope})),
            mine_transactions(
                (transaction.items for transaction in scope),
                min_support=min_support,
                min_confidence=min_confidence,
            ),
        )
        for scope in scopes.values()
    )
    itemsets = _align_patterns(original.analysis.itemsets, synthetic.analysis.itemsets, attrgetter("items"))
    rules = _align_patterns(
        original.analysis.rules, synthetic.analysis.rules, attrgetter("antecedent", "consequent"),
    )
    return ScenarioComparison(
        min_support, min_confidence, original, synthetic,
        tuple(PatternComparison(*pair) for pair in itemsets),
        tuple(RuleComparison(*pair) for pair in rules),
    )


def _align_patterns(original, synthetic, key):
    originals = {key(pattern): pattern for pattern in original}
    synthetics = {key(pattern): pattern for pattern in synthetic}
    for pattern_key in sorted(originals.keys() | synthetics.keys()):
        yield originals.get(pattern_key), synthetics.get(pattern_key)
