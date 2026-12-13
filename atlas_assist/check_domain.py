import unittest

from domain import analyse, EXAMPLE


class DraftTests(unittest.TestCase):
    def test_risk_once_and_hedge(self):
        result = analyse({**EXAMPLE, "risk_areas": ["wallet", "signing"]})
        self.assertEqual(result["tier_after_risk_adjustment"], "M")
        self.assertTrue(any("criterion 3" in x for x in result["findings"]))

    def test_ceiling(self):
        self.assertIsNone(analyse({**EXAMPLE, "base_tier": "XL"})["tier_after_risk_adjustment"])

    def test_consistency(self):
        draft = {**EXAMPLE, "risk_areas": [], "criteria": ["A", "B", "C"]}
        self.assertEqual(analyse(draft)["findings"], [])
        draft.update(labels=["bounty-M"], xtm=1, criteria=["A", "a."])
        self.assertEqual(len(analyse(draft)["findings"]), 4)
