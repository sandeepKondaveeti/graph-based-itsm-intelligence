"""Benchmark fixed-cutoff snapshot reuse against rebuilding per query."""
import argparse
import json
from dataclasses import replace
from statistics import median
from time import perf_counter

from evaluation import synthetic_history
from routing import rank
from snapshot import Snapshot


def benchmark(n=180, queries=20, repeats=3):
    if n < 2 or queries < 1 or repeats < 1:
        raise ValueError("Need at least two historical records and positive query/repeat counts")
    records = synthetic_history(n=n + queries)
    history = records[:n]
    batch = [replace(q, group="") for q in records[n:]]
    start = perf_counter()
    snapshot = Snapshot(history, n + 1)
    build_ms = (perf_counter() - start) * 1000
    expected = [dict(rank(q, history)) for q in batch]
    actual = [dict(snapshot.rank(q)) for q in batch]
    for a, b in zip(expected, actual):
        if a.keys() != b.keys() or any(abs(a[k]-b[k]) > 1e-8 for k in a):
            raise AssertionError("Snapshot score mismatch")
    timings = {"rebuild": [], "snapshot": []}
    for _ in range(repeats):
        for name, predict in (("rebuild", lambda q: rank(q, history)),
                              ("snapshot", snapshot.rank)):
            start = perf_counter()
            for q in batch:
                predict(q)
            timings[name].append((perf_counter()-start)*1000/queries)
    return {"historical_records": n, "queries": queries, "repeats": repeats,
            "build_ms": build_ms,
            "rebuild_median_ms_per_query": median(timings["rebuild"]),
            "snapshot_median_ms_per_query": median(timings["snapshot"]),
            "score_equivalence": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=int, default=180)
    parser.add_argument("--queries", type=int, default=20)
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(benchmark(args.history, args.queries, args.repeats), indent=2))
