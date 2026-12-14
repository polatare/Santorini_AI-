from game.game_logic import get_actions, neighbors, DOME, get_winner

HEIGHT_VALUES = (0, 40, 80, 120)
IMMEDIATE_WIN_SCORE = 450
OPEN_THREAT_SCORE = 100
DOUBLE_THREAT_SCORE = 200
MAX_HEURISTIC_SCORE = 499


WIN_SCORE = 1000

def mobility_score(state, player, actions=None):
    if actions is None:
        actions = get_actions(state, player)
    return len(actions)

def win_threat_score(state, player, actions=None):
    if actions is None:
        actions = get_actions(state, player)
    cells = {d for _, d, b in actions if b is None}
    if not cells:
        return 0
    if state[2] == player:
        return IMMEDIATE_WIN_SCORE
    return DOUBLE_THREAT_SCORE if len(cells) >= 2 else OPEN_THREAT_SCORE

def blocking_score(state, player):
    board, workers, _ = state
    opponent = 1 - player
    score = 0
    for position in workers[opponent * 2:opponent * 2 + 2]:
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
    opponent = 1 - player

    winner = get_winner(state)
    
    if winner is not None:
        return WIN_SCORE if winner == player else -WIN_SCORE
    
    mine = get_actions(state, player)     
    theirs = get_actions(state, opponent)


    equation = (
        2 * (mobility_score(state, player, mine) - mobility_score(state, opponent, theirs))
        + (win_threat_score(state, player, mine) - win_threat_score(state, opponent, theirs))
        + 3 * (blocking_score(state, player) - blocking_score(state, opponent))
    )
    return max(-MAX_HEURISTIC_SCORE, min(MAX_HEURISTIC_SCORE, equation))   # item 8