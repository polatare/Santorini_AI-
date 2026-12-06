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
def minimax(state, depth, root_player, heuristic):
    NODES += 1
    score = terminal_score(state, root_player, depth)
    if score is not None:
        return score
    if depth == 0:
        return heuristic(state, root_player)
    actions = game_logic.get_actions(state)
    if state[2] == root_player:
        best_score = float("-inf")
        for action in actions:
            new_state = game_logic.apply_action(state, action)
            score = minimax(new_state, depth - 1, root_player, heuristic)
            if score > best_score:
                best_score = score
    else:
        best_score = float("inf")
        for action in actions:
            new_state = game_logic.apply_action(state, action)
            score = minimax(new_state, depth - 1, root_player, heuristic)
            if score < best_score:
                best_score = score
    return best_score
def choose_action(state, depth, heuristic):
    global NODES
    NODES = 0

    root_player = state[2]
    best_action = None
    best_score = float("-inf")

    actions = game_logic.get_actions(state)

    for action in actions:
        new_state = game_logic.apply_action(state, action)

        score = minimax(new_state, depth - 1, root_player, heuristic)

        if score > best_score:
            best_score = score
            best_action = action

    return best_action

