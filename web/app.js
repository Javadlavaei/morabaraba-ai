import { CONNECTIONS, EMPTY, NODES, P1, P2, MorabarabaBoard, chooseMove } from "./engine.js";

const SVG_NS = "http://www.w3.org/2000/svg";
const svg = document.getElementById("board");
const statusEl = document.getElementById("status");
const scoreP1El = document.getElementById("scoreP1");
const scoreP2El = document.getElementById("scoreP2");
const modeEl = document.getElementById("modeSelect");
const depthEl = document.getElementById("depthSelect");
const statsEl = document.getElementById("stats");
const resetBtn = document.getElementById("resetBtn");

let board = new MorabarabaBoard();
let aiBusy = false;

function el(tag, attrs) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function render() {
  svg.innerHTML = "";
  for (const [a, b] of CONNECTIONS) {
    const [x1, y1] = NODES[a];
    const [x2, y2] = NODES[b];
    svg.append(el("line", { x1, y1, x2, y2, stroke: "#64748b", "stroke-width": 2 }));
  }

  for (const { mill, owner } of board.completedMills.values()) {
    const color = owner === P1 ? "#38bdf8" : "#f87171";
    for (let i = 0; i < 2; i += 1) {
      const [x1, y1] = NODES[mill[i]];
      const [x2, y2] = NODES[mill[i + 1]];
      svg.append(el("line", { x1, y1, x2, y2, stroke: color, "stroke-width": 6 }));
    }
  }

  for (const [name, [x, y]] of Object.entries(NODES)) {
    const owner = board.state[name];
    const fill = owner === P1 ? "#38bdf8" : owner === P2 ? "#f87171" : "#0f172a";
    const circle = el("circle", {
      cx: x,
      cy: y,
      r: 18,
      fill,
      stroke: "#cbd5e1",
      "stroke-width": 2,
      class: owner === EMPTY ? "node" : ""
    });
    if (owner === EMPTY) {
      circle.addEventListener("click", () => handleMove(name));
    }
    svg.append(circle);
    if (owner === EMPTY) {
      const label = el("text", {
        x,
        y: y + 4,
        "text-anchor": "middle",
        fill: "#94a3b8",
        "font-size": 10,
        "pointer-events": "none"
      });
      label.textContent = name;
      svg.append(label);
    }
  }

  const { p1, p2 } = board.scores();
  scoreP1El.textContent = String(p1);
  scoreP2El.textContent = String(p2);

  if (board.isGameOver()) {
    statusEl.textContent = p1 > p2 ? "Player 1 wins!" : p2 > p1 ? "Player 2 wins!" : "Draw!";
    statusEl.style.color = p1 > p2 ? "#38bdf8" : p2 > p1 ? "#f87171" : "#e2e8f0";
  } else if (aiBusy) {
    statusEl.textContent = "AI thinking...";
    statusEl.style.color = "#f87171";
  } else {
    statusEl.textContent = board.currentPlayer === P1 ? "Player 1 turn" : "Player 2 turn";
    statusEl.style.color = board.currentPlayer === P1 ? "#38bdf8" : "#f87171";
  }
}

function handleMove(node) {
  if (aiBusy || board.isGameOver() || board.state[node] !== EMPTY) return;
  board.applyMove(node);
  render();
  if (board.isGameOver()) return;
  if (modeEl.value === "ai" && board.currentPlayer === P2) {
    aiBusy = true;
    render();
    setTimeout(() => {
      const res = chooseMove(board, Number(depthEl.value), P2);
      if (res.move) {
        board.applyMove(res.move);
        statsEl.textContent = `Last AI: ${res.move} · ${res.nodes} nodes · ${res.cutoffs} cutoffs`;
      }
      aiBusy = false;
      render();
    }, 120);
  }
}

function reset() {
  aiBusy = false;
  board = new MorabarabaBoard();
  statsEl.textContent = "";
  render();
}

modeEl.addEventListener("change", reset);
resetBtn.addEventListener("click", reset);
render();
