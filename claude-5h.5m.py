#!/usr/bin/python3
# <xbar.title>Claude 5-hour window</xbar.title>
# <xbar.desc>Shows how much of your Claude 5-hour usage window is left, as an orange ring next to a percent.</xbar.desc>
# <swiftbar.hideAbout>true</swiftbar.hideAbout>
# <swiftbar.hideRunInTerminal>true</swiftbar.hideRunInTerminal>
# <swiftbar.hideDisablePlugin>true</swiftbar.hideDisablePlugin>
#
# How it works
#   1. Reads your Claude Code sign-in token from the macOS Keychain (read only).
#   2. Asks Anthropic's usage endpoint (the same one /usage in Claude Code uses).
#   3. Shows the percent LEFT in your 5-hour window with an orange ring.
#
# The file name ends in ".5m.py", so SwiftBar runs it every 5 minutes.
# The script only calls the network every FETCH_EVERY_SECONDS. Between calls it
# uses a saved copy, so it does not hit the endpoint's rate limit.
#
# The ring is drawn by a small helper, ".meter", built from meter.swift by install.sh
# and kept next to this file. If the helper is missing, a plain bar is shown instead.

import datetime
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request

# ---- Settings you can change ------------------------------------------------
SHOW = "percent"          # "percent" -> 62%   "time" -> 2h14m   "both" -> 62% 2h14m
FETCH_EVERY_SECONDS = 300 # keep this at 5 minutes or more; the endpoint rate-limits hard
TEXT_COLOR = "white"      # "white" or "black": match the other text in your menu bar (it depends on your wallpaper)
LOW_PERCENT = 15          # fallback bar only: at or below this percent left, the fill turns red
FILL_COLOR = (217, 119, 87)  # Anthropic orange (#D97757)
LOW_COLOR = (229, 72, 77)    # red for "almost out"
# -----------------------------------------------------------------------------

URL = "https://api.anthropic.com/api/oauth/usage"
CACHE = os.path.expanduser("~/Library/Caches/claude-5h-swiftbar.json")
USAGE_PAGE = "https://claude.ai/settings/usage"


def get_token():
    r = subprocess.run(
        ["/usr/bin/security", "find-generic-password", "-s", "Claude Code-credentials", "-w"],
        capture_output=True, text=True,
    )
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)["claudeAiOauth"]["accessToken"]
    except (ValueError, KeyError, TypeError):
        return None


def fetch(token):
    req = urllib.request.Request(URL, headers={
        "Authorization": "Bearer " + token,
        "anthropic-beta": "oauth-2025-04-20",
        "Accept": "application/json",
        "User-Agent": "claude-5h-swiftbar/1.0",
    })
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.load(resp)


def load_cache():
    try:
        with open(CACHE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def save_cache(data):
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "w") as f:
            json.dump({"fetched_at": time.time(), "data": data}, f)
    except OSError:
        pass


def parse_time(s):
    # Handles "Z", and any number of fractional-second digits (Python 3.9 is strict).
    s = s.replace("Z", "+00:00")
    s = re.sub(r"\.(\d+)", lambda m: "." + (m.group(1) + "000000")[:6], s)
    return datetime.datetime.fromisoformat(s)


