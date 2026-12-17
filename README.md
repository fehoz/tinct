# tinct
Type a colour in any notation and tinct fills in the rest: HEX, RGB, HSL and HSV stay in step as you edit, alongside a picker and swatch history.

## Why it exists

Every design tool and half the websites on earth want colours in a different notation. A brand guide says `#3498DB`, a stylesheet wants `hsl(204, 70%, 53%)`, a game engine wants three numbers, and a paint program shows HSV sliders. Opening a heavy application just to translate between them is silly. tinct is one tiny window that does the translating and nothing else.

## Running it

Clone or download the folder, then:

```
python3 app.py
```

If you grabbed a release instead, download `tinct.pyz` from the Releases page and start it with `python3 tinct.pyz`.

You need Python 3.8 or later with Tk. The python.org installers for Windows and macOS include it. Linux distributions often package Tk separately; on apt-based systems that package is `python3-tk`. Nothing else is required.

## Using it

The window shows a big preview patch, four text fields, and a row of buttons.

1. Type in any of the four fields. As soon as the text is a valid colour, the preview and the three other fields update.
2. If what you typed is not valid yet, such as half a hex code, the status line says so and nothing else changes. Keep typing.
3. Press **Choose colour...** to open the operating system's own colour dialog. Whatever you pick lands in all four fields.
4. Press **Copy** beside a field to put exactly that text on the clipboard.
5. Press **Save swatch** to remember the current colour. Saved swatches appear as small squares at the bottom; click one to bring it back.

### Accepted formats

| Field | Example | Notes |
| --- | --- | --- |
| HEX | `#3498DB`, `3498db`, `#39d` | The hash is optional, and three-digit shorthand is expanded |
| RGB | `52, 152, 219` | Each part from 0 to 255; commas or spaces both work |
| HSL | `204, 70%, 53%` | Hue 0 to 360, then saturation and lightness as percentages |
| HSV | `204, 76%, 86%` | Hue 0 to 360, then saturation and value as percentages |

Percent signs and degree marks are optional when you type. The output always includes percent signs for the last two HSL and HSV parts.

## Keyboard

| Shortcut | Does |
| --- | --- |
| Ctrl+S | Save the current colour as a swatch |
| Ctrl+O | Open the colour chooser |

Inside a field the usual editing keys (select all, cut, paste) work as your platform provides them. Tab moves from one field to the next.

## Rounding, and why a round trip can drift

Internally tinct holds one 8-bit RGB triple. The other notations are derived from it and rounded to whole numbers. HSL and HSV with integer degrees and percents cannot represent every one of the 16.7 million RGB colours, so converting HSL to RGB and back can be off by a point.

Concretely, typing `204, 70%, 53%` into HSL produces RGB `51, 152, 219`, while the original blue is `52, 152, 219`. That is not a bug; it is the cost of whole-number HSL. If you need an exact colour, treat HEX or RGB as the source of truth.

The preview text colour flips between black and white depending on brightness, using the common weighted-luma formula, so the code stays readable on dark and light patches.

## A few worked uses

**Lightening a brand colour.** Paste the brand hex, then edit only the lightness in the HSL field, from 53 to 70 for example. The HEX field gives you a lighter tint with the same hue, ready to paste back into a stylesheet.

**Turning a stylesheet value into numbers.** Paste `hsl(204, 70%, 53%)` into the HSL field and read the RGB field for a game engine or a plotting library that expects 0 to 255 integers.

**Building a small set.** Save a handful of related colours as swatches while you try variations, then click through them to compare how the preview patch changes. The strip keeps up to 24, so older ones fall off the end.

## Where things are saved

Only the swatch list is stored, as a small JSON array of hex strings, newest first, capped at 24 entries.

- Linux and macOS: `~/.config/tinct/swatches.json`
- Windows: `%APPDATA%\tinct\swatches.json`

The file is written each time you save or clear. If it becomes unreadable, tinct starts with an empty list. "Clear history" empties it.

## What it cannot do

- **No eyedropper.** Grabbing a colour from anywhere on the screen needs platform APIs that tkinter does not expose.
- **No alpha channel.** Colours are opaque; there is no RGBA or 8-digit hex.
- **No CSS names.** `rebeccapurple` is not parsed, and values are not shown as named colours.
- **No colour spaces beyond sRGB-style maths.** There is no Lab, LCH or CMYK, and no colour management.
- **The chooser dialog is the system one.** Its look, and whether it has a custom-colour area, depends on your operating system.
- **Clipboard text only.** Other programs get plain strings. On some Linux setups the clipboard contents vanish when tinct exits unless a clipboard manager is running.

## Questions

**Why does the HSL field show 0 for hue on greys?**
Greys have no meaningful hue, so the standard conversion reports zero.

**Can I paste `rgb(52, 152, 219)` from a stylesheet?**
Yes. Only the three numbers are read, so the surrounding word and brackets are ignored.

**Is the swatch strip sorted?**
Newest first. Saving a colour you already have moves it to the front instead of duplicating it.

## Ideas for later

- Contrast ratio against a second colour
- Eight-digit hex with alpha
- Keyboard nudging of individual channels with the arrow keys

## License

Released under the MIT licence; the licence text ships separately.
