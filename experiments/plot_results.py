
"""Draw graphs from experiment CSV files."""

import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.save_results import RESULTS_DIR

PLOTS_DIR = os.path.join(RESULTS_DIR, "plots")


# Read CSV file
def read_csv(filename):
    path = os.path.join(RESULTS_DIR, filename)

    if not os.path.exists(path):
        print("File not found:", filename)
        return []

    with open(path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


# Save graph
def save_graph(figure, filename):
    os.makedirs(PLOTS_DIR, exist_ok=True)

    path = os.path.join(PLOTS_DIR, filename)

    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)

    print("Saved:", path)


# 1. Compare Minimax and Alpha-Beta Nodes
def plot_nodes():
    rows = read_csv("minimax_vs_alphabeta.csv")

    cases = []
    for row in rows:
        if row["status"] == "ok" and row["test_case"] not in cases:
            cases.append(row["test_case"])

    if len(cases) == 0:
        return
    minimax_nodes = []
    alphabeta_nodes = []

    for case in cases:

        minimax_value = 0
        alphabeta_value = 0

        for row in rows:

            if row["test_case"] == case and row["status"] == "ok":

                if row["algorithm"] == "minimax":
                    minimax_value = int(row["nodes"])

                elif row["algorithm"] == "alphabeta":
                    alphabeta_value = int(row["nodes"])

        minimax_nodes.append(minimax_value)
        alphabeta_nodes.append(alphabeta_value)
    x = range(len(cases))

    plt.figure(figsize=(9, 5))

    plt.bar(x, minimax_nodes, width=0.4, label="Minimax")
    plt.bar([i + 0.4 for i in x], alphabeta_nodes,
            width=0.4, label="Alpha-Beta")

    plt.xticks([i + 0.2 for i in x], cases, rotation=15)
    plt.ylabel("Nodes explored")
    plt.title("Minimax vs Alpha-Beta")
    plt.yscale("log")

    plt.legend()

    figure = plt.gcf()
    save_graph(figure, "nodes_minimax_vs_alphabeta.png")


# Calculate average for each depth
def calculate_average(rows, algorithm, column):
    depths = []
    averages = []

    for row in rows:
        depth = int(row["depth"])

        if depth not in depths:
            depths.append(depth)

    depths.sort()

    for depth in depths:
        total = 0
        count = 0

        for row in rows:
            if (row["algorithm"] == algorithm
                    and int(row["depth"]) == depth
                    and row["status"] == "ok"):

                total += float(row[column])
                count += 1

        if count > 0:
            averages.append(total / count)
        else:
            averages.append(None)

    return depths, averages


# 2 and 3. Compare performance by depth
def plot_depth(column, ylabel, title, filename):
    rows = read_csv("depth_comparison.csv")

    if len(rows) == 0:
        return

    plt.figure(figsize=(8, 5))

    for algorithm in ["minimax", "alphabeta"]:

        depths, averages = calculate_average(rows, algorithm, column)

        x_values = []
        y_values = []

        for i in range(len(depths)):
            if averages[i] is not None:
                x_values.append(depths[i])
                y_values.append(averages[i])

        plt.plot(x_values, y_values, marker="o", label=algorithm)

    plt.xlabel("Search Depth")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.yscale("log")
    plt.grid()
    plt.legend()

    figure = plt.gcf()
    save_graph(figure, filename)


# 4. Compare Heuristic win rates
def plot_win_rates():
    rows = read_csv("heuristic_matches.csv")

    if len(rows) == 0:
        return

    names = ["heuristic1", "heuristic2", "draw"]
    counts = [0, 0, 0]

    for row in rows:
        if row["winner"] in names:
            index = names.index(row["winner"])
            counts[index] += 1

    total = len(rows)

    percentages = []
    for count in counts:
        percentages.append(count / total * 100)

    plt.figure(figsize=(7, 5))

    bars = plt.bar(names, percentages)

    plt.ylabel("Win Rate (%)")
    plt.title("Heuristic Win Rates")

    plt.ylim(0, 105)

    plt.bar_label(bars, fmt="%.1f%%")

    figure = plt.gcf()
    save_graph(figure, "heuristic_win_rates.png")


# Main function
def main():
    print("Creating graphs...")

    plot_nodes()

    plot_depth(
        "avg_time_ms",
        "Execution Time (ms)",
        "Execution Time vs Depth",
        "time_vs_depth.png"
    )

    plot_depth(
        "nodes",
        "Nodes Explored",
        "Nodes vs Depth",
        "nodes_vs_depth.png"
    )

    plot_win_rates()

    print("All graphs completed!")


if __name__ == "__main__":
    main()
