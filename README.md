# Claude usage meter for the Mac menu bar

A small meter in your Mac menu bar that shows how much of your Claude 5-hour usage window is left: a percent and an orange ring. Click it to see when the window resets.

![The meter in the menu bar: "96%" and an orange ring, at the far left](screenshot.png)

*At the far left: 96% of the 5-hour window is left. The orange ring empties as you use it.*

It uses the same usage data that the `/usage` command in Claude Code shows.

## What you need

- A Mac.
- Claude Code, installed and signed in with a Claude Pro or Max account. (It reads your Claude Code sign-in from the Mac Keychain. An API key sign-in does not work.)
- [SwiftBar](https://swiftbar.app), a free app that puts scripts in the menu bar. The installer gets it for you if you have Homebrew.

## Install

```bash
git clone https://github.com/cameronha/claude-usage-menubar.git
cd claude-usage-menubar
./install.sh
```

The meter shows up in the menu bar in a few seconds. To move it, hold Command and drag it.

### Or give it to your agent

Paste this into Claude Code (or any coding agent on your Mac):

> Install the Claude usage menu bar meter from https://github.com/cameronha/claude-usage-menubar. Clone it, read the README and install.sh, then run ./install.sh. If it stops, fix what it asks for (Command Line Tools, SwiftBar) and run it again. When it is done, check that SwiftBar is running and tell me what to look for in the menu bar.

## Settings

Open `claude-5h.5m.py` in your SwiftBar plugin folder (the installer prints where it is). The settings are at the top:

- `TEXT_COLOR`: `"white"` or `"black"`. Pick the one that matches the other text in your menu bar. It depends on your wallpaper.
- `SHOW`: `"percent"` (the ring), `"time"` (time until reset), or `"both"`.
- `FETCH_EVERY_SECONDS`: how often to ask for new numbers. Keep it at 300 or more. The endpoint blocks you if you ask too often.

After a change, click the meter and choose **Refresh now**.

## Starting and stopping

- **Start:** open the SwiftBar app (Command+Space, type "SwiftBar", Return). It has no window. The meter just appears.
- **Stop:** click the meter, then quit SwiftBar.
- **Start with the Mac:** turn on "Launch at Login" in SwiftBar's settings.

## How it works

- `claude-5h.5m.py` is the SwiftBar plugin. The `5m` in the name makes SwiftBar run it every 5 minutes.
- It reads your Claude Code sign-in token from the Keychain, asks `https://api.anthropic.com/api/oauth/usage` for your numbers, and saves a copy in `~/Library/Caches/claude-5h-swiftbar.json`.
- Your token is only sent to Anthropic. It is never written to a file.
- `meter.swift` draws the percent and the ring as one image. `install.sh` builds it into a hidden file, `.meter`, in the plugin folder.

**Note:** the usage endpoint is not a public, documented API. Anthropic can change it at any time. If the meter shows an error, that is the first thing to check.

## Uninstall

Delete `claude-5h.5m.py` and `.meter` from your SwiftBar plugin folder. Remove SwiftBar too if you do not use it for anything else (`brew uninstall --cask swiftbar`).

## License

MIT
