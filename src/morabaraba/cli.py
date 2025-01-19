from __future__ import annotations

import argparse
import time

from morabaraba.ai import choose_move, plain_minimax
from morabaraba.board import PLAYER_2, MorabarabaBoard


def _run_benchmark(depth: int) -> int:
    board = MorabarabaBoard()
    for node in ("A1", "B2", "C1", "A8", "D1", "C5", "A7", "B6"):
        board.apply_move(node)

    t0 = time.perf_counter()
    ab = choose_move(board.copy(), depth=depth, maximizing_player=PLAYER_2)
    ab_ms = (time.perf_counter() - t0) * 1000.0
    print(
        f"Alpha-Beta (depth={depth}): move={ab.move} score={ab.score:.1f} "
        f"nodes={ab.nodes_evaluated} cutoffs={ab.pruned_branches} time={ab_ms:.1f}ms"
    )
    if depth <= 2:
        t1 = time.perf_counter()
        pm = plain_minimax(board.copy(), depth=depth, maximizing_player=PLAYER_2)
        pm_ms = (time.perf_counter() - t1) * 1000.0
        print(
            f"Plain Minimax (depth={depth}): move={pm.move} score={pm.score:.1f} "
            f"nodes={pm.nodes_evaluated} time={pm_ms:.1f}ms"
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="morabaraba", description="Morabaraba game with AI.")
    parser.add_argument("--benchmark", action="store_true", help="run ai search benchmark")
    parser.add_argument("--depth", type=int, default=3, help="search depth for benchmark")
    args = parser.parse_args(argv)
    if args.benchmark:
        return _run_benchmark(args.depth)
    from morabaraba.gui import main as gui_main

    gui_main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
