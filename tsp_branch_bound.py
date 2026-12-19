"""
TSP - Branch and Bound (same DFS as brute force + pruning).

Pruning rule: at each child, compute a lower bound LB.
  If LB >= best_cost, skip the child entirely.
LB = cost_so_far + sum of min_out[u] over remaining unvisited cities.
"""

import time


def tsp_branch_and_bound(dist):
    """
    dist : n x n cost matrix. May be directed. Diagonal ignored.
    Returns: (best_cost, best_tour, nodes_visited)
    """
    n = len(dist)

    # Precompute min_out[u] = cheapest edge going out of u (to any other city)
    min_out = [min(dist[u][v] for v in range(n) if v != u) for u in range(n)]

    best_cost = float('inf')
    best_tour = None
    nodes = 0                              # count how many times we enter explore()

    visited = [False] * n
    visited[0] = True                      # start city fixed at 0
    path = [0]

    def explore(cost_so_far):
        nonlocal best_cost, best_tour, nodes
        nodes += 1

        # ---------- LEAF: complete tour ----------
        if len(path) == n:
            total = cost_so_far + dist[path[-1]][0]    # return edge
            if total < best_cost:
                best_cost = total
                best_tour = path.copy()
            return

        # ---------- INTERNAL NODE ----------
        current = path[-1]

        # Try cheapest edge first: cheap tours early => small best_cost => more pruning
        children = [v for v in range(n) if not visited[v]]
        children.sort(key=lambda v: dist[current][v])

        for nxt in children:
            new_cost = cost_so_far + dist[current][nxt]

            # ----- Lower bound for the child -----
            lb = new_cost
            for u in range(n):
                if not visited[u] and u != nxt:
                    lb += min_out[u]

            # ----- PRUNING RULE -----
            if lb >= best_cost:
                continue                    # skip this whole branch

            visited[nxt] = True
            path.append(nxt)
            explore(new_cost)
            path.pop()
            visited[nxt] = False

    explore(0)
    return best_cost, best_tour, nodes


# ------------------------------------------------------------------
# Tests
# ------------------------------------------------------------------
if __name__ == "__main__":
    # Test 1: n=4, expected 80
    d4 = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]
    cost, tour, nodes = tsp_branch_and_bound(d4)
    print(f"Test 1 (n=4)         : cost={cost}, tour={tour}, nodes={nodes}")
    assert cost == 80

    # Test 2: n=2 asymmetric, expected 5 + 6 = 11
    d2 = [[0, 5], [6, 0]]
    cost, tour, nodes = tsp_branch_and_bound(d2)
    print(f"Test 2 (n=2 asym)    : cost={cost}, tour={tour}, nodes={nodes}")
    assert cost == 11

    # Test 3: course 7-city matrix, expected 126
    INF = float('inf')
    course = [
        [INF,  3, 93, 13, 33,  9, 57],
        [  4, INF, 77, 42, 21, 16, 34],
        [ 45, 17, INF, 36, 16, 28, 25],
        [ 39, 90, 80, INF, 56,  7, 91],
        [ 28, 46, 88, 33, INF, 25, 57],
        [  3, 88, 18, 46, 92, INF,  7],
        [ 44, 26, 33, 27, 84, 39, INF],
    ]
    t0 = time.time()
    cost, tour, nodes = tsp_branch_and_bound(course)
    dt = time.time() - t0
    print(f"Test 3 (course n=7)  : cost={cost}, "
          f"tour(1-idx)={[c + 1 for c in tour] + [1]}, "
          f"nodes={nodes}, time={dt * 1000:.2f} ms")
    assert cost == 126

    print("All tests passed.")