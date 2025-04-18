import test from "node:test";
import assert from "node:assert/strict";
import { MILLS, NODES, MorabarabaBoard, chooseMove } from "../web/engine.js";

test("web geometry matches 24 nodes and 20 mills", () => {
  assert.equal(Object.keys(NODES).length, 24);
  assert.equal(MILLS.length, 20);
});

test("js alpha-beta completes immediate mill", () => {
  const board = new MorabarabaBoard();
  board.applyMove("C1");
  board.applyMove("A1");
  board.applyMove("C2");
  board.applyMove("A2");
  board.applyMove("B8");
  const res = chooseMove(board, 2);
  assert.equal(res.move, "A3");
});
