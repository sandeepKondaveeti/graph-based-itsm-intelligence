from routing import cosine


def related_incidents(query, history, group, limit=3):
    """Return matching historical records, not a causal attribution of PageRank."""
    evidence = []
    for item in history:
        if item.day >= query.day or item.id == query.id or item.group != group:
            continue
        reasons = []
        if query.service and query.service == item.service:
            reasons.append("same service")
        if query.ci and query.ci == item.ci:
            reasons.append("same CI")
        similarity = cosine(query.text, item.text)
        if similarity:
            reasons.append("text overlap")
        if reasons:
            evidence.append({"id": item.id, "reasons": reasons,
                             "similarity": similarity, "day": item.day})
    evidence.sort(key=lambda e: (-len(e["reasons"]), -e["similarity"], -e["day"], e["id"]))
    return evidence[:limit]
