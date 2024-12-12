from morabaraba.ai import choose_move, plain_minimax
from morabaraba.board import PLAYER_2, MorabarabaBoard


def test_ai_completes_immediate_mill():
    board = MorabarabaBoard()
    board.apply_move("C1")
    board.apply_move("A1")
    board.apply_move("C2")
    board.apply_move("A2")
    board.apply_move("B8")
    result = choose_move(board, depth=2, maximizing_player=PLAYER_2)
    assert result.move == "A3"


def test_ai_blocks_opponent_mill():
    board = MorabarabaBoard()
    board.apply_move("A1")
    board.apply_move("B7")
    board.apply_move("A2")
    result = choose_move(board, depth=2, maximizing_player=PLAYER_2)
    assert result.move == "A3"


def test_alpha_beta_matches_plain_minimax_score_with_fewer_nodes():
    board = MorabarabaBoard()
    for node in ("A1", "B2", "C1", "A8", "D1", "C5", "A7", "B6", "C8", "D2", "A4", "C3"):
        board.apply_move(node)

    plain = plain_minimax(board.copy(), depth=2, maximizing_player=PLAYER_2)
    ab = choose_move(board.copy(), depth=2, maximizing_player=PLAYER_2)
    assert ab.score == plain.score
    assert ab.nodes_evaluated < plain.nodes_evaluated
    assert ab.pruned_branches > 0
