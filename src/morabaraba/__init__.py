__version__ = "1.0.0"

from morabaraba.ai import SearchResult, choose_move, evaluate_board, plain_minimax
from morabaraba.board import CONNECTIONS, MILLS, NODES, MorabarabaBoard

__all__ = [
    "CONNECTIONS",
    "MILLS",
    "NODES",
    "MorabarabaBoard",
    "SearchResult",
    "__version__",
    "choose_move",
    "evaluate_board",
    "plain_minimax",
]
