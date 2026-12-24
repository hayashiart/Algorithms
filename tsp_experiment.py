"""
TSP experiment: compare brute force and branch and bound for 5 <= |V| <= 15.

For each size, several random graphs are generated and the results are averaged.
"""

import random
import time
import matplotlib.pyplot as plt

from tsp_bruteforce import tsp_brute_force
from tsp_branch_bound_course import tsp_branch_and_bound

SIZES = list(range(5, 16))     # 5, 6, ..., 15
GRAPHS_PER_SIZE = 10           # number of graphs for each size
MAX_BRUTE_FORCE = 11           # brute force is too slow above this size


def random_directed_graph(n, seed=None, lo=1, hi=100):
    """Complete directed graph: one random cost for each ordered pair of cities."""
    rng = random.Random(seed)
    d = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                d[i][j] = rng.randint(lo, hi)
    return d


def measure(algo, dist):
    """Run one algorithm on one graph. Returns (cost, nodes, time in ms)."""
    start = time.perf_counter()
    cost, tour, nodes = algo(dist)
    end = time.perf_counter()
    return cost, nodes, (end - start) * 1000


def average(values):
    return sum(values) / len(values)


def median(values):
    """The value in the middle once the list is sorted."""
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


if __name__ == "__main__":
    # One value per size, used for the charts
    bf_sizes, bf_avg_times, bf_avg_nodes = [], [], []
    bb_avg_times, bb_avg_nodes = [], []

    print(f"Average over {GRAPHS_PER_SIZE} graphs per size (times in ms)")
    print(f"{'n':>3} | {'BF nodes':>10} | {'BF time':>10} | {'BB nodes':>8} | "
          f"{'BB time':>8} | {'BB median':>9} | {'BB min':>7} | {'BB max':>7} | {'speed-up':>8}")
    print("-" * 94)

    for n in SIZES:
        bf_times, bf_nodes = [], []      # one value per graph
        bb_times, bb_nodes = [], []

        for k in range(GRAPHS_PER_SIZE):
            graph = random_directed_graph(n, seed=100 * n + k)

            bb_cost, nodes, ms = measure(tsp_branch_and_bound, graph)
            bb_times.append(ms)
            bb_nodes.append(nodes)

            if n <= MAX_BRUTE_FORCE:
                bf_cost, nodes, ms = measure(tsp_brute_force, graph)
                bf_times.append(ms)
                bf_nodes.append(nodes)
                assert bf_cost == bb_cost, f"different costs for n={n}, graph {k}"

        bb_avg_times.append(average(bb_times))
        bb_avg_nodes.append(average(bb_nodes))

        bf_text = f"{'-':>10} | {'-':>10}"
        speed_text = "-"
        if n <= MAX_BRUTE_FORCE:
            bf_sizes.append(n)
            bf_avg_times.append(average(bf_times))
            bf_avg_nodes.append(average(bf_nodes))
            bf_text = f"{average(bf_nodes):>10.0f} | {average(bf_times):>10.3f}"
            speed_text = f"{average(bf_times) / average(bb_times):.1f}"

        print(f"{n:>3} | {bf_text} | {average(bb_nodes):>8.1f} | {average(bb_times):>8.3f} | "
              f"{median(bb_times):>9.3f} | {min(bb_times):>7.3f} | {max(bb_times):>7.3f} | {speed_text:>8}")

    # ---- Two charts side by side: time and nodes ----
    plt.figure(figsize=(13, 5.5))

    plt.subplot(1, 2, 1)
    plt.plot(bf_sizes, bf_avg_times, "o-", label="Brute force")
    plt.plot(SIZES, bb_avg_times, "s-", label="Branch and bound")
    plt.yscale("log")
    plt.xlabel("Number of vertices |V|")
    plt.ylabel("Average running time (ms, log scale)")
    plt.title("Running time")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()

    plt.subplot(1, 2, 2)
    plt.plot(bf_sizes, bf_avg_nodes, "o-", label="Brute force")
    plt.plot(SIZES, bb_avg_nodes, "s-", label="Branch and bound")
    plt.yscale("log")
    plt.xlabel("Number of vertices |V|")
    plt.ylabel("Average number of nodes (log scale)")
    plt.title("Nodes visited")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()

    plt.suptitle(f"TSP: brute force vs branch and bound ({GRAPHS_PER_SIZE} graphs per size)")
    plt.tight_layout()
    plt.savefig("tsp_comparison.png", dpi=150)
    print("Chart saved to tsp_comparison.png")
    plt.show()