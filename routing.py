from collections import Counter, defaultdict
from dataclasses import dataclass
import math
import re


@dataclass(frozen=True)
class Incident:
    id: str
    day: int
    text: str
    service: str
    ci: str
    group: str = ""


def tokens(text):
    return Counter(re.findall(r"\w+", text.lower()))


def cosine(a, b):
    a, b = tokens(a), tokens(b)
    norm = math.sqrt(sum(v*v for v in a.values()) * sum(v*v for v in b.values()))
    return sum(v*b[k] for k, v in a.items()) / norm if norm else 0.0


def rank(query, history, alpha=0.85, graph_weight=0.5):
    if not 0 <= graph_weight <= 1 or not 0 <= alpha < 1:
        raise ValueError("Invalid mixing or damping weight")
    # Only resolved records available before the query can contribute.
    past = [i for i in history if i.day < query.day and i.group and i.id != query.id]
    edges = defaultdict(Counter)

    def link(a, b):
        edges[a][b] += 1
        edges[b][a] += 1

    seed = Counter()
    lexical = Counter()
    for i in past:
        node = ("incident", i.id)
        for kind, value in [("service", i.service), ("ci", i.ci), ("group", i.group)]:
            if value:
                link(node, (kind, value))
        score = cosine(query.text, i.text)
        lexical[i.group] = max(lexical[i.group], score)
        if score:
            seed[node] += score
    for kind, value in [("service", query.service), ("ci", query.ci)]:
        node = (kind, value)
        if value and node in edges:
            seed[node] += 1
    if not seed:
        return []

    total = sum(seed.values())
    seed = {k: v/total for k, v in seed.items()}
    mass = seed.copy()
    for _ in range(100):
        nxt = Counter({k: (1-alpha)*v for k, v in seed.items()})
        for node, value in mass.items():
            degree = sum(edges[node].values())
            for neighbor, weight in edges[node].items():
                nxt[neighbor] += alpha*value*weight/degree
        delta = sum(abs(nxt[k]-mass.get(k, 0)) for k in set(nxt)|set(mass))
        mass = nxt
        if delta < 1e-9:
            break

    graph = {i.group: mass.get(("group", i.group), 0) for i in past}
    gmax, lmax = max(graph.values(), default=0), max(lexical.values(), default=0)
    scores = {}
    for group in graph:
        g = graph[group]/gmax if gmax else 0
        l = lexical[group]/lmax if lmax else 0
        score = graph_weight*g+(1-graph_weight)*l
        if score > 0:
            scores[group] = score
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))
