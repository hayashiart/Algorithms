"""
TSP experiment: compare brute force vs branch-and-bound as |V| grows from 5 to 15.
"""

import time
import random
import signal
import matplotlib.pyplot as plt
import math


# ------------------------------------------------------------------
# Graph generator
# ------------------------------------------------------------------
def random_directed_graph(n, seed=None, lo=1, hi=100):
    rng = random.Random(seed)
    d = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                d[i][j] = rng.randint(lo, hi)
    return d


# ------------------------------------------------------------------
# Timeout mechanism
# ------------------------------------------------------------------
class Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise Timeout()


def run_algorithm(algo, dist, timeout_s=60):
    """Run algo(dist), return (result, elapsed, status)."""
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(timeout_s)
    try:
        t0 = time.perf_counter()
        result = algo(dist)
        dt = time.perf_counter() - t0
        signal.alarm(0)
        return result, dt, "ok"
    except Timeout:
        signal.alarm(0)
        return None, None, "timeout"


# ------------------------------------------------------------------
# Algorithm 1: brute force (with node counter)
# ------------------------------------------------------------------
def tsp_brute_force(dist):
    n = len(dist)
    if n == 1:
        return 0, [0], 1
    if n == 2:
        return dist[0][1] + dist[1][0], [0, 1], 1

    best_cost = float('inf')
    best_tour = None
    nodes = 0

    visited = [False] * n
    visited[0] = True
    path = [0]

    def explore(cost_so_far):
        nonlocal best_cost, best_tour, nodes
        nodes += 1

        if len(path) == n:
            total = cost_so_far + dist[path[-1]][0]
            if total < best_cost:
                best_cost = total
                best_tour = path.copy()
            return

        current = path[-1]
        for nxt in range(n):
            if not visited[nxt]:
                visited[nxt] = True
                path.append(nxt)
                explore(cost_so_far + dist[current][nxt])
                path.pop()
                visited[nxt] = False

    explore(0)
    return best_cost, best_tour, nodes


# ------------------------------------------------------------------
# Algorithm 2: branch and bound (with node counter)
# ------------------------------------------------------------------
def tsp_branch_and_bound(dist):
    n = len(dist)
    min_out = [min(dist[u][v] for v in range(n) if v != u) for u in range(n)]

    best_cost = float('inf')
    best_tour = None
    nodes = 0

    visited = [False] * n
    visited[0] = True
    path = [0]

    def explore(cost_so_far):
        nonlocal best_cost, best_tour, nodes
        nodes += 1

        if len(path) == n:
            total = cost_so_far + dist[path[-1]][0]
            if total < best_cost:
                best_cost = total
                best_tour = path.copy()
            return

        current = path[-1]
        children = [v for v in range(n) if not visited[v]]
        children.sort(key=lambda v: dist[current][v])

        for nxt in children:
            new_cost = cost_so_far + dist[current][nxt]
            lb = new_cost + sum(min_out[u] for u in range(n)
                                if not visited[u] and u != nxt)
            if lb >= best_cost:
                continue

            visited[nxt] = True
            path.append(nxt)
            explore(new_cost)
            path.pop()
            visited[nxt] = False

    explore(0)
    return best_cost, best_tour, nodes


# ------------------------------------------------------------------
# Run experiment
# ------------------------------------------------------------------
if __name__ == "__main__":
    sizes = list(range(5, 16))
    timeout_bf = 30     # seconds per instance for brute force
    timeout_bnb = 30    # seconds per instance for B&B

    print("=" * 90)
    print("Experiment: brute force vs branch-and-bound on random directed graphs")
    print("=" * 90)
    print(f"{'n':>3} | {'BF nodes':>12} | {'BF time (s)':>12} | {'BF cost':>8} | {'BF status':>8} "
          f"| {'BnB nodes':>12} | {'BnB time (s)':>12} | {'BnB cost':>8} | {'BnB status':>9}")
    print("-" * 115)

    results = []
    for n in sizes:
        graph = random_directed_graph(n, seed=1000 + n)

        bf_result, bf_time, bf_status = run_algorithm(tsp_brute_force, graph, timeout_bf)
        bnb_result, bnb_time, bnb_status = run_algorithm(tsp_branch_and_bound, graph, timeout_bnb)

        bf_nodes = bf_result[2] if bf_result else None
        bf_cost = bf_result[0] if bf_result else None
        bnb_nodes = bnb_result[2] if bnb_result else None
        bnb_cost = bnb_result[0] if bnb_result else None

        print(f"{n:>3} | {str(bf_nodes):>12} | "
              f"{(f'{bf_time:.4f}' if bf_time else 'N/A'):>12} | "
              f"{str(bf_cost):>8} | {bf_status:>8} | "
              f"{str(bnb_nodes):>12} | "
              f"{(f'{bnb_time:.4f}' if bnb_time else 'N/A'):>12} | "
              f"{str(bnb_cost):>8} | {bnb_status:>9}")

        results.append({
            "n": n,
            "bf_nodes": bf_nodes, "bf_time": bf_time, "bf_status": bf_status,
            "bnb_nodes": bnb_nodes, "bnb_time": bnb_time, "bnb_status": bnb_status,
        })

        # Sanity check: if both finished, they must agree on the optimum
        if bf_status == "ok" and bnb_status == "ok":
            assert bf_result[0] == bnb_result[0], f"cost mismatch at n={n}"

    # ---- Line chart ----
    ns_ok_bf = [r["n"] for r in results if r["bf_status"] == "ok"]
    times_bf = [r["bf_time"] for r in results if r["bf_status"] == "ok"]
    ns_ok_bnb = [r["n"] for r in results if r["bnb_status"] == "ok"]
    times_bnb = [r["bnb_time"] for r in results if r["bnb_status"] == "ok"]

    plt.figure(figsize=(9, 6))
    if times_bf:
        plt.plot(ns_ok_bf, times_bf, "o-", label="Brute force (O(n!))")
    if times_bnb:
        plt.plot(ns_ok_bnb, times_bnb, "s-", label="Branch-and-bound")
    plt.yscale("log")
    plt.xlabel("Number of vertices |V|")
    plt.ylabel("Running time (seconds, log scale)")
    plt.title("TSP: Brute force vs Branch-and-bound")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("tsp_comparison.png", dpi=150)
    plt.show()

    print()
    print("Chart saved to tsp_comparison.png")