#!/bin/bash
# One-time setup for narration: the Dungeon Master reads the story aloud with Kokoro.
#
#   ./setup-voice.sh
#
# Kokoro needs Python 3.10 or newer, so this makes a private Python just for the voice
# (in voice/env, using uv) and downloads the Kokoro voice model (about 350 MB) into voice/.
# Nothing is installed system-wide and no admin password is needed. To remove narration,
# delete the voice folder.
#
# Written for the bash that comes with macOS (3.2).
set -eu
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

VOICE_DIR="voice"
KOKORO_PACKAGE="kokoro-onnx==0.6.1"
MODEL_BASE="${KOKORO_MODEL_BASE:-https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1}"

say() { printf '  %s\n' "$@"; }

echo
say "Setting up narration (Kokoro)"
echo

if ! command -v uv >/dev/null 2>&1; then
  say "Installing uv, a small tool that sets up Python for the voice..."
  if command -v brew >/dev/null 2>&1 && brew install uv; then
    :
  else
    curl -LsSf https://astral.sh/uv/install.sh | sh
  fi
  export PATH="$HOME/.local/bin:$PATH"
  command -v uv >/dev/null 2>&1 || { say "Couldn't install uv. See https://docs.astral.sh/uv/ and try again."; exit 1; }
fi

mkdir -p "$VOICE_DIR"
if [ ! -x "$VOICE_DIR/env/bin/python" ]; then
  say "Making a private Python 3.12 for the voice..."
  uv venv --quiet --python 3.12 "$VOICE_DIR/env"
fi
say "Installing Kokoro..."
uv pip install --quiet --python "$VOICE_DIR/env/bin/python" "$KOKORO_PACKAGE"

fetch() {  # fetch FILE: download into voice/ unless it's already there
  if [ -s "$VOICE_DIR/$1" ]; then
    say "$1 is already downloaded."
    return
  fi
  say "Downloading $1..."
  curl -L --fail --progress-bar -o "$VOICE_DIR/$1.part" "$MODEL_BASE/$1"
  mv "$VOICE_DIR/$1.part" "$VOICE_DIR/$1"
}
fetch "voices-v1.0.bin"
fetch "kokoro-v1.0.onnx"

echo
say "Testing the voice..."
"$VOICE_DIR/env/bin/python" voice.py --test
echo
say "Narration is ready. In the game, click Voice to choose the narrator or turn it off."
