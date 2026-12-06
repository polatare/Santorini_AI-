
SIZE = 5
DOME = 4

def create_board():
    return [0] * (SIZE * SIZE)

def neighbors(position):
    row, col = divmod(position, SIZE)
    cells = []
    for dr in (-1, 0, 1): 
        for dc in (-1, 0, 1): 
            if dr == 0 and dc == 0:
                continue
            r, c = row + dr, col + dc
            if 0 <= r < SIZE and 0 <= c < SIZE: 
                cells.append(r * SIZE + c)
    return cells

def create_state(x, y, z, w, board=None, current_player=0):
    workers = (x, y, z, w)
    if len(set(workers)) != 4 or any(not 0 <= p < SIZE * SIZE for p in workers):
        raise ValueError("workers must be 4 distinct cells in 0..%d" % (SIZE * SIZE - 1))
    if board is None:
        board = create_board()
    if len(board) != SIZE * SIZE:
        raise ValueError("board must have %d cells" % (SIZE * SIZE))
    return tuple(board), workers, current_player

def get_actions(state, player=None):

    board, workers, current_player = state
    if player is None: 
        player = current_player
    actions = []

    for worker_index in range(2):
        start = workers[player * 2 + worker_index] 

        for destination in neighbors(start):
            if destination in workers or board[destination] == DOME:
                continue
            if board[destination] > board[start] + 1:
                continue
            if board[destination] == 3:
                actions.append((worker_index, destination, None))
                continue
            
            occupied_after_move = set(workers)
            occupied_after_move.remove(start)
            occupied_after_move.add(destination)
            
            for build_cell in neighbors(destination):

                if build_cell in occupied_after_move:
                    continue
                # Cannot build on a dome
                if board[build_cell] == DOME:
                    continue

                actions.append(
                    (worker_index, destination, build_cell)
                )

    return actions


def apply_action(state, action):
    board, workers, current_player = state
    worker_index, destination, build_cell = action
    new_board = list(board)
    new_workers = list(workers)

    new_workers[current_player * 2 + worker_index] = destination
    if build_cell is not None:
        new_board[build_cell] += 1
    return tuple(new_board), tuple(new_workers), 1 - current_player


def get_winner(state):
    board, workers, _ = state

    for player in (0, 1): 
        for position in workers[player * 2:player * 2 + 2]:
            if board[position] == 3:
                return player

    return None


def is_terminal(state):
    if get_winner(state) is not None:
        return True
    board, workers, current_player = state
    return len(get_actions(state, current_player)) == 0 