from __future__ import annotations

from dataclasses import dataclass

PLAYER_1 = 1
PLAYER_2 = 2
EMPTY = 0

NODES: dict[str, tuple[int, int]] = {
    "A1": (100, 100),
    "A2": (400, 100),
    "A3": (700, 100),
    "B1": (200, 200),
    "B2": (400, 200),
    "B3": (600, 200),
    "C1": (300, 300),
    "C2": (400, 300),
    "C3": (500, 300),
    "A4": (100, 400),
    "D1": (200, 400),
    "C4": (300, 400),
    "C5": (500, 400),
    "D2": (600, 400),
    "A5": (700, 400),
    "C6": (300, 500),
    "C7": (400, 500),
    "C8": (500, 500),
    "B6": (200, 600),
    "B7": (400, 600),
    "B8": (600, 600),
    "A6": (100, 700),
    "A7": (400, 700),
    "A8": (700, 700),
}

CONNECTIONS: tuple[tuple[str, str], ...] = (
    ("A1", "A2"), ("A2", "A3"), ("A3", "A5"), ("A5", "A8"),
    ("A8", "A7"), ("A7", "A6"), ("A6", "A4"), ("A4", "A1"),
    ("B1", "B2"), ("B2", "B3"), ("B3", "D2"), ("D2", "B8"),
    ("B8", "B7"), ("B7", "B6"), ("B6", "D1"), ("D1", "B1"),
    ("C1", "C2"), ("C2", "C3"), ("C3", "C5"), ("C5", "C8"),
    ("C8", "C7"), ("C7", "C6"), ("C6", "C4"), ("C4", "C1"),
    ("A1", "B1"), ("B1", "C1"),
    ("A2", "B2"), ("B2", "C2"),
    ("A3", "B3"), ("B3", "C3"),
    ("A4", "D1"), ("D1", "C4"),
    ("A5", "D2"), ("D2", "C5"),
    ("A6", "B6"), ("B6", "C6"),
    ("A7", "B7"), ("B7", "C7"),
    ("A8", "B8"), ("B8", "C8"),
)

MILLS: tuple[tuple[str, str, str], ...] = (
    ("A1", "A2", "A3"),
    ("B1", "B2", "B3"),
    ("C1", "C2", "C3"),
    ("A4", "D1", "C4"),
    ("C5", "D2", "A5"),
    ("C6", "C7", "C8"),
    ("B6", "B7", "B8"),
    ("A6", "A7", "A8"),
    ("A1", "A4", "A6"),
    ("B1", "D1", "B6"),
    ("C1", "C4", "C6"),
    ("A2", "B2", "C2"),
    ("C7", "B7", "A7"),
    ("C3", "C5", "C8"),
    ("B3", "D2", "B8"),
    ("A3", "A5", "A8"),
    ("A1", "B1", "C1"),
    ("A3", "B3", "C3"),
    ("A6", "B6", "C6"),
    ("A8", "B8", "C8"),
)

NODE_LIST: tuple[str, ...] = tuple(NODES.keys())
NODE_DEGREE: dict[str, int] = {
    node: sum(1 for mill in MILLS if node in mill) for node in NODE_LIST
}


@dataclass(frozen=True)
class MoveRecord:
    node: str
    player: int
    new_mills: tuple[tuple[str, str, str], ...]


class MorabarabaBoard:
    def __init__(self) -> None:
        self.state: dict[str, int] = {node: EMPTY for node in NODE_LIST}
        self.current_player: int = PLAYER_1
        self.moves_played: int = 0
        self.completed_mills: dict[tuple[str, str, str], int] = {}

    def copy(self) -> MorabarabaBoard:
        clone = MorabarabaBoard()
        clone.state = dict(self.state)
        clone.current_player = self.current_player
        clone.moves_played = self.moves_played
        clone.completed_mills = dict(self.completed_mills)
        return clone

    def legal_moves(self) -> list[str]:
        return [node for node in NODE_LIST if self.state[node] == EMPTY]

    def apply_move(self, node: str) -> MoveRecord:
        if node not in self.state:
            raise ValueError(f"unknown node: {node!r}")
        if self.state[node] != EMPTY:
            raise ValueError(f"node already occupied: {node!r}")

        player = self.current_player
        self.state[node] = player
        self.moves_played += 1

        new_mills: list[tuple[str, str, str]] = []
        for mill in MILLS:
            if (
                node in mill
                and mill not in self.completed_mills
                and all(self.state[pos] == player for pos in mill)
            ):
                self.completed_mills[mill] = player
                new_mills.append(mill)

        self.current_player = PLAYER_2 if player == PLAYER_1 else PLAYER_1
        return MoveRecord(node=node, player=player, new_mills=tuple(new_mills))

    def undo_move(self, record: MoveRecord) -> None:
        self.state[record.node] = EMPTY
        self.moves_played -= 1
        for mill in record.new_mills:
            self.completed_mills.pop(mill, None)
        self.current_player = record.player

    def scores(self) -> dict[int, int]:
        p1 = sum(1 for owner in self.completed_mills.values() if owner == PLAYER_1)
        p2 = sum(1 for owner in self.completed_mills.values() if owner == PLAYER_2)
        return {PLAYER_1: p1, PLAYER_2: p2}

    def pieces_left(self, player: int) -> int:
        used = sum(1 for owner in self.state.values() if owner == player)
        return (len(NODE_LIST) // 2) - used

    def is_game_over(self) -> bool:
        return self.moves_played >= len(NODE_LIST)

    def winner(self) -> int | None:
        if not self.is_game_over():
            return None
        score = self.scores()
        if score[PLAYER_1] > score[PLAYER_2]:
            return PLAYER_1
        if score[PLAYER_2] > score[PLAYER_1]:
            return PLAYER_2
        return 0
