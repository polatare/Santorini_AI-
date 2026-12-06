"""heuristic1.py - Heuristic 1: HEIGHT and POSITION based evaluation.

Idea: reward climbing high and controlling the centre of the board.

SKELETON ONLY: write the bodies, but do NOT change function names,
parameters or return types. The search files call only `evaluate`.
See README.md for the full contract.
"""
import game  # rules: neighbors, SIZE, DOME


def height_score(state, player):
    """Reward for how high the player's workers stand.

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1), whose workers to score.

    Returns:
        float: higher when the player's two workers are on higher levels
        (a worker on level 2 is worth much more than one on level 0).
    """
    raise NotImplementedError


def center_score(state, player):
    """Reward for workers being close to the centre of the 5x5 board.

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1).

    Returns:
        float: higher when the player's workers are nearer the centre
        (more neighbours = more freedom).
    """
    raise NotImplementedError


def climb_options_score(state, player):
    """Reward for cells next to the player's workers that can be climbed to.

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1).

    Returns:
        float: higher for each free neighbouring cell that is at most one
        level above the worker; give an extra bonus when a worker on level 2
        has a free level-3 neighbour (a win threat).
    """
    raise NotImplementedError


def evaluate(state, player):
    """MAIN ENTRY POINT. Score the position from `player`'s point of view.

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1), the side we want to be good for.

    Returns:
        float: positive = good for `player`, negative = good for the opponent.
        Computed as (score for player) - (score for 1 - player) using the
        three helpers above with your own weights.
        Must stay within about -500 .. +500 (WIN_SCORE is 1000).

    Notes:
        - Does NOT check for a won/lost game; the search handles that.
        - Must not modify `state`.
    """
    raise NotImplementedError
