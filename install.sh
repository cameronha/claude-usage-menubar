#!/bin/bash
# Installs the Claude usage meter into SwiftBar's plugin folder.
# Safe to run again: it replaces the plugin and rebuilds the ring helper.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
PLUGIN="claude-5h.5m.py"

[ "$(uname)" = "Darwin" ] || { echo "This only works on macOS."; exit 1; }

# 1. Swift compiler (comes with Apple's Command Line Tools)
if ! xcrun --find swiftc >/dev/null 2>&1; then
  echo "Apple's Command Line Tools are missing. Starting the installer now."
  echo "When it finishes, run ./install.sh again."
  xcode-select --install || true
  exit 1
fi

# 2. SwiftBar (the app that puts scripts in the menu bar)
if [ ! -d "/Applications/SwiftBar.app" ]; then
  if command -v brew >/dev/null 2>&1; then
    echo "Installing SwiftBar with Homebrew..."
    brew install --cask swiftbar
  else
    echo "SwiftBar is not installed. Get it from https://swiftbar.app (or install Homebrew), then run ./install.sh again."
    exit 1
  fi
fi

# 3. Plugin folder: use SwiftBar's folder if one is set, otherwise ~/SwiftBar
DIR="$(defaults read com.ameba.SwiftBar PluginDirectory 2>/dev/null || true)"
if [ -z "$DIR" ]; then
  DIR="$HOME/SwiftBar"
  defaults write com.ameba.SwiftBar PluginDirectory "$DIR"
fi
mkdir -p "$DIR"

# 4. Copy the plugin and build the ring helper next to it
cp "$HERE/$PLUGIN" "$DIR/$PLUGIN"
chmod +x "$DIR/$PLUGIN"
echo "Building the ring helper..."
xcrun swiftc -O "$HERE/meter.swift" -o "$DIR/.meter"

# 5. Start SwiftBar (or refresh it if it is already running)
if pgrep -xq SwiftBar; then
  open -g "swiftbar://refreshallplugins"
else
  open -g -a SwiftBar
fi

echo
echo "Done. The meter is in your menu bar: percent left + an orange ring."
echo "Plugin folder: $DIR"
echo "If the ring shows '?', open Claude Code and sign in, then click the ring and choose Refresh now."
echo "If the percent text is hard to read, set TEXT_COLOR to \"black\" in $DIR/$PLUGIN."
