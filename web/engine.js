export const EMPTY = 0;
export const P1 = 1;
export const P2 = 2;

export const NODES = {
  A1: [100, 100], A2: [400, 100], A3: [700, 100],
  B1: [200, 200], B2: [400, 200], B3: [600, 200],
  C1: [300, 300], C2: [400, 300], C3: [500, 300],
  A4: [100, 400], D1: [200, 400], C4: [300, 400],
  C5: [500, 400], D2: [600, 400], A5: [700, 400],
  C6: [300, 500], C7: [400, 500], C8: [500, 500],
  B6: [200, 600], B7: [400, 600], B8: [600, 600],
  A6: [100, 700], A7: [400, 700], A8: [700, 700]
};

export const CONNECTIONS = [
  ["A1", "A2"], ["A2", "A3"], ["A3", "A5"], ["A5", "A8"],
  ["A8", "A7"], ["A7", "A6"], ["A6", "A4"], ["A4", "A1"],
  ["B1", "B2"], ["B2", "B3"], ["B3", "D2"], ["D2", "B8"],
  ["B8", "B7"], ["B7", "B6"], ["B6", "D1"], ["D1", "B1"],
  ["C1", "C2"], ["C2", "C3"], ["C3", "C5"], ["C5", "C8"],
  ["C8", "C7"], ["C7", "C6"], ["C6", "C4"], ["C4", "C1"],
  ["A1", "B1"], ["B1", "C1"], ["A2", "B2"], ["B2", "C2"],
  ["A3", "B3"], ["B3", "C3"], ["A4", "D1"], ["D1", "C4"],
  ["A5", "D2"], ["D2", "C5"], ["A6", "B6"], ["B6", "C6"],
  ["A7", "B7"], ["B7", "C7"], ["A8", "B8"], ["B8", "C8"]
];

export const MILLS = [
  ["A1", "A2", "A3"], ["B1", "B2", "B3"], ["C1", "C2", "C3"],
  ["A4", "D1", "C4"], ["C5", "D2", "A5"], ["C6", "C7", "C8"],
  ["B6", "B7", "B8"], ["A6", "A7", "A8"], ["A1", "A4", "A6"],
  ["B1", "D1", "B6"], ["C1", "C4", "C6"], ["A2", "B2", "C2"],
  ["C7", "B7", "A7"], ["C3", "C5", "C8"], ["B3", "D2", "B8"],
  ["A3", "A5", "A8"], ["A1", "B1", "C1"], ["A3", "B3", "C3"],
  ["A6", "B6", "C6"], ["A8", "B8", "C8"]
];

const NODE_LIST = Object.keys(NODES);
const DEGREE = Object.fromEntries(
  NODE_LIST.map((n) => [n, MILLS.filter((m) => m.includes(n)).length])
);

export class MorabarabaBoard {
  constructor() {
    this.state = Object.fromEntries(NODE_LIST.map((n) => [n, EMPTY]));
    this.currentPlayer = P1;
    this.movesPlayed = 0;
    this.completedMills = new Map();
  }

  legalMoves() {
    return NODE_LIST.filter((n) => this.state[n] === EMPTY);
  }

  applyMove(node) {
    if (this.state[node] !== EMPTY) throw new Error(`node occupied: ${node}`);
    const player = this.currentPlayer;
    this.state[node] = player;
    this.movesPlayed += 1;
    const newMills = [];
    for (const mill of MILLS) {
      const key = mill.join("-");
      if (mill.includes(node) && !this.completedMills.has(key)) {
        if (mill.every((p) => this.state[p] === player)) {
          this.completedMills.set(key, { mill, owner: player });
          newMills.push(key);
        }
      }
    }
    this.currentPlayer = player === P1 ? P2 : P1;
    return { node, player, newMills };
  }

  undoMove(rec) {
    this.state[rec.node] = EMPTY;
    this.movesPlayed -= 1;
    for (const key of rec.newMills) this.completedMills.delete(key);
    this.currentPlayer = rec.player;
  }

  scores() {
    let p1 = 0;
    let p2 = 0;
    for (const { owner } of this.completedMills.values()) {
      if (owner === P1) p1 += 1;
      else p2 += 1;
    }
    return { p1, p2 };
  }

  isGameOver() {
    return this.movesPlayed >= NODE_LIST.length;
  }
}

export function evaluateBoard(board, maxPlayer = P2) {
  const opp = maxPlayer === P2 ? P1 : P2;
  let score = 0;
  for (const mill of MILLS) {
    let mine = 0;
    let theirs = 0;
    for (const p of mill) {
      if (board.state[p] === maxPlayer) mine += 1;
      else if (board.state[p] === opp) theirs += 1;
    }
    if (mine === 3) score += 100;
    else if (theirs === 3) score -= 100;
    else if (mine === 2 && theirs === 0) score += 14;
    else if (theirs === 2 && mine === 0) score -= 14;
    else if (mine === 1 && theirs === 0) score += 2;
    else if (theirs === 1 && mine === 0) score -= 2;
  }
  for (const node of NODE_LIST) {
    if (board.state[node] === maxPlayer) score += DEGREE[node] * 0.5;
    else if (board.state[node] === opp) score -= DEGREE[node] * 0.5;
  }
  return score;
}

export function chooseMove(board, depth = 3, maxPlayer = P2) {
  let nodes = 0;
  let cutoffs = 0;

  function alphabeta(rem, alpha, beta) {
    nodes += 1;
    if (rem === 0 || board.isGameOver()) return evaluateBoard(board, maxPlayer);
    const isMax = board.currentPlayer === maxPlayer;
    const moves = board.legalMoves();
    if (isMax) {
      let best = -Infinity;
      for (const mv of moves) {
        const rec = board.applyMove(mv);
        best = Math.max(best, alphabeta(rem - 1, alpha, beta));
        board.undoMove(rec);
        alpha = Math.max(alpha, best);
        if (alpha >= beta) {
          cutoffs += 1;
          break;
        }
      }
      return best;
    }
    let best = Infinity;
    for (const mv of moves) {
      const rec = board.applyMove(mv);
      best = Math.min(best, alphabeta(rem - 1, alpha, beta));
      board.undoMove(rec);
      beta = Math.min(beta, best);
      if (beta <= alpha) {
        cutoffs += 1;
        break;
      }
    }
    return best;
  }

  let bestMove = null;
  let bestScore = -Infinity;
  let alpha = -Infinity;
  for (const mv of board.legalMoves()) {
    const rec = board.applyMove(mv);
    const score = alphabeta(Math.max(0, depth - 1), alpha, Infinity);
    board.undoMove(rec);
    if (score > bestScore) {
      bestScore = score;
      bestMove = mv;
    }
    alpha = Math.max(alpha, bestScore);
  }
  return { move: bestMove, score: bestScore, nodes, cutoffs };
}
