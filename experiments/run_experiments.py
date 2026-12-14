import argparse
import os
import sys
import time
from game import game_logic
from algorithems import minimax, alphabeta
from heuristic import heuristic1, heuristic2
from experiments import test_cases, save_results

HEURISTICS = {
    "heuristic1": heuristic1.evaluate,
    "heuristic2": heuristic2.evaluate,
}

DEPTHS = [1, 2, 3]
COMPARISON_DEPTH = 3
REPEATS = 5
MAX_PLIES = 150

ALGORITHMS = {
    "minimax": minimax,
    "alphabeta": alphabeta,
}

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def run_one_search(algorithm, state, depth, heuristic, ordering): #VIP
    """Run one search and return its action, node count, score, and time."""
    original_order = alphabeta.order_actions

    if algorithm == "alphabeta" and ordering == "off":
        alphabeta.order_actions = lambda state, actions: actions

    try:
        algorithm.NODES = 0
        start = time.perf_counter()
        action, stats = algorithm.choose_action(state, depth, heuristic)
        elapsed = (time.perf_counter() - start) * 1000
        return action, stats["nodes"], stats["score"], elapsed
    finally:
        alphabeta.order_actions = original_order


def measure(experiment, algorithm_name, heuristic_name, case_name, #VIP
            state, depth, ordering="on"):
    algorithm = ALGORITHMS[algorithm_name]
    heuristic = HEURISTICS[heuristic_name]

    first = run_one_search(algorithm, state, depth, heuristic, ordering)
    action, nodes, score, first_time = first
    times = [first_time]

    if first_time < 1000: #mili sec
        for _ in range(REPEATS - 1):
            again = run_one_search(
                algorithm, state, depth, heuristic, ordering
            )
            if again[:3] != first[:3]:
                print("WARNING: repeated search returned a different result.")
            times.append(again[3])

    return {
        "experiment": experiment,
        "algorithm": algorithm_name,
        "move_ordering": ordering if algorithm_name == "alphabeta" else "no_order",
        "test_case": case_name,
        "depth": depth,
        "heuristic": heuristic_name,
        "runs": len(times),
        "avg_time_ms": round(sum(times) / len(times), 3),
        "nodes": nodes,
        "score": round(score, 4) if isinstance(score, float) else score,
        "action": str(action),
        "status": "ok",
    }


def run_sweep(experiment, configs, cases, depths):
    rows = []

    for case_name, state in cases.items():
        for algorithm, heuristic, ordering in configs:
            for depth in depths:
                row = measure(
                    experiment, algorithm, heuristic, case_name,
                    state, depth, ordering
                )
                rows.append(row)
                print(
                    f"{experiment} | {algorithm:9} | {heuristic:10} | "
                    f"{case_name:20} | depth={depth} | "
                    f"{row['avg_time_ms']:8.2f} ms | "
                    f"{row['nodes']:8} nodes | score={row['score']}"
                )

    return rows

def experiment_a(cases):
    # Compare Minimax and Alpha-Beta using both heuristics.
    configs = [
        (algorithm, heuristic, "on")
        for algorithm in ("minimax", "alphabeta")
        for heuristic in HEURISTICS
    ]
    return run_sweep("A", configs, cases, [COMPARISON_DEPTH])


def experiment_b(cases):
    # Compare search depths for both algorithms and both heuristics.
    configs = [
        (algorithm, heuristic, "on")
        for algorithm in ("minimax", "alphabeta")
        for heuristic in HEURISTICS
    ]
    return run_sweep("B", configs, cases, DEPTHS)


def experiment_c(cases):
    # Compare Alpha-Beta with and without move ordering.
    configs = [
        ("alphabeta", heuristic, ordering)
        for heuristic in HEURISTICS
        for ordering in ("on", "off")
    ]
    return run_sweep("C", configs, cases, DEPTHS)


def experiment_d(cases):
    # Compare both heuristics using Alpha-Beta at the same depth.
    configs = [
        ("alphabeta", heuristic, "on")
        for heuristic in HEURISTICS
    ]
    return run_sweep("D", configs, cases, [COMPARISON_DEPTH])


