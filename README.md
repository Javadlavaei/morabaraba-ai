# morabaraba-ai

Morabaraba (24-node mill board game) with a Minimax + Alpha-Beta pruning AI, heuristic evaluation, and move ordering. Zero third-party Python dependencies.

## Features

- Accurate 24-node board geometry with all 20 geometrically valid mills
- Heuristic evaluation scoring completed mills, 2-in-a-row threats, and junction degree
- Alpha-Beta pruning with move ordering and search stats (`nodes_evaluated`, `pruned_branches`)
- Desktop GUI built with Tkinter (`vs AI` and `Two Players` modes, Easy/Medium/Hard depths)
- Benchmark CLI comparing Alpha-Beta against plain Minimax

## Run

```bash
pip install .
morabaraba
```

Run a search benchmark:

```bash
morabaraba --benchmark --depth 2
morabaraba --benchmark --depth 3
```

## Web Edition

A standalone vanilla JS/SVG version lives in `web/`:

```bash
python3 -m http.server 8080 --directory web
```

Open `http://127.0.0.1:8080`.

## Tests

```bash
pytest -v
```

## License

MIT
