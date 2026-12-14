import os
import sys
from game import game_logic

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Create an empty board and add buildings.
def make_board(heights):
    board = game_logic.create_board()
    for cell, height in heights.items():
        board[cell] = height
    return board


# Check if a player can win immediately.
def can_win(state, player):
    actions = game_logic.get_actions(state, player)
    return any(action[2] is None for action in actions)


# Check that every test position is valid.
def validate_case(name, state):
    board, workers, player = state

    if len(board) != 25 or len(set(workers)) != 4:
        raise ValueError(f"{name}: Invalid board or worker positions")

    if any(height < 0 or height > 4 for height in board):
        raise ValueError(f"{name}: Invalid building height")

    if any(board[cell] == 4 for cell in workers):
        raise ValueError(f"{name}: Worker cannot stand on a dome")

    if game_logic.is_terminal(state):
        raise ValueError(f"{name}: Game is already over")

    # AI must have an immediate winning move.
    if name == "ai_immediate_win" and not can_win(state, player):
        raise ValueError(f"{name}: AI has no winning move")

    # Opponent must have a winning threat that AI can block.
    if name == "opponent_immediate_threat":
        opponent = 1 - player

        if can_win(state, player) or not can_win(state, opponent):
            raise ValueError(f"{name}: Invalid winning threat")

        can_block = False

        for action in game_logic.get_actions(state):
            next_state = game_logic.apply_action(state, action)

            if not can_win(next_state, opponent):
                can_block = True
                break

        if not can_block:
            raise ValueError(f"{name}: AI cannot block the threat")

    # At least one AI worker should have no legal moves.
    if name == "limited_mobility":
        actions = game_logic.get_actions(state)

        worker0_moves = [a for a in actions if a[0] == 0]
        worker1_moves = [a for a in actions if a[0] == 1]

        if (worker0_moves and worker1_moves) or len(actions) >= 15:
            raise ValueError(f"{name}: Mobility is not limited")


# Create all test positions.
def build_test_cases():

    cases = {

        # 1. Normal starting position.
        "initial_state": game_logic.create_state(6, 18, 8, 16),

        # 2. AI can win immediately.
        "ai_immediate_win": game_logic.create_state(
            12, 0, 20, 24,
            board=make_board({
                12: 2, 13: 3, 7: 1, 8: 2, 11: 1, 17: 1
            })
        ),

        # 3. Opponent threatens to win, and AI can block.
        "opponent_immediate_threat": game_logic.create_state(
            13, 1, 18, 23,
            board=make_board({
                18: 2, 19: 3, 13: 1, 12: 1, 17: 1
            })
        ),

        # 4. Mid-game position with existing buildings and a dome.
        "mid_game": game_logic.create_state(
            6, 17, 12, 18,
            board=make_board({
                1: 1, 5: 1, 6: 2, 7: 1, 8: 4, 11: 1,
                12: 2, 13: 1, 16: 1, 17: 2, 18: 1, 22: 1
            })
        ),

        # 5. AI has limited movement options.
        "limited_mobility": game_logic.create_state(
            0, 24, 6, 12,
            board=make_board({
                1: 4, 5: 2, 18: 4, 19: 1
            })
        ),
    }

    # Validate all positions before running experiments.
    for name, state in cases.items():
        validate_case(name, state)

    return cases


# Different starting positions for AI matches.
MATCH_OPENINGS = [
    (6, 18, 8, 16),
    (7, 17, 11, 13),
    (0, 24, 4, 20),
    (6, 8, 16, 18),
    (12, 2, 22, 10),
    (5, 9, 15, 19),
]


if __name__ == "__main__":

    cases = build_test_cases()

    for name, state in cases.items():
        actions = game_logic.get_actions(state)
        print(f"{name}: {len(actions)} legal actions")

    print("All test cases are valid.")
