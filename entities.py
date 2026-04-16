# entities.py — Dijkstra Quest
# Player and Monster entity classes


class Player:
    """Represents the human player moving on the graph."""

    def __init__(self, start_node):
        self.node = start_node
        self.total_time = 0
        self.stars_collected = set()
        self.path_taken = [start_node]

    def move(self, graph, target_node):
        w = graph.edge_weight(self.node, target_node)
        if w is None:
            return None
        self.total_time += w
        self.node = target_node
        self.path_taken.append(target_node)
        return w

    def try_collect_star(self, star_nodes):
        if self.node in star_nodes and self.node not in self.stars_collected:
            self.stars_collected.add(self.node)
            return True
        return False

    def stars_done(self, total_stars):
        return len(self.stars_collected) >= total_stars


class Monster:
    """Single chasing monster that moves exactly one node per player turn."""

    def __init__(self, start_node):
        self.node = start_node
        self.path_preview = []

    def next_step(self, graph, target_node, forbidden=None):
        """Return the next node toward target, or None if no move is possible."""
        next_node = graph.next_step_toward(self.node, target_node, forbidden=forbidden)
        if next_node is None or next_node == self.node:
            self.path_preview = [self.node]
            return None
        return next_node
