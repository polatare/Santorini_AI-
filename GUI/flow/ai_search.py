"""Runs the project's AI search (in a background thread so the GUI never freezes)."""

import os
import time
import traceback


def run_search(state, algo, heuristic, depth, box):

    start = time.time()
    try:
        result = algo.choose_action(state, depth, heuristic)
        stats = None
        if isinstance(result, tuple) and len(result) == 2 and isinstance(result[1], dict):
            result, stats = result
        box.update(ok=True, action=result, stats=stats)
    except Exception as error:
        trace = traceback.extract_tb(error.__traceback__)
        where = "%s:%d" % (os.path.basename(trace[-1].filename), trace[-1].lineno) if trace else "?"
        traceback.print_exc()
        box.update(ok=False, error="%s (%s)" % (type(error).__name__, where))
    box["time"] = time.time() - start
    box["done"] = True
