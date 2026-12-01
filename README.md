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

Next experiments: chronological evaluation against a stronger lexical baseline, metadata ablations, degree correction and cached graph snapshots.
