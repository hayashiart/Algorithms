"""
TSP - Brute Force.
Try every possible order of cities, keep the cheapest tour.

Start city is fixed to 0, so we only order the other n-1 cities.
Number of orders = (n-1)!  (factorial)
"""

import time


def tsp_brute_force(dist):
    n = len(dist)

    # Special cases for n==1 and n==2
    if n == 1:
        return 0, [0], 1
    if n == 2:
        return dist[0][1] + dist[1][0], [0, 1], 1

    best_cost = float('inf')   # start with "no answer yet"
    best_tour = None
    nodes = 0                  # counts how many times we enter explore()

    visited = [False] * n      # which cities we already put in the path
    visited[0] = True          # we start at city 0, we consider it visited
    path = [0]                 # current partial tour, currently just the city0 is in the path

    def explore(cost_so_far):
        nonlocal best_cost, best_tour, nodes #to change the values of variables that are already created
        nodes += 1

        # -- Base case: all cities are in the path -> tour is complete --
        if len(path) == n:
            total = cost_so_far + dist[path[-1]][0]   # add RETURN edge, path[-1] means last element
            if total < best_cost:
                best_cost = total
                best_tour = path.copy() #creates a new list best_tour that is a copy of path
            return

        # -- Recursive case: try every city not yet visited --
        current = path[-1] # the last city in the current partial tour — the city we are "standing at" right now.
        for nxt in range(n):
            if not visited[nxt]:
                visited[nxt] = True
                path.append(nxt)
                explore(cost_so_far + dist[current][nxt]) #Calls the same function from the new city, with the new road's cost added. The program waits here until everything from that city has been tried.
                path.pop()                 # Removes the last city from the path.
                visited[nxt] = False       # Makes that city available again.

    explore(0)
    return best_cost, best_tour, nodes


# ------------------------------------------------------------
# Tests
# ------------------------------------------------------------
if __name__ == "__main__":

    # Test 1: small 4-city symmetric matrix. Best = 80.
    d4 = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]
    cost, tour, nodes = tsp_brute_force(d4)
    print("Test 1 -> cost:", cost, "tour:", tour, "nodes:", nodes)
    assert cost == 80

    # Test 2: 2 cities with DIFFERENT costs each way. Best = 5+6 = 11.
    d2 = [[0, 5], [6, 0]]
    cost, tour, nodes = tsp_brute_force(d2)
    print("Test 2 -> cost:", cost, "tour:", tour, "nodes:", nodes)
    assert cost == 11

    # Test 3: course 7-city matrix from Chapter 8.5. Best = 126.
    INF = float('inf')
    course = [
        [INF, 3, 93, 13, 33,  9, 57],
        [4, INF, 77, 42, 21, 16, 34],
        [45, 17, INF, 36, 16, 28, 25],
        [39, 90, 80, INF, 56,  7, 91],
        [28, 46, 88, 33, INF, 25, 57],
        [3, 88, 18, 46, 92, INF,  7],
        [44, 26, 33, 27, 84, 39, INF],
    ]
    t0 = time.time()
    cost, tour, nodes = tsp_brute_force(course)
    dt = time.time() - t0
    print("Test 3 -> cost:", cost, "tour (1-based):",
          [c + 1 for c in tour] + [1],
          "nodes:", nodes, "time:", round(dt * 1000, 2), "ms")
    assert cost == 126

    print("All tests passed.")