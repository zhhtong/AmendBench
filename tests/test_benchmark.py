import unittest

from app.benchmark import run_benchmark


class BenchmarkTests(unittest.TestCase):
    def test_synthetic_benchmark_runs_with_full_weighted_recall(self) -> None:
        result = run_benchmark()

        self.assertEqual(result["case_count"], 6)
        self.assertEqual(result["weighted_recall"], 1.0)
        self.assertEqual(result["false_positives"], 0)
        self.assertEqual(result["impact_weighted_recall"], 1.0)
        self.assertEqual(result["evidence_completeness"], 1.0)
        self.assertEqual(result["escalation_recall"], 1.0)
        self.assertEqual(result["escalation_false_positives"], 0)
