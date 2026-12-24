"""
TSP - Branch and Bound, as in Chapter 8.5 of the course.

Lower bound : reduce the cost matrix (rows, then columns).
Branching   : choose an edge (i, j). Left child = tours that include it,
              right child = tours that do not include it.
Cut         : stop when the lower bound is not better than the best tour.
"""

INF = float('inf')


def reduce_matrix(m, rows, cols):
    total = 0
    for i in rows:
        smallest = min(m[i][j] for j in cols)
        if smallest == INF:
            return INF
        for j in cols:
            m[i][j] -= smallest
        total += smallest
    for j in cols:
        smallest = min(m[i][j] for i in rows)
        if smallest == INF:
            return INF
        for i in rows:
            m[i][j] -= smallest
        total += smallest
    return total


def choose_edge(m, rows, cols):
    """Among the edges of cost 0, return the one with the largest f(i, j)."""
    best_f = -1
    best_edge = None
    for i in rows:
        for j in cols:
            if m[i][j] == 0:
                row_min = min([m[i][k] for k in cols if k != j], default=INF)
                col_min = min([m[k][j] for k in rows if k != i], default=INF)
                f = row_min + col_min
                if f > best_f:
                    best_f = f
                    best_edge = (i, j)
    return best_edge


def path_ends(edges, i, j):
    """Return the first and last city of the path that contains edge (i, j)."""
    next_city = dict(edges)                          # from -> to
    previous_city = {b: a for a, b in edges}         # to -> from
    first, last = i, j
    while first in previous_city:
        first = previous_city[first]
    while last in next_city:
        last = next_city[last]
    return first, last


def tsp_branch_and_bound(dist):
    """Returns (best_cost, best_tour, nodes)."""
    n = len(dist)
    if n == 1:
        return 0, [0], 1

    best_cost = INF
    best_edges = None
    nodes = 0

    def search(m, rows, cols, lb, edges):
        nonlocal best_cost, best_edges, nodes
        nodes += 1

        if lb >= best_cost:                          # cut this branch
            return
        if len(edges) == n:                          # complete tour
            best_cost = lb
            best_edges = edges
            return

        i, j = choose_edge(m, rows, cols)

        # ----- Left child: tours that include edge (i, j) -----
        left = [row[:] for row in m]                 # copy of the matrix
        left_rows = [r for r in rows if r != i]      # delete row i
        left_cols = [c for c in cols if c != j]      # delete column j
        left_edges = edges + [(i, j)]
        if len(left_edges) < n - 1:                  # forbid a small cycle
            first, last = path_ends(left_edges, i, j)
            left[last][first] = INF
        left_lb = lb + reduce_matrix(left, left_rows, left_cols)
        search(left, left_rows, left_cols, left_lb, left_edges)

        # ----- Right child: tours that do not include edge (i, j) -----
        right = [row[:] for row in m]
        right[i][j] = INF
        right_lb = lb + reduce_matrix(right, rows, cols)
        search(right, rows, cols, right_lb, edges)

    # ----- Root: the set of all tours -----
    m = [row[:] for row in dist]
    for i in range(n):
        m[i][i] = INF                                # no edge from a city to itself
    cities = list(range(n))
    root_lb = reduce_matrix(m, cities, cities)
    search(m, cities, cities, root_lb, [])

    # Put the chosen edges in order, starting from city 0
    next_city = dict(best_edges)
    tour = [0]
    while len(tour) < n:
        tour.append(next_city[tour[-1]])
    return best_cost, tour, nodes


if __name__ == "__main__":
    d4 = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]
    cost, tour, nodes = tsp_branch_and_bound(d4)
    print("Test 1 -> cost:", cost, "tour:", tour, "nodes:", nodes)
    assert cost == 80

    d2 = [[0, 5], [6, 0]]
    cost, tour, nodes = tsp_branch_and_bound(d2)
    print("Test 2 -> cost:", cost, "tour:", tour, "nodes:", nodes)
    assert cost == 11

    course = [
        [INF, 3, 93, 13, 33, 9, 57],
        [4, INF, 77, 42, 21, 16, 34],
        [45, 17, INF, 36, 16, 28, 25],
        [39, 90, 80, INF, 56, 7, 91],
        [28, 46, 88, 33, INF, 25, 57],
        [3, 88, 18, 46, 92, INF, 7],
        [44, 26, 33, 27, 84, 39, INF],
    ]
    cost, tour, nodes = tsp_branch_and_bound(course)
    print("Test 3 -> cost:", cost, "tour (1-based):",
          [c + 1 for c in tour] + [1], "nodes:", nodes)
    assert cost == 126

    print("All tests passed.")