import pytest

from morabaraba.board import MILLS, NODES, PLAYER_1, PLAYER_2, MorabarabaBoard


def test_geometry_has_24_nodes_and_20_valid_unique_mills():
    assert len(NODES) == 24
    assert len(MILLS) == 20
    assert len(set(MILLS)) == 20
    for mill in MILLS:
        assert len(set(mill)) == 3
        for node in mill:
            assert node in NODES


def test_scoring_and_undo_restore_exact_state():
    board = MorabarabaBoard()
    r1 = board.apply_move("A1")
    r2 = board.apply_move("C1")
    r3 = board.apply_move("A2")
    r4 = board.apply_move("C2")
    r5 = board.apply_move("A3")

    assert ("A1", "A2", "A3") in r5.new_mills
    assert board.scores() == {PLAYER_1: 1, PLAYER_2: 0}
    assert board.current_player == PLAYER_2

    board.undo_move(r5)
    assert board.scores() == {PLAYER_1: 0, PLAYER_2: 0}
    assert board.state["A3"] == 0
    assert board.current_player == PLAYER_1
    assert board.moves_played == 4

    for rec in (r4, r3, r2, r1):
        board.undo_move(rec)
    assert board.moves_played == 0
    assert len(board.legal_moves()) == 24


def test_rejects_duplicate_and_unknown_moves():
    board = MorabarabaBoard()
    board.apply_move("A1")
    with pytest.raises(ValueError):
        board.apply_move("A1")
    with pytest.raises(ValueError):
        board.apply_move("Z9")


def test_game_over_and_winner_calculation():
    board = MorabarabaBoard()
    for node in board.legal_moves():
        board.apply_move(node)
    assert board.is_game_over()
    assert board.winner() in (0, PLAYER_1, PLAYER_2)
