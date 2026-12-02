# Claude usage meter (SwiftBar)

Menu bar ring that shows the share of the Claude 5-hour usage window that is left.

- `claude-5h.5m.py`: SwiftBar plugin, runs every 5 minutes. Reads the Claude Code token from the Keychain at run time (no token is stored here).
- `.meter.swift`: draws the ring. Build it with `swiftc -O .meter.swift -o .meter`.

Setup: install SwiftBar (`brew install --cask swiftbar`), set its plugin folder to this folder, build `.meter`.
