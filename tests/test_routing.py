import unittest
from routing import Incident, rank


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.history = [
            Incident("1", 1, "timeout", "billing", "db", "database"),
            Incident("2", 2, "timeout", "portal", "proxy", "network"),
        ]

    def test_metadata_breaks_text_tie(self):
        q = Incident("3", 3, "timeout", "billing", "db")
        self.assertEqual(rank(q, self.history)[0][0], "database")

    def test_future_record_excluded(self):
        q = Incident("3", 3, "timeout", "billing", "db")
        future = Incident("4", 4, "timeout", "billing", "db", "future")
        self.assertEqual(rank(q, self.history), rank(q, self.history + [future]))

    def test_cold_start(self):
        self.assertEqual(rank(Incident("3", 3, "unseen", "", ""), self.history), [])

    def test_target_label_not_used(self):
        a = Incident("3", 3, "timeout", "billing", "db")
        b = Incident("3", 3, "timeout", "billing", "db", "network")
        self.assertEqual(rank(a, self.history), rank(b, self.history))
