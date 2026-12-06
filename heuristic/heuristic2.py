"""
heuristic2.py - Heuristic 2: MOBILITY and THREAT based evaluation.

Idea: reward having more moves than the opponent, creating win threats and
limiting what the opponent can do.

SKELETON ONLY: write the bodies, but do NOT change function names,
parameters or return types. The search files call only `evaluate`.
See README.md for the full contract.
"""
# For me, guys:
# 1. Mobility: reference to how many legal actions the player has.
# 2. Win threat: reference to being able to win on the next turn.
# 3. Blocking: reference to restricting the opponent (domes and workers around them).


from game.game_logic import get_actions, neighbors, SIZE, DOME

def mobility_score(state, player):
    """Reward for how many legal actions the player has.

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1).

    Returns:
        float: based on len(game.get_actions(state, player)); more actions
        is better. Consider normalising so the value stays small.
    """
    return len(get_actions(state, player)) 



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
    actions = get_actions(state, player)
    for action in actions:
        worker_index, destination, build_cell = action
        if build_cell is None:  
            return 100  
    return 0


def blocking_score(state, player):
    """Reward for restricting the opponent (domes and workers around them).

    Args:
        state: (board, workers, current_player) tuple.
        player: int (0 or 1), the side that benefits from blocking.

    Returns:
        float: higher when the opponent's workers have fewer free, climbable
        neighbouring cells and fewer legal actions.
    """
    board, workers, _ = state

    opponent = 1 - player
    enemy_workers = workers[opponent * 2:opponent * 2 + 2] # 3, 4
    score = 0

    for position in enemy_workers:
        free = 0
        for neighbor in neighbors(position):

            if neighbor in workers or board[neighbor] == DOME:
                continue

            if board[neighbor] > board[position] + 1:
                continue
    
            free += 1

    score += 1 / (1 + free)
    return score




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
    opponent = 1 - player
    
    equation = 2 * (mobility_score(state, player) - mobility_score(state, opponent)) + (win_threat_score(state, player) - win_threat_score(state, opponent)) + 3 * (blocking_score(state, player) - blocking_score(state, opponent))
    
    return equation