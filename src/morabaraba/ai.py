from __future__ import annotations

import math
from dataclasses import dataclass

from morabaraba.board import EMPTY, MILLS, NODE_DEGREE, PLAYER_1, PLAYER_2, MorabarabaBoard

DIFFICULTY_DEPTHS = {
    "easy": 2,
    "medium": 3,
    "hard": 4,
}


@dataclass(frozen=True)
class SearchResult:
    move: str | None
    score: float
    nodes_evaluated: int
    pruned_branches: int
    depth: int


def evaluate_board(board: MorabarabaBoard, maximizing_player: int = PLAYER_2) -> float:
    opponent = PLAYER_1 if maximizing_player == PLAYER_2 else PLAYER_2
    score = 0.0

    for mill in MILLS:
        owners = (board.state[mill[0]], board.state[mill[1]], board.state[mill[2]])
        mine = owners.count(maximizing_player)
        theirs = owners.count(opponent)
        if mine == 3:
            score += 100.0
        elif theirs == 3:
            score -= 100.0
        elif mine == 2 and theirs == 0:
            score += 14.0
        elif theirs == 2 and mine == 0:
            score -= 14.0
        elif mine == 1 and theirs == 0:
            score += 2.0
        elif theirs == 1 and mine == 0:
            score -= 2.0

    for node, owner in board.state.items():
        if owner == EMPTY:
            continue
        weight = NODE_DEGREE[node] * 0.5
        if owner == maximizing_player:
            score += weight
        else:
            score -= weight

    return score


def _ordered_moves(board: MorabarabaBoard) -> list[str]:
    moves = board.legal_moves()
    player = board.current_player
    opponent = PLAYER_1 if player == PLAYER_2 else PLAYER_2

    def priority(node: str) -> tuple[int, int, int]:
        own_mills = 0
        blocks = 0
        for mill in MILLS:
            if node not in mill:
                continue
            others = [board.state[p] for p in mill if p != node]
            if others == [player, player]:
                own_mills += 1
            elif others == [opponent, opponent]:
                blocks += 1
        return (own_mills, blocks, NODE_DEGREE[node])

    moves.sort(key=priority, reverse=True)
    return moves


def choose_move(
    board: MorabarabaBoard,
    depth: int = 3,
    *,
    maximizing_player: int = PLAYER_2,
) -> SearchResult:
    if board.is_game_over():
        return SearchResult(
            move=None,
            score=evaluate_board(board, maximizing_player),
            nodes_evaluated=1,
            pruned_branches=0,
            depth=depth,
        )

    nodes_evaluated = 0
    pruned_branches = 0

    def alphabeta(remaining: int, alpha: float, beta: float) -> float:
        nonlocal nodes_evaluated, pruned_branches
        nodes_evaluated += 1
        if remaining == 0 or board.is_game_over():
            return evaluate_board(board, maximizing_player)

        is_max = board.current_player == maximizing_player
        moves = _ordered_moves(board)
        if is_max:
            value = -math.inf
            for mv in moves:
                rec = board.apply_move(mv)
                value = max(value, alphabeta(remaining - 1, alpha, beta))
                board.undo_move(rec)
                alpha = max(alpha, value)
                if alpha >= beta:
                    pruned_branches += 1
                    break
            return value

        value = math.inf
        for mv in moves:
            rec = board.apply_move(mv)
            value = min(value, alphabeta(remaining - 1, alpha, beta))
            board.undo_move(rec)
            beta = min(beta, value)
            if beta <= alpha:
                pruned_branches += 1
                break
        return value

    best_move: str | None = None
    best_score = -math.inf if board.current_player == maximizing_player else math.inf
    alpha = -math.inf
    beta = math.inf

    for mv in _ordered_moves(board):
        rec = board.apply_move(mv)
        score = alphabeta(max(0, depth - 1), alpha, beta)
        board.undo_move(rec)

        if board.current_player == maximizing_player:
            if score > best_score:
                best_score = score
                best_move = mv
            alpha = max(alpha, best_score)
        else:
            if score < best_score:
                best_score = score
                best_move = mv
            beta = min(beta, best_score)

    return SearchResult(
        move=best_move,
        score=best_score,
        nodes_evaluated=nodes_evaluated,
        pruned_branches=pruned_branches,
        depth=depth,
    )


def plain_minimax(
    board: MorabarabaBoard,
    depth: int = 2,
    *,
    maximizing_player: int = PLAYER_2,
) -> SearchResult:
    nodes_evaluated = 0

    def minimax(remaining: int) -> float:
        nonlocal nodes_evaluated
        nodes_evaluated += 1
        if remaining == 0 or board.is_game_over():
            return evaluate_board(board, maximizing_player)
        is_max = board.current_player == maximizing_player
        best = -math.inf if is_max else math.inf
        for mv in board.legal_moves():
            rec = board.apply_move(mv)
            score = minimax(remaining - 1)
            board.undo_move(rec)
            best = max(best, score) if is_max else min(best, score)
        return best

    best_move: str | None = None
    is_max_root = board.current_player == maximizing_player
    best_score = -math.inf if is_max_root else math.inf
    for mv in board.legal_moves():
        rec = board.apply_move(mv)
        score = minimax(max(0, depth - 1))
        board.undo_move(rec)
        if (is_max_root and score > best_score) or (not is_max_root and score < best_score):
            best_score = score
            best_move = mv

    return SearchResult(
        move=best_move,
        score=best_score,
        nodes_evaluated=nodes_evaluated,
        pruned_branches=0,
        depth=depth,
    )
