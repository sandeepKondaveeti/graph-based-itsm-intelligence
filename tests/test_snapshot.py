import unittest
from routing import Incident, rank
from snapshot import Snapshot
from evaluation import synthetic_history


class SnapshotTests(unittest.TestCase):
    def test_score_equivalence(self):
        history = synthetic_history(n=30)
        for q in history[20:]:
            snapshot = Snapshot(history, q.day)
            for weight in (0, .5, 1):
                expected = dict(rank(q, history, graph_weight=weight))
                actual = dict(snapshot.rank(q, graph_weight=weight))
                self.assertEqual(expected.keys(), actual.keys())
                for group in expected:
                    self.assertAlmostEqual(expected[group], actual[group], places=8)

    def test_reject_old_query(self):
        snapshot = Snapshot([], 10)
        with self.assertRaises(ValueError):
            snapshot.rank(Incident("q", 9, "", "", ""))

    def test_future_excluded(self):
        snapshot = Snapshot([Incident("f", 10, "timeout", "", "", "future")], 10)
        self.assertEqual(snapshot.rank(Incident("q", 10, "timeout", "", "")), [])

    def test_duplicate_ids(self):
        i = Incident("a", 1, "timeout", "", "", "network")
        with self.assertRaises(ValueError):
            Snapshot([i, i], 2)
