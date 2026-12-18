import unittest
from assets.hypium.generate_cases import fallback_plans


class FallbackPlanTests(unittest.TestCase):
    def test_preserves_scope_description_and_constraints(self):
        issue = dict(issueId="I1", targetForms=["phone", "foldable", "phone"],
                     problem="标题截断", proposal="完整展示", routeId="R", orientation="landscape")
        plans = fallback_plans(issue)
        self.assertEqual([p["form"] for p in plans], ["phone", "foldable"])
        for plan in plans:
            self.assertIn("标题截断", plan["check"])
            self.assertIn("完整展示", plan["check"])
            self.assertEqual(plan["routeId"], "R")
            self.assertEqual(plan["orientation"], "landscape")

    def test_missing_scope_or_description_fails(self):
        for extra in (dict(targetForms=[]), dict(targetForms=["unknown"]),
                      dict(targetForms=["phone"], problem=123), dict(targetForms=["phone"])):
            with self.assertRaises(ValueError):
                fallback_plans(dict(issueId="I1", **extra))
