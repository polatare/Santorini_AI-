"""minimax.py - plain Minimax search for the Santorini AI agent.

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
        depth: int, remaining search depth (use it so faster wins score higher).

    Returns:
        float | None:
            +WIN_SCORE + depth  if root_player has won,
            -(WIN_SCORE + depth) if the opponent has won
                (also when the player to move has no legal action: they lose),
            None                if the game is not over.
    """
    raise NotImplementedError


def minimax(state, depth, root_player, heuristic):
    """Recursive Minimax value of `state` (no pruning).

    Args:
        state: (board, workers, current_player) tuple.
        depth: int >= 0, plies still to search. At 0 call `heuristic`.
        root_player: int, the player the AI is choosing a move for.
            Maximize when state[2] == root_player, otherwise minimize.
        heuristic: function(state, player) -> float, see heuristic1/heuristic2.

    Returns:
        float: minimax value of the state from root_player's point of view.

    Notes:
        - Must count every visited state in a module-level counter (NODES).
        - Must not modify `state` (use game.apply_action, which copies).
    """
    raise NotImplementedError


def choose_action(state, depth, heuristic):
    """Pick the best action for state[2] using Minimax. Entry point for the agent.

    Args:
        state: (board, workers, current_player) tuple.
        depth: int >= 1, search depth in plies (1 = only the AI's own move).
        heuristic: function(state, player) -> float.

    Returns:
        tuple (action, stats):
            action: (worker_index, destination, build_cell | None), one of
                    game.get_actions(state).
            stats: dict with keys
                   "nodes" (int), "time" (float seconds), "score" (float).
        If there is no legal action, action is None.
    """
    raise NotImplementedError
