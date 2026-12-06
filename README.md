# Santorini AI Agent - Function Contract

Goal: an AI agent that plays Santorini against a human, built from
`game.py` (the rules) plus four files that three people write in parallel.
Every file in this folder is a **skeleton**: only function structure and
documentation. The bodies are `raise NotImplementedError` until implemented.

## Who does what

| Person | Files | Depends on |
|---|---|---|
| Person 1 | `minimax.py` | `game.py` only |
| Person 2 | `alphabeta.py` | `game.py` only |
| Person 3 | `heuristic1.py` and `heuristic2.py` | `game.py` only |

Nobody needs anyone else's code to start: the search files receive the
heuristic as a **function argument**, so each person can test with a
throw-away heuristic (for example `lambda state, player: 0`).

**Rules for everyone:** do not rename functions or change parameters/returns,
do not edit `game.py`, and never modify the `state` you receive.

## The game logic you build on (`game.py`)

**State** is a tuple `(board, workers, current_player)`:
- `board`: tuple of 25 ints (index = row * 5 + col), each the building level 0-3, or 4 for a dome.
- `workers`: tuple of 4 cell indices. Player 0 owns `workers[0:2]`, player 1 owns `workers[2:4]`.
- `current_player`: 0 or 1, whose turn it is.

**Action** is a tuple `(worker_index, destination, build_cell)`:
- `worker_index`: 0 or 1, which of the mover's two workers.
- `destination`: cell index the worker moves to.
- `build_cell`: cell index to build on, or `None` when the move wins (reaching level 3).

**Functions from `game.py` you may call**

| Function | Returns |
|---|---|
| `game.get_actions(state, player=None)` | list of legal actions for `player` (default: `state[2]`) |
| `game.apply_action(state, action)` | NEW state after the action (the original is not changed); turn passes to the other player |
| `game.get_winner(state)` | `0`, `1`, or `None` if nobody stands on level 3 |
| `game.is_terminal(state)` | `True` if someone won or the player to move has no actions |
| `game.neighbors(cell)` | list of the up-to-8 adjacent cell indices |
| `game.SIZE` / `game.DOME` | `5` / `4` |

Note: `apply_action` had a bug (it returned `None` on winning moves); it is fixed in the `game.py` we ship, so use that version.

## Shared conventions

- `WIN_SCORE = 1000`. Search files give a won position `+WIN_SCORE + depth` and a lost one `-(WIN_SCORE + depth)`, so a faster win scores higher.
- Scores are always **from `root_player`'s point of view**: positive is good for the AI.
- If the player to move has **no legal action, they lose**.
- Heuristics return values roughly in `-500 .. +500`, so they never beat a real win or loss.
- `heuristic` argument = any function `heuristic(state, player) -> float`.
  Both heuristic files expose one with exactly this signature: `evaluate`.
