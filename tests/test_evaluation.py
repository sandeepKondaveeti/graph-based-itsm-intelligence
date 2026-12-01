import unittest
from routing import Incident
from evaluation import bm25, evaluate, synthetic_history
from explain import related_incidents


class EvaluationTests(unittest.TestCase):
    def test_future_excluded_from_bm25(self):
        q = Incident("q", 2, "timeout", "", "")
        past = Incident("1", 1, "timeout", "", "", "network")
        future = Incident("2", 3, "timeout", "", "", "database")
        self.assertEqual(bm25(q, [past]), bm25(q, [past, future]))

    def test_evaluation_masks_labels(self):
        records = synthetic_history(n=12)
        def predict(q, history):
            self.assertEqual(q.group, "")
            self.assertTrue(all(i.day < q.day for i in history))
            return []
        result = evaluate(records, predict, 5, 10)
        self.assertEqual(result["n"], 5)
        self.assertEqual(result["coverage"], 0)

    def test_evidence_is_historical(self):
        q = Incident("q", 3, "timeout", "billing", "db")
        history = [Incident("1", 1, "lag", "billing", "db", "database"),
                   Incident("2", 4, "timeout", "billing", "db", "database")]
        self.assertEqual([e["id"] for e in related_incidents(q, history, "database")], ["1"])
