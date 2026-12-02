from collections import Counter, defaultdict
from math import sqrt

from routing import tokens


class Snapshot:
    """Fixed historical graph; cutoff is exclusive."""

    def __init__(self, history, cutoff):
        self.cutoff = cutoff
        self.records = tuple(i for i in history if i.day < cutoff and i.group)
        self.ids = {i.id for i in self.records}
        if len(self.ids) != len(self.records):
            raise ValueError("Duplicate incident IDs")
        edges = defaultdict(Counter)
        self.postings = defaultdict(list)
        self.groups = {i.group for i in self.records}
        for i in self.records:
            node = ("incident", i.id)
            for kind, value in (("service", i.service), ("ci", i.ci), ("group", i.group)):
                if value:
                    other = (kind, value)
                    edges[node][other] += 1
                    edges[other][node] += 1
            counts = tokens(i.text)
            norm = sqrt(sum(v*v for v in counts.values()))
            for term, count in counts.items():
                self.postings[term].append((i.id, i.group, count/norm))
        self.edges = {}
        for node, neighbors in edges.items():
            degree = sum(neighbors.values())
            self.edges[node] = tuple((neighbor, w/degree) for neighbor, w in neighbors.items())

    def rank(self, query, alpha=.85, graph_weight=.5):
        if query.day < self.cutoff or query.id in self.ids:
            raise ValueError("Query overlaps historical snapshot")
        if not 0 <= alpha < 1 or not 0 <= graph_weight <= 1:
            raise ValueError("Invalid weights")
        counts = tokens(query.text)
        norm = sqrt(sum(v*v for v in counts.values()))
        similarity = Counter()
        groups = {}
        for term, count in counts.items():
            for id_, group, weight in self.postings.get(term, ()):
                similarity[id_] += count/norm*weight
                groups[id_] = group
        lexical = Counter()
        seed = Counter()
        for id_, score in similarity.items():
            lexical[groups[id_]] = max(lexical[groups[id_]], score)
            seed[("incident", id_)] = score
        for node in (("service", query.service), ("ci", query.ci)):
            if node in self.edges:
                seed[node] += 1
        if not seed:
            return []
        total = sum(seed.values())
        seed = {k: v/total for k, v in seed.items()}
        mass = seed.copy()
        for _ in range(100):
            nxt = Counter({k: (1-alpha)*v for k, v in seed.items()})
            for node, value in mass.items():
                for neighbor, weight in self.edges[node]:
                    nxt[neighbor] += alpha*value*weight
            delta = sum(abs(nxt[k]-mass.get(k, 0)) for k in set(nxt)|set(mass))
            mass = nxt
            if delta < 1e-9:
                break
        graph = {g: mass.get(("group", g), 0) for g in self.groups}
        gmax = max(graph.values(), default=0) or 1
        lmax = max(lexical.values(), default=0) or 1
        scores = {g: graph_weight*graph[g]/gmax+(1-graph_weight)*lexical[g]/lmax
                  for g in self.groups}
        return sorted(((g,s) for g,s in scores.items() if s > 0),
                      key=lambda x: (-x[1], x[0]))
