# VOD-CLI ▶️

A terminal-based Twitch browser that lets you search channels, browse your followed live streams, and open the Twitch popout player — all without leaving your keyboard.

## Features

- **Animated TUI** — color-cycling logo with a shooting star, built with [Rich](https://github.com/Textualize/rich)
- **Twitch Search** — search for channels and pick live ones from a scrollable list
- **Your Subs (Follows)** — shows live streams from channels you follow
- **I'm feeling lucky** — opens a random live channel immediately
- **Popout player** — opens `player.twitch.tv` in your browser in a separate window
- **Device-code auth** — one-time Twitch login via browser, token cached locally

## Requirements

- Python 3.13+
- Windows (uses `msvcrt` for keyboard input)

## Installation

```bash
git clone https://github.com/yourname/vod-cli
cd vod-cli
python -m venv .venv
.venv\Scripts\activate
pip install rich
```

## Usage

```bash
python main.py
```

On first run, you'll be asked to authorize the app with Twitch:

1. A device code is displayed in the terminal
2. Go to `https://www.twitch.tv/activate` and enter the code
3. Authorize in your browser — the CLI picks up the token automatically

The token is saved to `%APPDATA%/vod-cli/token.json` and refreshed automatically.

## Project Structure

```
vod-cli/
├── main.py                    # Entry point
├── vod_cli/
│   ├── app.py                 # Main application flow
│   ├── engine/
│   │   ├── engine.py          # Render loop (Rich Live + FPS control)
│   │   ├── _input.py          # Background threaded key reader
│   │   ├── exceptions.py      # NavigatedBack exception
│   │   └── __init__.py
│   ├── components/
│   │   ├── logo.py            # ASCII logo with gradient + star animation
│   │   ├── menu.py            # Menu render helper
│   │   ├── picker.py          # Scrollable list with arrow-key navigation
│   │   └── __init__.py
│   ├── windows/
│   │   ├── start_menu.py      # Start screen scene
│   │   ├── twitch_menu.py     # Twitch sub-menu scene
│   │   └── __init__.py
│   └── twitch/
│       ├── auth.py            # Device-code flow + token management
│       ├── api.py             # Twitch Helix API wrapper
│       └── __init__.py
└── .gitignore
```

## Twitch API

This tool uses the [Twitch Helix API](https://dev.twitch.tv/docs/api/reference/). It registers as a **public** OAuth 2.0 client, so no client secret is needed. The device-code grant flow requests the following scopes:

- `user:read:follows` — to list live streams from followed channels