- `depth` counts plies (one player's turn = 1 ply). `depth=1` looks only at the AI's own move.

---

## `minimax.py` (Person 1)

| Function | What it does | Parameters | Returns |
|---|---|---|---|
| `terminal_score(state, root_player, depth)` | Scores a finished game, or says the game is not over. | `state`, `root_player` (0/1), `depth` (remaining depth) | `float` (`+WIN_SCORE+depth` win, `-(WIN_SCORE+depth)` loss) or `None` if not finished |
| `minimax(state, depth, root_player, heuristic)` | Recursive Minimax without pruning. Maximizes when `state[2] == root_player`, else minimizes. Calls `heuristic` at depth 0. Counts visited states in a module-level `NODES`. | `state`, `depth` (>= 0), `root_player`, `heuristic` | `float` value of the state for `root_player` |
| `choose_action(state, depth, heuristic)` | **Entry point.** Tries every legal action, scores each with `minimax`, keeps the best. Resets `NODES` first and times the search. | `state`, `depth` (>= 1), `heuristic` | `(action, stats)`; `stats = {"nodes": int, "time": float, "score": float}`; `action` is `None` if no legal action |

## `alphabeta.py` (Person 2)

| Function | What it does | Parameters | Returns |
|---|---|---|---|
| `terminal_score(state, root_player, depth)` | Same as in `minimax.py`. | same | same |
| `order_actions(state, actions)` | Re-orders actions so good ones come first (winning moves, then higher destinations) to get more pruning. Must not add or remove actions. | `state`, `actions` (list) | `list` of the same actions, reordered |
| `alphabeta(state, depth, alpha, beta, root_player, heuristic)` | Minimax with pruning: break out of the loop when `alpha >= beta`. Counts visited states in `NODES`. | `state`, `depth`, `alpha`, `beta`, `root_player`, `heuristic` | `float`, equal to what plain Minimax returns |
| `choose_action(state, depth, heuristic)` | **Entry point.** Same job and same return format as `minimax.choose_action`, but uses `alphabeta` and passes the updated `alpha` down at the root. | `state`, `depth`, `heuristic` | `(action, stats)` as above |

**Correctness test:** for the same state, depth and heuristic, `alphabeta.choose_action` must return the same `score` as `minimax.choose_action`, with fewer `nodes`.

## `heuristic1.py` - height and position (Person 3)

| Function | What it does | Parameters | Returns |
|---|---|---|---|
| `height_score(state, player)` | Rewards the player's workers for standing on higher levels (level 2 worth far more than level 0). | `state`, `player` | `float`, higher = better for `player` |
| `center_score(state, player)` | Rewards workers close to the board centre (more freedom to move). | `state`, `player` | `float` |
| `climb_options_score(state, player)` | Rewards free neighbouring cells a worker can step up to; bonus when a level-2 worker has a free level-3 neighbour. | `state`, `player` | `float` |
| `evaluate(state, player)` | **Entry point.** `(player's total) - (opponent's total)` using the three helpers and your weights. Does not detect wins/losses. | `state`, `player` | `float` in about `-500 .. +500`; positive = good for `player` |

## `heuristic2.py` - mobility and threats (Person 3)

| Function | What it does | Parameters | Returns |
|---|---|---|---|
| `mobility_score(state, player)` | Rewards having many legal actions (`len(game.get_actions(state, player))`). | `state`, `player` | `float` |
| `win_threat_score(state, player)` | Large reward if the player can win next turn (an action with `build_cell None` exists). | `state`, `player` | `float` (large positive, or `0.0`) |
| `blocking_score(state, player)` | Rewards limiting the opponent: fewer free, climbable cells and fewer legal actions for them. | `state`, `player` | `float` |
| `evaluate(state, player)` | **Entry point.** Combines the three helpers for both sides with your weights. Keep it cheap, it runs at every leaf. | `state`, `player` | `float` in about `-500 .. +500` |

---

## How the pieces connect (agent vs human)

```
state = initial state                       # game.create_state(...)
while not game.is_terminal(state):
    if state[2] == HUMAN:
        action = <read the human's move>    # must be in game.get_actions(state)
    else:                                   # AI's turn
        action, stats = alphabeta.choose_action(state, depth, heuristic1.evaluate)
    state = game.apply_action(state, action)
winner = game.get_winner(state)
```

Swap `alphabeta` for `minimax`, or `heuristic1.evaluate` for `heuristic2.evaluate`, to compare agents. Both search modules return the same `(action, stats)` shape, so the GUI (`gui.py`) only needs to call `choose_action` and show `stats`.

## Suggested testing for each person

1. Call your functions on the opening state: `game.create_state(6, 8, 16, 18)` (turn the board/workers into tuples first).
2. Check return types and ranges exactly as listed in the tables above.
3. Person 1 and 2: confirm `choose_action` always returns an action contained in `game.get_actions(state)`, and takes a winning move when one exists.
4. Person 2: compare scores and node counts against `minimax` (same score, fewer nodes).
5. Person 3: `evaluate(state, 0) == -evaluate(state, 1)` should hold, and values must stay inside `-500 .. +500`.
