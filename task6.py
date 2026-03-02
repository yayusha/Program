import heapq
import math
from collections import defaultdict

SAFETY = {
    ('KTM','JA'):0.90, ('KTM','JB'):0.80,
    ('JA','KTM'):0.90, ('JA','PH'):0.95, ('JA','BS'):0.70,
    ('JB','KTM'):0.80, ('JB','JA'):0.60, ('JB','BS'):0.90,
    ('PH','JA'):0.95,  ('PH','BS'):0.85,
    ('BS','JA'):0.70,  ('BS','JB'):0.90, ('BS','PH'):0.85,
}
NODES = ['KTM','JA','JB','PH','BS']

def dijkstra_safest(source):
    # Build adjacency list with transformed weights w(e) = -ln(p(e))
    graph = defaultdict(list)
    for (u, v), p in SAFETY.items():
        graph[u].append((v, -math.log(p)))  # w(e) >= 0 since 0 < p <= 1

    # Initialise distances to infinity
    dist = {n: float('inf') for n in NODES}
    prev = {n: None for n in NODES}
    dist[source] = 0.0

    # Min-heap priority queue: (dist, node)
    pq = [(0.0, source)]

    while pq:
        d, u = heapq.heappop(pq)

        # Skip stale entries
        if d > dist[u]:
            continue

        for v, w in graph[u]:
            # ─── RELAX OPERATION ───────────────────────────────
            # Standard Dijkstra RELAX — NO modification needed!
            # Transformation already converted max-product → min-sum
            #
            #   if dist[u] + w(u,v) < dist[v]:
            #       dist[v] = dist[u] + w(u,v)
            #
            # This minimises Σ -ln(p) which equals maximising Π p
            # ───────────────────────────────────────────────────
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = u
                heapq.heappush(pq, (dist[v], v))

    # Convert log-distances back to safety probabilities
    # safety(v) = e^(-dist[v]) = product of p along safest path
    safety = {n: math.exp(-dist[n]) for n in NODES}
    return dist, safety, prev

# ── Reconstruct path ──
def get_path(prev, target):
    path, node = [], target
    while node is not None:
        path.append(node)
        node = prev[node]
    return list(reversed(path))

# ── Run ──
dist, safety, prev = dijkstra_safest('KTM')
for node in ['JA', 'JB', 'PH', 'BS']:
    path = get_path(prev, node)
    print(f"KTM → {node}: {' → '.join(path)}  |  safety = {safety[node]:.4f}")
