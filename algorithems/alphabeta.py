"""alphabeta.py - Minimax with Alpha-Beta pruning for the Santorini AI agent.

SKELETON ONLY: write the bodies, but do NOT change function names,
parameters or return types (other files depend on them).
See README.md for the full contract.
"""
import game  # rules: get_actions, apply_action, get_winner, is_terminal, neighbors

WIN_SCORE = 1000  # score of a won position; heuristics must stay well below this


def terminal_score(state, root_player, depth):
    """Score a finished position, or report that the game is not over.

    Args:
        state: (board, workers, current_player) tuple.
        root_player: int (0 or 1), the player the AI is searching for.
        depth: int, remaining search depth (so faster wins score higher).

    Returns:
        float | None:
            +WIN_SCORE + depth  if root_player has won,
            -(WIN_SCORE + depth) if the opponent has won
                (also when the player to move has no legal action: they lose),
            None                if the game is not over.
    """
    raise NotImplementedError


def order_actions(state, actions):
    """Sort actions so the most promising are searched first (more pruning).

    Args:
        state: (board, workers, current_player) tuple.
        actions: list of (worker_index, destination, build_cell | None).

    Returns:
        list: the SAME actions in a new order (nothing added or removed).
            Suggested order: winning moves, then moves to higher cells.
    """
    raise NotImplementedError


def alphabeta(state, depth, alpha, beta, root_player, heuristic):
    """Recursive Minimax value of `state` using Alpha-Beta pruning.

    Args:
        state: (board, workers, current_player) tuple.
        depth: int >= 0, plies still to search. At 0 call `heuristic`.
        alpha: float, best value the maximizer can already guarantee.
        beta: float, best value the minimizer can already guarantee.
        root_player: int, the player the AI is choosing a move for.
            Maximize when state[2] == root_player, otherwise minimize.
        heuristic: function(state, player) -> float.

    Returns:
        float: minimax value (same value plain Minimax would return).

    Notes:
        - Stop looping over actions as soon as alpha >= beta (prune).
        - Count every visited state in a module-level counter (NODES).
        - Must not modify `state`.
    """
    raise NotImplementedError


def choose_action(state, depth, heuristic):
    """Pick the best action for state[2] using Alpha-Beta. Entry point for the agent.

    Args:
        state: (board, workers, current_player) tuple.
        depth: int >= 1, search depth in plies.
        heuristic: function(state, player) -> float.

    Returns:
        tuple (action, stats):
            action: (worker_index, destination, build_cell | None), one of
                    game.get_actions(state); None if there is no legal action.
            stats: dict with keys
                   "nodes" (int), "time" (float seconds), "score" (float).

    Notes:
        - For the same state, depth and heuristic, the score must equal the
          score returned by minimax.choose_action (used as a correctness test).
    """
    raise NotImplementedError
