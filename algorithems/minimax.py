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




    
def minimax(state, depth, root_player, heuristic):
    global NODES                        # fixes item 2
    NODES += 1
    actions = game_logic.get_actions(state)
    score = terminal_score(state, root_player, depth, actions)
    if score is not None:
        return score
    if depth <= 0:
        return heuristic(state, root_player)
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
    stats = {
        "nodes": NODES,
        "score": best_score
    }
    return best_action, stats