def play_game(heuristic_p0, heuristic_p1, depth_p0, depth_p1, opening): # ??
    """Play one complete game; each player can use a different depth."""
    state = game_logic.create_state(*opening)

    player_heuristics = (
        HEURISTICS[heuristic_p0],
        HEURISTICS[heuristic_p1],
    )
    player_names = (heuristic_p0, heuristic_p1)
    player_depths = (depth_p0, depth_p1)

    start = time.perf_counter()
    plies = 0
    winner = None

    while plies < MAX_PLIES:
        winner = game_logic.get_winner(state)

        if winner is None and not game_logic.get_actions(state):
            winner = 1 - state[2]

        if winner is not None:
            break

        player = state[2]
        action, _ = alphabeta.choose_action(
            state,
            player_depths[player],
            player_heuristics[player],
        )

        if action is None:
            winner = 1 - player
            break

        state = game_logic.apply_action(state, action)
        plies += 1

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "opening": str(opening),
        "player0_heuristic": heuristic_p0,
        "player1_heuristic": heuristic_p1,
        "depth": f"{depth_p0}-{depth_p1}",
        "depth_p0": depth_p0,
        "depth_p1": depth_p1,
        "plies": plies,
        "winner": player_names[winner] if winner is not None else "draw",
        "time_ms": round(elapsed_ms, 1),
    }


def experiment_e():
    # Play both heuristics against each other at equal and different depths.
    rows = []
    depth_pairs = [(1, 1), (2, 2), (1, 2), (2, 1)]

    for opening in test_cases.MATCH_OPENINGS:
        for depth_p0, depth_p1 in depth_pairs:
            # Swap the heuristics between players to reduce first-player bias.
            matchups = [
                ("heuristic1", "heuristic2"),
                ("heuristic2", "heuristic1"),
            ]

            for heuristic_p0, heuristic_p1 in matchups:
                row = play_game(
                    heuristic_p0, heuristic_p1,
                    depth_p0, depth_p1, opening
                )
                row["game"] = len(rows) + 1
                rows.append(row)

                print(
                    f"E game {row['game']:3} | "
                    f"P0={heuristic_p0} (depth {depth_p0}) vs "
                    f"P1={heuristic_p1} (depth {depth_p1}) | "
                    f"winner={row['winner']} | "
                    f"{row['plies']} plies | {row['time_ms'] / 1000:.1f} s"
                )

    return rows


# -------------------- Main --------------------

def main():
    parser = argparse.ArgumentParser(description="Santorini AI experiments")
    parser.add_argument(
        "--only", nargs="+", choices=list("ABCDE"),
        help="Run selected experiments only."
    )
    selected = parser.parse_args().only or list("ABCDE")

    cases = test_cases.build_test_cases()

    experiments = {
        "A": (lambda: experiment_a(cases),
              "minimax_vs_alphabeta.csv", save_results.SEARCH_FIELDS),
        "B": (lambda: experiment_b(cases),
              "depth_comparison.csv", save_results.SEARCH_FIELDS),
        "C": (lambda: experiment_c(cases),
              "move_ordering.csv", save_results.SEARCH_FIELDS),
        "D": (lambda: experiment_d(cases),
              "heuristic_comparison.csv", save_results.SEARCH_FIELDS),
        "E": (experiment_e, "heuristic_matches.csv", None),
    }

    for letter in selected:
        run, filename, fields = experiments[letter]
        print(f"\n=== Experiment {letter} ===")
        start = time.perf_counter()
        rows = run()

        if letter == "E":
            fields = list(save_results.MATCH_FIELDS)
            for field in ("depth_p0", "depth_p1"):
                if field not in fields:
                    fields.append(field)

        path = save_results.save_csv(rows, filename, fields)
        print(
            f"Experiment {letter} finished in "
            f"{time.perf_counter() - start:.1f} seconds."
        )
        print(f"Results saved to: {path}")


if __name__ == "__main__":
    main()
