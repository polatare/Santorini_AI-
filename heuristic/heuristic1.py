
from game import game_logic


HEIGHT_VALUES = {
    0: 0,
    1: 40,
    2: 80,
    3: 120
}

CENTER_POSITIONS = {7, 11, 12, 13, 17}

WIN_SCORE = 1000
MAX_HEURISTIC_SCORE = 499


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


def climb_options_score(state, player):
    """Reward available movement destinations and upward climbing."""

    board, workers, _ = state

    def score_for(side):
        own_workers = get_player_workers(workers, side)
        actions = game_logic.get_actions(state, side)

        # Multiple building options can share the same movement.
        moves = {
            (worker_index, destination)
            for worker_index, destination, build_cell in actions
            if build_cell is not None
        }

        score = 0

        for worker_index, destination in moves:

            start = own_workers[worker_index]

            score += 10

            # Extra reward for climbing one level.
            if board[destination] == board[start] + 1:
                score += 5

        return score

    return score_for(player) - score_for(1 - player)


def threat_score(state, player):
    """Reward immediate winning opportunities."""

    def threats_for(side):
        actions = game_logic.get_actions(state, side)

        winning_moves = {
            (worker_index, destination)
            for worker_index, destination, build_cell in actions
            if build_cell is None
        }

        return min(len(winning_moves), 2) * 75

    return threats_for(player) - threats_for(1 - player)


def mobility_score(state, player):
    """Calculate the difference in complete legal actions."""

    own_actions = game_logic.get_actions(state, player)
    opponent_actions = game_logic.get_actions(state, 1 - player)

    return len(own_actions) - len(opponent_actions)


def evaluate(state, player):
    """Evaluate the board from the perspective of the specified player."""

    if player not in (0, 1):
        raise ValueError("Player must be 0 or 1")

    winner = game_logic.get_winner(state)

    if winner is not None:
        return WIN_SCORE if winner == player else -WIN_SCORE

    score = (
        height_score(state, player)
        + center_score(state, player)
        + 0.5 * climb_options_score(state, player)
        + threat_score(state, player)
        + mobility_score(state, player)
    )

    return max(-MAX_HEURISTIC_SCORE, min(MAX_HEURISTIC_SCORE, score))