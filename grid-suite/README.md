# GRID / SUITE 1.0

Eight integrated desktop tools in a Nothing-inspired black, white and red shell. Source release, not a signed installer or production-certified system. Python 3.10+ with Tkinter; no mandatory third-party Python packages. Linux may require python3-tk. Run `python app.py` from this directory or double-click start-windows.bat.

| Tool | Implemented capabilities |
|---|---|
| HUB | Switch between eight tabs; persist and launch existing DOT/GIT/AI/TRACK Python entry points |
| TERMINAL | Match natural language to six safe-by-design fixed presets; show argument preview, ask before execution, capture output |
| STACK | Python installed distribution metadata, declared dependency and reverse-dependency relationships, pip check |
| WATCH | HTTP status/latency checks, interval polling while tab open, SQLite recent history |
| MEMORY | Bounded local text/code retrieval with TF-IDF cosine scores, file/line excerpts and optional localhost Ollama question answering |
| LAB | Manually log experiment parameters and numeric metrics, compare ranked results, export JSON |
| GUARD | Local heuristic credential/private-key/debug/dynamic/shell checks, no matching secrets printed, pip check |
| CONTAINER | Docker containers/images/networks/stats, inspect and bounded log tail, confirmed start/stop |

## Workflows and limits

- Terminal only runs listed presets; unit tests execute code, so choose trusted folders. Not a full interactive shell or AI command generator.
- Stack inspects the Python environment running GRID; markers and optional dependencies are displayed, not resolved into an active graph. No JavaScript dependency resolution.
- Watch checks a user-selected HTTP(S) endpoint with no redirects; status 0 means unreachable. No background monitoring after closing or changing tabs, no alert integrations. Only monitor endpoints you own or have permission to check.
- Memory searches up to 200 files of at most 256 KB each, skipping hidden entries, symlinks and common build folders. Lexical TF-IDF, not dense embeddings. Excerpts are not stored; choose a safe folder without private data. Local Ollama must be installed separately, and choose a genuinely local model, not a cloud-backed one. No PDF support.
- Lab metrics are user-entered, not automatically measured. Compare only comparable datasets/metrics. No model training or automatic framework tracking.
- Guard is a limited heuristic checker, not a vulnerability database or proof of safety. pip check detects dependency consistency, not CVEs.
- Docker requires working Docker CLI/daemon and permissions; active Docker context applies. Inspect/logs may show sensitive data. No delete, prune, deployment or Kubernetes controls.
- Hub launches trusted entry points using GRID's Python interpreter, so dependencies for other apps must already be installed in it. No shared project state across external apps.
- Data lives under ~/.grid-suite/grid.sqlite3. Watch URLs, experiment inputs and launcher paths are persisted; no automatic transmission except user-initiated HTTP checks, optional Ollama and selected Docker context/commands. Back up or remove that local file as needed.

## Testing

Run `python -m unittest -v` for core tests. Network and Docker tests mock the external service. Native Windows/macOS behavior, real Docker/Ollama and end-to-end UI require additional validation. No claim of production readiness.
