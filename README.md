# Graph-based incident routing

Text matching is a reasonable starting point for incident routing, but identical symptoms can belong to different teams. This experiment adds historical service and configuration-item relationships to retrieval.

The implementation builds an undirected heterogeneous graph over resolved incidents, services, CIs and assignment groups. Query text and known metadata seed a personalized PageRank walk. Group scores are mixed with a lexical cosine baseline. Unknown queries can abstain.

## Run

Python 3.10+, no external dependencies.

```sh
python demo.py
python -m unittest discover -s tests -v
```

The demo compares text-only, graph-only and hybrid routing for an ambiguous timeout on a billing database.

## Scope and limitations

This is an independent, AI-assisted reference implementation using synthetic data, not employer source code. The example illustrates behavior, not production accuracy. Graph construction per query is intentionally simple and would be too expensive at scale. High-degree groups may dominate the walk. Mixing weights require validation on a chronological held-out set. The synthetic day field represents when a resolved record becomes available; a real dataset needs resolution timestamps.

## Evaluation

```sh
python evaluation.py
```

The synthetic generator produces 180 incidents with overlapping symptoms, missing metadata and occasional incorrect CIs. Days 61–120 select the graph mixing weight by MRR; days 121–180 are reserved for rolling evaluation. Each query can see only records from earlier days. This simplified simulation assumes earlier incidents are already resolved.

Compare BM25, cosine, PageRank and hybrid retrieval on top-1 accuracy, MRR, coverage and mean query latency. The metadata ablation removes service and CI from the query. These are synthetic sanity checks, not evidence of production accuracy. Timing includes graph construction and varies by machine.

`explain.related_incidents` returns historical examples supporting a proposed group, with explicit matching fields. It does not claim to decompose the PageRank score.

Next experiments: embedding retrieval, degree correction, separate creation and resolution timestamps, and cached graph snapshots.

## Fixed-cutoff snapshot benchmark

`Snapshot(history, cutoff)` caches normalized adjacency and an inverted text index. Reuse it for queries at or after the cutoff; refresh it when new resolved records should become visible. The benchmark compares both implementations against the same frozen history, checks score equivalence to 1e-8, and reports build time separately from median batch-average query latency.

```sh
python benchmark_snapshot.py --history 180 --queries 20 --repeats 3
```

This measures warm snapshot reuse, not rolling index updates or production throughput. No speedup is asserted without executing the benchmark.
