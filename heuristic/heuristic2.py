"""heuristic2.py - Heuristic 2: MOBILITY and THREAT based evaluation.

Idea: reward having more moves than the opponent, creating win threats and
limiting what the opponent can do.

SKELETON ONLY: write the bodies, but do NOT change function names,
parameters or return types. The search files call only `evaluate`.
See README.md for the full contract.
"""
import game  # rules: get_actions, neighbors, SIZE, DOME


def mobility_score(state, player):
    """Reward for how many legal actions the player has.

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1).

    Returns:
        float: based on len(game.get_actions(state, player)); more actions
        is better. Consider normalising so the value stays small.
    """
    raise NotImplementedError


def win_threat_score(state, player):
    """Reward for being able to win on the next turn.

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1).

    Returns:
        float: large positive value when one of the player's workers can move
        onto a level-3 cell (an action with build_cell None exists);
        0.0 otherwise.
    """
    raise NotImplementedError


def blocking_score(state, player):
    """Reward for restricting the opponent (domes and workers around them).

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1), the side that benefits from blocking.

    Returns:
        float: higher when the opponent's workers have fewer free, climbable
        neighbouring cells and fewer legal actions.
    """
    raise NotImplementedError


def evaluate(state, player):
    """MAIN ENTRY POINT. Score the position from `player`'s point of view.

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1), the side we want to be good for.

    Returns:
        float: positive = good for `player`, negative = good for the opponent.
        Combine the three helpers above (for both sides) with your own weights.
        Must stay within about -500 .. +500 (WIN_SCORE is 1000).

    Notes:
        - Does NOT check for a won/lost game; the search handles that.
        - Must not modify `state`.
        - Keep it cheap: it is called at every leaf of the search.
    """
    raise NotImplementedError
