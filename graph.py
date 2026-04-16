
# graph.py — Dijkstra Quest
# Graph data structure + shortest-path algorithms

import heapq
from collections import deque
from itertools import permutations


class Graph:
    """Undirected weighted graph with Dijkstra shortest-path support."""

    def __init__(self, nodes, edges):
        self.pos       = {}
        self.adj       = {}
        self.raw_edges = []

        for nid, x, y in nodes:
            self.pos[nid] = (x, y)
            self.adj[nid] = []

        for u, v, w in edges:
            self.adj[u].append((v, w))
            self.adj[v].append((u, w))
            self.raw_edges.append((u, v, w))

    def node_ids(self):
        return list(self.pos.keys())

    def get_pos(self, nid):
        return self.pos[nid]

    def neighbors(self, nid):
        return self.adj.get(nid, [])

    def edge_weight(self, u, v):
        for nb, w in self.adj[u]:
            if nb == v:
                return w
        return None

    def dijkstra(self, src, forbidden=None):
        INF  = float('inf')
        dist = {n: INF  for n in self.pos}
        prev = {n: None for n in self.pos}
        dist[src] = 0
        pq = [(0, src)]
        forbidden = set(forbidden or [])
        forbidden.discard(src)

        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v, w in self.adj[u]:
                if v in forbidden:
                    continue
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))

        return dist, prev

    def shortest_path(self, src, dst):
        dist, prev = self.dijkstra(src)
        if dist[dst] == float('inf'):
            return float('inf'), []

        path, cur = [], dst
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return dist[dst], path


    def shortest_path_unweighted(self, src, dst, forbidden=None):
        forbidden = set(forbidden or [])
        forbidden.discard(src)

        dist = {src: 0}
        prev = {src: None}
        q = deque([src])

        while q:
            u = q.popleft()
            if u == dst:
                break
            for v, _ in self.adj[u]:
                if v in forbidden or v in dist:
                    continue
                dist[v] = dist[u] + 1
                prev[v] = u
                q.append(v)

        if dst not in dist:
            return float('inf'), []

        path, cur = [], dst
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return float(dist[dst]), path

    def shortest_path_avoiding(self, src, dst, forbidden=None):
        dist, prev = self.dijkstra(src, forbidden=forbidden)
        if dist[dst] == float('inf'):
            return float('inf'), []

        path, cur = [], dst
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return dist[dst], path

    def optimal_collection_path(self, start, stars, exit_node):
        if not stars:
            return self.shortest_path(start, exit_node)

        best_cost = float('inf')
        best_path = []

        for perm in permutations(stars):
            cost = 0
            full_path = [start]
            cur = start
            valid = True

            for star in perm:
                c, p = self.shortest_path(cur, star)
                if c == float('inf'):
                    valid = False
                    break
                cost += c
                full_path.extend(p[1:])
                cur = star

            if valid:
                c, p = self.shortest_path(cur, exit_node)
                if c < float('inf'):
                    cost += c
                    full_path.extend(p[1:])
                    if cost < best_cost:
                        best_cost = cost
                        best_path = full_path[:]

        return best_cost, best_path

    def next_step_toward(self, src, dst, forbidden=None):
        _, path = self.shortest_path_avoiding(src, dst, forbidden=forbidden)
        if len(path) < 2:
            return None
        return path[1]
