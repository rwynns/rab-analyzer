from math import inf, nan, nextafter
import unittest

from rab_analyzer.mining import FrequentItemset, MiningResult, compare_scenarios, mine_transactions
from rab_analyzer.transactions import Transaction


EXAMPLE = [{"A", "B"}, {"A", "B"}, {"A"}, {"C"}]


def _scoped_transactions(original, synthetic):
    return [
        Transaction(origin, f"{origin}/example.pdf", origin, str(index), "Test", tuple(items))
        for origin, baskets in (("rab-event", original), ("rab-simulasi", synthetic))
        for index, items in enumerate(baskets, start=1)
    ]


class MiningTests(unittest.TestCase):
    def test_hand_calculated_example_has_distinct_rule_directions(self):
        result = mine_transactions(EXAMPLE, min_support=0.5, min_confidence=0.6)
        self.assertEqual(result.transaction_count, 4)
        self.assertIn(FrequentItemset(("A", "B"), 2, 0.5), result.itemsets)
        forward, reverse = result.rules
        self.assertEqual((forward.antecedent, forward.consequent), (("A",), ("B",)))
        self.assertEqual((reverse.antecedent, reverse.consequent), (("B",), ("A",)))
        for rule in result.rules:
            self.assertEqual((rule.count, rule.support, rule.lift), (2, 0.5, 4 / 3))
        self.assertEqual(forward.confidence, 2 / 3)
        self.assertEqual(reverse.confidence, 1)

    def test_support_boundary_with_floating_point_multiplication(self):
        baskets = [{"A", "B"}] * 7 + [{"A", "C"}, {"B", "C"}] + [{"D"}] * 91
        boundary = mine_transactions(baskets, min_support=0.07, min_confidence=0)
        self.assertIn(FrequentItemset(("A", "B"), 7, 0.07), boundary.itemsets)
        above = mine_transactions(baskets, min_support=nextafter(0.07, inf), min_confidence=0)
        self.assertNotIn(("A", "B"), [itemset.items for itemset in above.itemsets])

    def test_confidence_boundary_keeps_only_rules_that_pass(self):
        at_threshold = mine_transactions(EXAMPLE, min_support=0.5, min_confidence=2 / 3)
        self.assertEqual(len(at_threshold.rules), 2)
        above = mine_transactions(EXAMPLE, min_support=0.5, min_confidence=nextafter(2 / 3, inf))
        self.assertEqual([rule.antecedent for rule in above.rules], [("B",)])

    def test_rules_can_have_multiple_items_on_either_side(self):
        result = mine_transactions([("A", "A", "B", "C")], min_support=1, min_confidence=1)
        self.assertEqual(len(result.rules), 12)
        self.assertEqual(len(result.itemsets), 7)
        rules = {(rule.antecedent, rule.consequent) for rule in result.rules}
        self.assertIn((("A", "B"), ("C",)), rules)
        self.assertIn((("C",), ("A", "B")), rules)

    def test_empty_and_no_rule_results(self):
        cases = (
            ([], MiningResult(0, (), ())),
            ([(), ()], MiningResult(2, (), ())),
            ([("A",), ("B",)], MiningResult(2, (), ())),
            ([("A",), ("A", "B")], MiningResult(2, (FrequentItemset(("A",), 2, 1),), ())),
        )
        for baskets, expected in cases:
            with self.subTest(baskets=baskets):
                self.assertEqual(mine_transactions(baskets, min_support=1, min_confidence=0), expected)
        result = mine_transactions((basket for basket in [(), ("A", "A")]),
                                   min_support=0.5, min_confidence=0)
        self.assertEqual(result, MiningResult(2, (FrequentItemset(("A",), 1, 0.5),), ()))

    def test_rejects_invalid_parameters_even_with_empty_data(self):
        for support in (0, -0.1, 1.01, inf, nan, True, "0.5"):
            with self.subTest(support=support), self.assertRaisesRegex(ValueError, "min_support"):
                mine_transactions([], min_support=support, min_confidence=0)
        for confidence in (-0.1, 1.01, inf, nan, False, "0.5"):
            with self.subTest(confidence=confidence), self.assertRaisesRegex(ValueError, "min_confidence"):
                mine_transactions([], min_support=0.5, min_confidence=confidence)


class ScenarioComparisonTests(unittest.TestCase):
    def test_uses_independent_denominators_and_matches_rule_directions(self):
        transactions = _scoped_transactions(EXAMPLE, [*EXAMPLE, {"B", "C"}])
        comparison = compare_scenarios(transactions, min_support=0.4, min_confidence=0.6)
        self.assertEqual((comparison.min_support, comparison.min_confidence), (0.4, 0.6))
        self.assertEqual(comparison.original.source_paths, ("rab-event/example.pdf",))
        self.assertEqual(comparison.synthetic.source_paths, ("rab-simulasi/example.pdf",))
        self.assertEqual(comparison.original.analysis.transaction_count, 4)
        self.assertEqual(comparison.synthetic.analysis.transaction_count, 5)
        forward, reverse = comparison.rules
        self.assertEqual(forward.status, "retained")
        self.assertEqual(forward.original.antecedent, ("A",))
        self.assertEqual(reverse.original.antecedent, ("B",))
        self.assertEqual((forward.original.support, forward.synthetic.support), (0.5, 0.4))
        self.assertAlmostEqual(forward.support_change, -0.1)
        self.assertEqual(forward.confidence_change, 0)
        self.assertAlmostEqual(forward.lift_change, 10 / 9 - 4 / 3)
        self.assertAlmostEqual(reverse.confidence_change, 2 / 3 - 1)

        by_name = {(pattern.original or pattern.synthetic).items: pattern for pattern in comparison.itemsets}
        self.assertEqual(by_name[("C",)].status, "appeared")
        self.assertIsNone(by_name[("C",)].original)
        self.assertIsNone(by_name[("C",)].support_change)

    def test_thresholds_change_which_side_has_a_pattern(self):
        transactions = _scoped_transactions(EXAMPLE, [*EXAMPLE, {"B", "C"}])
        comparison = compare_scenarios(transactions, min_support=0.45, min_confidence=0.6)
        self.assertEqual([rule.status for rule in comparison.rules], ["disappeared", "disappeared"])
        for rule in comparison.rules:
            self.assertIsNone(rule.synthetic)
            self.assertIsNone(rule.support_change)
            self.assertIsNone(rule.confidence_change)
            self.assertIsNone(rule.lift_change)

        comparison = compare_scenarios(transactions, min_support=0.4, min_confidence=0.8)
        self.assertEqual(len(comparison.rules), 1)
        self.assertEqual(comparison.rules[0].original.antecedent, ("B",))
        self.assertIsNone(comparison.rules[0].synthetic)

    def test_empty_scenario_and_unknown_origin(self):
        comparison = compare_scenarios(_scoped_transactions([], [("A", "B")]),
                                       min_support=1, min_confidence=1)
        self.assertEqual(comparison.original.analysis, MiningResult(0, (), ()))
        self.assertEqual([rule.status for rule in comparison.rules], ["appeared", "appeared"])
        with self.assertRaisesRegex(ValueError, "Unknown transaction origin"):
            compare_scenarios([Transaction("x", "x.pdf", "other", "1", "Test", ("A",))],
                              min_support=1, min_confidence=1)
