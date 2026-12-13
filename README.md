# Noctalia Screenshot to Text

Select a region on a Wayland desktop and copy its text, not its image. Noctalia supplies a PNG through a pipe, Tesseract reads it locally, and `wl-copy` puts only the recognized text on the clipboard. The tool does not save a screenshot or upload anything. Your clipboard manager may retain the copied text.

## Requirements

- Noctalia 5.4.0 or newer running on a Wayland compositor that supports Noctalia screen capture
- Python 3.8 or newer
- Tesseract OCR and the language data for the languages you want
- `wl-copy` (the `wl-clipboard` package)
- Optional: `notify-send` and a notification daemon for visual feedback

Install these using your distribution's package manager. On Arch, the relevant packages are `python`, `tesseract`, `tesseract-data-eng`, `wl-clipboard`, and optionally `libnotify`. For Portuguese install `tesseract-data-por` as well. Distribution package names can differ.

## Install

Open a terminal in the extracted ZIP or cloned repository and run:

```sh
mkdir -p "$HOME/.local/bin"
install -m 755 noctalia-screenshot-to-text "$HOME/.local/bin/noctalia-screenshot-to-text"
"$HOME/.local/bin/noctalia-screenshot-to-text"
```

Select a region when the overlay opens, or press Escape to cancel. This shortcut skips Noctalia’s region confirmation step so it only sends the selected image to OCR. It does not change confirmation for your regular screenshot shortcut. English is the default. Add `--language eng+por` for English and Portuguese or run `tesseract --list-langs` to see which codes you can use. Use `--tessdata-dir` for custom language data. Set `SCREEN_OCR_LANG` or `SCREEN_OCR_TESSDATA` to change the defaults for repeated use.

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

Choose a key combination that is not already in use.

## Test without capturing your screen

```sh
"$HOME/.local/bin/noctalia-screenshot-to-text" --print-only < example.png
```

That prints the text without touching your clipboard. Empty selections or images with no readable text do not replace the clipboard. OCR works best with legible, high-contrast text. If the region picker does not open, run the launcher from a terminal to see any error returned by Noctalia.

## Uninstall

Remove the key binding you added (if any) and delete `~/.local/bin/noctalia-screenshot-to-text`. Nothing runs in the background except the desktop clipboard provider when it needs to serve copied text.
