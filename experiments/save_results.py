import csv
import os
import shutil
import time

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

# Columns of the search experiments (A, B, C, D)
SEARCH_FIELDS = ["experiment", "algorithm", "move_ordering", "test_case", "depth", "heuristic",
                 "runs", "avg_time_ms", "nodes", "score", "action", "status"]

# Columns of the head-to-head matches (E)
MATCH_FIELDS = ["game", "opening", "player0_heuristic", "player1_heuristic", "depth",
                "plies", "winner", "time_ms"]


def save_csv(rows, filename, fieldnames, results_dir=RESULTS_DIR):
    os.makedirs(results_dir, exist_ok=True)           # create the folder if needed
    path = os.path.join(results_dir, filename)

    if os.path.exists(path):
        archive_dir = os.path.join(results_dir, "archive")
        os.makedirs(archive_dir, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S", time.localtime(os.path.getmtime(path)))
        stem, extension = os.path.splitext(filename)
        shutil.move(path, os.path.join(archive_dir, "%s_%s%s" % (stem, stamp, extension)))

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path