def meter_png(left):
    """Draw a small rounded rectangle that fills from the left, and return it as base64 PNG.
    Drawn at 2x and marked 144 dpi, so it stays sharp on Retina screens."""
    import base64, struct, zlib
    W, H, R = 40, 18, 4                      # pixels at 2x -> 20 x 9 points
    fill_rgb = LOW_COLOR if left <= LOW_PERCENT else FILL_COLOR
    edge = (142, 142, 147, 255)              # neutral gray outline, works in light and dark
    fill = fill_rgb + (255,)
    clear = (0, 0, 0, 0)
    inner_w = W - 6
    filled = round(inner_w * left / 100)

    def inside_rounded(x, y, w, h, r):
        cx = min(max(x, r), w - 1 - r)
        cy = min(max(y, r), h - 1 - r)
        return (x - cx) ** 2 + (y - cy) ** 2 <= r * r

    rows = []
    for y in range(H):
        row = bytearray([0])
        for x in range(W):
            if not inside_rounded(x, y, W, H, R):
                px = clear
            elif not inside_rounded(x - 2, y - 2, W - 4, H - 4, R - 2) or x < 2 or y < 2:
                px = edge
            elif 3 <= x < 3 + filled and 3 <= y < H - 3:
                px = fill
            else:
                px = clear
            row += bytes(px)
        rows.append(bytes(row))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
    png += chunk(b"pHYs", struct.pack(">IIB", 5669, 5669, 1))   # 144 dpi = Retina 2x
    png += chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
    png += chunk(b"IEND", b"")
    return base64.b64encode(png).decode()


def meter_battery(left):
    """Percent text + progress ring in one image, drawn by the Swift helper (.meter)."""
    helper = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".meter")
    if not os.access(helper, os.X_OK):
        return None
    r = subprocess.run([helper, str(left), TEXT_COLOR], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def fmt_span(seconds):
    seconds = max(0, int(seconds))
    h, m = divmod(seconds // 60, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m"


def main():
    cache = load_cache()
    note = None
    force = os.environ.get("CLAUDE5H_FORCE") == "1"
    stale = cache is None or force or time.time() - cache.get("fetched_at", 0) > FETCH_EVERY_SECONDS

    if stale:
        token = get_token()
        if token is None:
            note = "No Claude Code sign-in found in Keychain. Open Claude Code and sign in."
        else:
            try:
                data = fetch(token)
                save_cache(data)
                cache = {"fetched_at": time.time(), "data": data}
            except urllib.error.HTTPError as e:
                if e.code == 401:
                    note = "Sign-in expired. Open Claude Code once to refresh it."
                elif e.code == 429:
                    note = "Rate limited. Showing the last saved value."
                else:
                    note = f"Usage endpoint error {e.code}."
            except Exception as e:  # network down, bad JSON, and so on
                note = f"Could not reach the usage endpoint ({type(e).__name__})."

    if cache is None:
        print(f"? | image={meter_png(0)}")
        print("---")
        print(note or "No data yet.")
        print(f"Open usage page | href={USAGE_PAGE}")
        return

    five = (cache.get("data") or {}).get("five_hour") or {}
    used = float(five.get("utilization") or 0)
    left = max(0, min(100, round(100 - used)))

    reset_txt, span_txt = "No active window (full)", ""
    if five.get("resets_at"):
        reset_at = parse_time(five["resets_at"]).astimezone()
        secs = (reset_at - datetime.datetime.now().astimezone()).total_seconds()
        if secs > 0:
            span_txt = fmt_span(secs)
            reset_txt = f"Resets in {span_txt} (at {reset_at.strftime('%-I:%M %p')})"
        else:
            left, reset_txt = 100, "Window has reset"

    if SHOW == "time" and span_txt:
        label = span_txt
    elif SHOW == "both" and span_txt:
        label = f"{left}% {span_txt}"
    else:
        label = f"{left}%"

    img = meter_battery(left) if SHOW == "percent" else None
    if img:
        print(f" | image={img}")
    else:
        print(f"{label} | image={meter_png(left)}")
    print("---")
    print(f"Claude 5-hour window: {left}% left")
    print(reset_txt)
    age = int(time.time() - cache.get("fetched_at", 0))
    print(f"Updated {fmt_span(age)} ago | size=11")
    if note:
        print(f"{note} | size=11")
    print("---")
    print(f"Refresh now | bash=/usr/bin/env param1=CLAUDE5H_FORCE=1 param2={os.path.abspath(__file__)} terminal=false refresh=true")
    print(f"Open usage page | href={USAGE_PAGE}")


if __name__ == "__main__":
    main()
