# Noctalia Screenshot to Text

Select a region on a Wayland desktop and copy its text, not its image. Noctalia supplies a PNG through a pipe, Tesseract reads it locally, and `wl-copy` puts only the recognized text on the clipboard. The tool does not save a screenshot or upload anything. Your clipboard manager may retain the copied text.

## Requirements

- Noctalia running on Wayland, with support for `noctalia msg screenshot-region --pipe-command`
- Python 3.8 or newer
- Tesseract OCR and the language data for the languages you want
- `wl-copy` (the `wl-clipboard` package)
- Optional: `notify-send` and a notification daemon for visual feedback

Install these using your distribution's package manager. On Arch, the relevant packages are `python`, `tesseract`, `tesseract-data-eng`, `wl-clipboard`, and optionally `libnotify`. For Portuguese install `tesseract-data-por` as well. Distribution package names can differ. This repository does not bundle Noctalia, OCR language data, or icons.

## Install

Open a terminal in the extracted ZIP or cloned repository and run:

```sh
mkdir -p "$HOME/.local/bin"
install -m 755 noctalia-screenshot-to-text "$HOME/.local/bin/noctalia-screenshot-to-text"
"$HOME/.local/bin/noctalia-screenshot-to-text"
```

Select a region when the overlay opens, or press Escape to cancel. English is the default. Add `--language eng+por` for English and Portuguese or run `tesseract --list-langs` to see which codes you can use. An optional `--tessdata-dir` works with custom language data.

## Add a keyboard shortcut (optional)

You can bind the full executable path to any unused shortcut in your Wayland compositor. For example, on Hyprland with a Lua config:

```lua
hl.bind("SUPER + SHIFT + Print", hl.dsp.exec_cmd(
    '"$HOME/.local/bin/noctalia-screenshot-to-text"'
), { description = "Copy text from a screen region" })
```

For a Hyprland config using the older `hyprland.conf` format:

```ini
bind = SUPER SHIFT, Print, exec, "$HOME/.local/bin/noctalia-screenshot-to-text"
```

Keep your existing plain Print key binding. Check that the chosen shortcut is not already in use.

## Test without capturing your screen

```sh
"$HOME/.local/bin/noctalia-screenshot-to-text" --print-only < example.png
```

That prints the text without touching your clipboard. Empty selections or images with no readable text do not replace the clipboard. OCR works best with legible, high-contrast text.

## Uninstall

Remove the key binding you added (if any) and delete `~/.local/bin/noctalia-screenshot-to-text`. Nothing runs in the background except the desktop clipboard provider when it needs to serve copied text.
