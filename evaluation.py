"""Small rolling evaluation; no query labels enter retrieval."""
from dataclasses import replace
from math import log
from random import Random
from statistics import mean
from time import perf_counter

from routing import Incident, rank, tokens


def bm25(query, history, k1=1.2, b=0.75):
    past = [i for i in history if i.day < query.day and i.group and i.id != query.id]
    if not past:
        return []
    docs = [tokens(i.text) for i in past]
    lengths = [sum(d.values()) for d in docs]
    avg = mean(lengths) or 1
    terms = tokens(query.text)
    idf = {t: log(1 + (len(docs) - df + 0.5)/(df + 0.5))
           for t in terms for df in [sum(t in d for d in docs)]}
    scores = {}
    for incident, doc, length in zip(past, docs, lengths):
        score = 0.0
        for t in terms:
            f = doc[t]
            score += idf[t] * f * (k1+1)/(f+k1*(1-b+b*length/avg))
        if score > 0:
            scores[incident.group] = max(scores.get(incident.group, 0), score)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))


def synthetic_history(seed=13, n=180):
    rng = Random(seed)
    groups = {
        "database": ("billing", "db", ["replica lag", "connection timeout", "query slow"]),
        "network": ("portal", "proxy", ["packet loss", "connection timeout", "gateway slow"]),
        "identity": ("login", "auth", ["token expired", "access denied", "connection timeout"]),
    }
    incidents = []
    for day in range(1, n+1):
        group = rng.choice(list(groups))
        service, ci, symptoms = groups[group]
        text = rng.choice(symptoms)
        # Missing and noisy metadata make graph retrieval less than a perfect oracle.
        if rng.random() < .25:
            service = ""
        if rng.random() < .25:
            ci = ""
        if rng.random() < .12:
            ci = rng.choice([v[1] for v in groups.values()])
        incidents.append(Incident(str(day), day, text, service, ci, group))
    return incidents


def evaluate(records, predictor, start_day, end_day=None):
    reciprocal, hits, elapsed = [], [], []
    covered = 0
    for item in records:
        if item.day < start_day or (end_day is not None and item.day >= end_day):
            continue
        query = replace(item, group="")
        start = perf_counter()
        ranked = predictor(query, [i for i in records if i.day < query.day])
        elapsed.append((perf_counter()-start)*1000)
        groups = [g for g, _ in ranked]
        covered += bool(groups)
        position = groups.index(item.group)+1 if item.group in groups else 0
        hits.append(position == 1)
        reciprocal.append(1/position if position else 0)
    if not hits:
        raise ValueError("Evaluation window is empty")
    return {"n": len(hits), "accuracy": mean(hits), "mrr": mean(reciprocal),
            "coverage": covered/len(hits), "mean_ms": mean(elapsed)}


def main():
    records = synthetic_history()
    # Select a mixing weight on days 61-120; report only days 121-180.
    weights = (0, .25, .5, .75, 1)
    best = max(weights, key=lambda w: evaluate(
        records, lambda q,h: rank(q,h,graph_weight=w), 61, 121)["mrr"])
    models = {"BM25": bm25, "cosine": lambda q,h: rank(q,h,graph_weight=0),
              "graph": lambda q,h: rank(q,h,graph_weight=1),
              "hybrid": lambda q,h: rank(q,h,graph_weight=best)}
    print("Validation-selected graph weight:", best)
    for name, predict in models.items():
        print(name, evaluate(records, predict, 121))
    print("hybrid/no metadata", evaluate(
        records, lambda q,h: rank(replace(q,service="",ci=""),h,graph_weight=best), 121))


if __name__ == "__main__":
    main()
