from routing import Incident, rank

history = [
    Incident("1", 1, "database connection timeout", "billing", "db-1", "database"),
    Incident("2", 2, "replica lag", "billing", "db-1", "database"),
    Incident("3", 3, "connection timeout", "portal", "proxy-1", "network"),
    Incident("4", 4, "packet loss", "portal", "proxy-1", "network"),
]
query = Incident("5", 5, "connection timeout", "billing", "db-1")

if __name__ == "__main__":
    for name, weight in [("lexical", 0), ("hybrid", 0.5), ("graph", 1)]:
        print(name, rank(query, history, graph_weight=weight))
