from game import game_logic 
WIN_SCORE = 1000  
NODES = 0

def terminal_score(state, root_player, depth, actions=None):
    winner = game_logic.get_winner(state)
    if winner is not None:
        return (WIN_SCORE + depth) if winner == root_player else -(WIN_SCORE + depth)
    if actions is None:
        actions = game_logic.get_actions(state)
    if not actions:
        return -(WIN_SCORE + depth) if state[2] == root_player else WIN_SCORE + depth
    return None

def order_actions(state, actions):
    board = state[0]
    return sorted(actions, key=lambda action: -board[action[1]])


def alphabeta(state, depth, alpha, beta, root_player, heuristic):
    global NODES
    NODES += 1
    actions = game_logic.get_actions(state)
    score = terminal_score(state, root_player, depth, actions)
    if score is not None:
        return score
    if depth <= 0:                      # also fixes item 3
        return heuristic(state, root_player)
    actions = order_actions(state, actions)
    if state[2] == root_player:         
        best = float("-inf")
        for action in actions:
            child = game_logic.apply_action(state, action)
            value = alphabeta(child, depth - 1, alpha, beta, root_player, heuristic)
            best = max(best, value)
            alpha = max(alpha, best)
            if alpha >= beta:
                break
        return best
    best = float("inf")                  
    for action in actions:
        child = game_logic.apply_action(state, action)
        value = alphabeta(child, depth - 1, alpha, beta, root_player, heuristic)
        best = min(best, value)
        beta = min(beta, best)
        if alpha >= beta:
            break
    return best


def choose_action(state, depth, heuristic):
    global NODES
    NODES = 0
    root_player = state[2]
    best_action = None
    best_score = float("-inf")

    actions = order_actions(state, game_logic.get_actions(state))

    alpha = float("-inf")
    beta = float("inf")

    for action in actions:
        new_state = game_logic.apply_action(state, action)

        score = alphabeta(
            new_state, depth - 1, alpha, beta, root_player, heuristic
        )

        if score > best_score:
            best_score = score
            best_action = action

        alpha = max(alpha, best_score)

    stats = {
        "nodes": NODES,
        "score": best_score
    }

    return best_action, stats