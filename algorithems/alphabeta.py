from game import game_logic 
WIN_SCORE = 1000  
NODES = 0

def terminal_score(state, root_player, depth):
    winner = game_logic.get_winner(state)
    if winner is not None:
        if winner == root_player:
            return WIN_SCORE + depth
        else:
            return -(WIN_SCORE + depth)
    # ====5aly balak inn el state feha (board, workers, current_player) tuple ====
    if not game_logic.get_actions(state):
        if state[2] == root_player:
            return -(WIN_SCORE + depth)
        else:
            return WIN_SCORE + depth
    return None


def order_actions(state, actions):
    board = state[0]
    ordered = []

   # hena beyemshy btama3 ya3ny algo tama3 :)
    for level in (3, 2, 1, 0):
        for action in actions: 
            destination = action[1]
            if board[destination] == level:
                ordered.append(action)

    return ordered


def alphabeta(state, depth, alpha, beta, root_player, heuristic):
    global NODES
    NODES += 1
    score = terminal_score(state, root_player, depth)
    if score is not None:
        return score
    if depth == 0:
        return heuristic(state, root_player)
    actions = order_actions(state, game_logic.get_actions(state))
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