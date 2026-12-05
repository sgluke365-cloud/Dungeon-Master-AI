# Notes for Claude

Local Dungeon Master: a solo tabletop RPG run by a local Ollama model. `dm.py` is the engine and terminal game, `web.py` the local server for `--web`, `ui.html` the browser screen, `Play Dungeon Master.command` the double-click launcher (keep it compatible with macOS's bash 3.2), `voice.py` the Kokoro narration worker, `listen.py` the Parakeet speech-recognition worker (sherpa-onnx). Both run in `voice/env` (Python 3.12, made by `setup-voice.sh`), not the game's Python. `voice/` is never committed or zipped. Standard library only, Python 3.9+.

## Every update gets a new version

The owner wants every update versioned. Before handing over any change:

1. Raise `__version__` in `dm.py`. Use PATCH for fixes, MINOR for new features that keep old saves working, MAJOR for anything that breaks saves or changes how the game starts.
2. Add an entry at the top of `CHANGELOG.md`: `## [X.Y.Z] - YYYY-MM-DD`, then what changed in plain words.
3. Run `./release.sh`. It checks both, commits, tags `vX.Y.Z` and writes `../local-dungeon-master-vX.Y.Z.zip`.
4. Add the release at the top of the version list doc: https://claude.ai/artifact/QwLreZK18436X8crrttrUh

Old saves must keep loading in every release except a major one. Saved games live in `saves/` (save points in `saves/points/<adventure>/`), which git ignores.
