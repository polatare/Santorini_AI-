from game import game_logic
IMMEDIATE_WIN_SCORE = 450   
OPEN_THREAT_SCORE = 75      
DOUBLE_THREAT_SCORE = 200   




HEIGHT_VALUES = {
    0: 0,
    1: 40,
    2: 80,
    3: 120
}





CENTER_POSITIONS = {7, 11, 12, 13, 17}





WIN_SCORE = 1000
MAX_HEURISTIC_SCORE = 499
def all_actions(state):
    return {0: game_logic.get_actions(state, 0), 1: game_logic.get_actions(state, 1)}








def get_player_workers(workers, player):
    """Return the two worker positions belonging to a player."""

    if player not in (0, 1):
        raise ValueError("Player must be 0 or 1")

    return workers[player * 2 : player * 2 + 2]







def height_score(state, player):
    """Calculate the height advantage of a player over their opponent."""

    board, workers, _ = state

    own_workers = get_player_workers(workers, player)
    opponent_workers = get_player_workers(workers, 1 - player)

    own_height = sum(HEIGHT_VALUES[board[pos]] for pos in own_workers)
    opponent_height = sum(HEIGHT_VALUES[board[pos]] for pos in opponent_workers)

    return own_height - opponent_height







def center_score(state, player):
    """Calculate the centre-control advantage."""

    _, workers, _ = state

    own_workers = get_player_workers(workers, player)
    opponent_workers = get_player_workers(workers, 1 - player)

    own_score = sum(pos in CENTER_POSITIONS for pos in own_workers)
    opponent_score = sum(pos in CENTER_POSITIONS for pos in opponent_workers)

    return 15 * (own_score - opponent_score)






def climb_options_score(state, player, acts=None):
    board, workers, _ = state
    if acts is None:
        acts = all_actions(state)

    def score_for(side):
        own_workers = get_player_workers(workers, side)
        moves = {(wi, d) for wi, d, b in acts[side] if b is not None}
        score = 0
        for wi, d in moves:
            score += 10
            if board[d] == board[own_workers[wi]] + 1:
                score += 5
        return score

    return score_for(player) - score_for(1 - player)







def threat_score(state, player, acts=None):
    if acts is None:
        acts = all_actions(state)
    to_move = state[2]

    def threats_for(side):
        cells = {d for _, d, b in acts[side] if b is None}
        if not cells:
            return 0
        if side == to_move:
            return IMMEDIATE_WIN_SCORE
        return DOUBLE_THREAT_SCORE if len(cells) >= 2 else OPEN_THREAT_SCORE

    return threats_for(player) - threats_for(1 - player)









def mobility_score(state, player, acts=None):
    if acts is None:
        acts = all_actions(state)
    return len(acts[player]) - len(acts[1 - player])










def evaluate(state, player):
    """Evaluate the board from the perspective of the specified player."""

    if player not in (0, 1):
        raise ValueError("Player must be 0 or 1")

    winner = game_logic.get_winner(state)
    
    if winner is not None:
        return WIN_SCORE if winner == player else -WIN_SCORE

    acts = all_actions(state)
    score = (
        height_score(state, player)
        + center_score(state, player)
        + 0.5 * climb_options_score(state, player, acts)
        + threat_score(state, player, acts)
        + mobility_score(state, player, acts)
    )
    return max(-MAX_HEURISTIC_SCORE, min(MAX_HEURISTIC_SCORE, score))