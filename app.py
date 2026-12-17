"""tinct - a colour picker and converter with live HEX, RGB, HSL and HSV fields."""
import colorsys
import json
import os
import re
import tkinter as tk
from tkinter import ttk, colorchooser

MAX_SWATCHES = 24


def config_dir(name="tinct"):
    """Return (and create) the per-user settings directory for this app."""
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, name)
    os.makedirs(path, exist_ok=True)
    return path


def parse_hex(text):
    """'#abc', 'abc', '#aabbcc' -> (r, g, b) or None."""
    t = text.strip().lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{3}", t):
        t = "".join(c * 2 for c in t)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", t):
        return None
    return tuple(int(t[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(rgb):
    return "#%02X%02X%02X" % tuple(rgb)


def rgb_to_hsl(rgb):
    h, l, s = colorsys.rgb_to_hls(*[c / 255.0 for c in rgb])
    return (round(h * 360) % 360, round(s * 100), round(l * 100))


def hsl_to_rgb(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360.0, l / 100.0, s / 100.0)
    return tuple(round(c * 255) for c in (r, g, b))


def rgb_to_hsv(rgb):
    h, s, v = colorsys.rgb_to_hsv(*[c / 255.0 for c in rgb])
    return (round(h * 360) % 360, round(s * 100), round(v * 100))


def hsv_to_rgb(h, s, v):
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360.0, s / 100.0, v / 100.0)
    return tuple(round(c * 255) for c in (r, g, b))


def parse_triple(text, limits):
    """Parse 'a, b, c' (commas or spaces, optional % or deg) within limits."""
    nums = re.findall(r"-?\d+(?:\.\d+)?", text)
    if len(nums) != 3:
        return None
    vals = [float(n) for n in nums]
    if any(not 0 <= v <= m for v, m in zip(vals, limits)):
        return None
    return vals


def text_colour(rgb):
    """Black or white, whichever is readable on this background."""
    r, g, b = rgb
    return "#000000" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#FFFFFF"


class Tinct:
    # (field key, label shown beside the entry)
    FIELDS = (("hex", "HEX"), ("rgb", "RGB"), ("hsl", "HSL"), ("hsv", "HSV"))

    def __init__(self, root):
        self.root = root
        root.title("tinct")
        self.history_file = os.path.join(config_dir(), "swatches.json")
        self.rgb = (52, 152, 219)
        self.vars = {k: tk.StringVar() for k, _ in self.FIELDS}
        self.busy = False
        self.history = self._load_history()
        self._build()
        self.set_rgb(self.rgb)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def _build(self):
        frm = ttk.Frame(self.root, padding=10)
        frm.pack(fill="both", expand=True)
        self.preview = tk.Label(frm, text="", width=34, height=5, relief="sunken")
        self.preview.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 8))
        for i, (key, label) in enumerate(self.FIELDS, start=1):
            ttk.Label(frm, text=label, width=5).grid(row=i, column=0, sticky="w", pady=2)
            ent = ttk.Entry(frm, textvariable=self.vars[key], width=24)
            ent.grid(row=i, column=1, sticky="ew", pady=2)
            ent.bind("<KeyRelease>", lambda e, k=key: self.on_edit(k))
            ttk.Button(frm, text="Copy", width=6,
                       command=lambda k=key: self.copy(k)).grid(row=i, column=2, padx=(4, 0))
        row = ttk.Frame(frm)
        row.grid(row=5, column=0, columnspan=3, sticky="ew", pady=8)
        ttk.Button(row, text="Choose colour...", command=self.choose).pack(side="left")
        ttk.Button(row, text="Save swatch", command=self.save_swatch).pack(side="left", padx=4)
        ttk.Button(row, text="Clear history", command=self.clear_history).pack(side="right")
        self.status = tk.StringVar(value="Type in any field; the others follow.")
        ttk.Label(frm, textvariable=self.status).grid(row=6, column=0, columnspan=3, sticky="w")
        self.strip = ttk.Frame(frm)
        self.strip.grid(row=7, column=0, columnspan=3, sticky="ew", pady=(8, 0))
        frm.columnconfigure(1, weight=1)
        self.root.bind("<Control-s>", lambda e: self.save_swatch())
        self.root.bind("<Control-o>", lambda e: self.choose())
        self.draw_strip()

    def set_rgb(self, rgb, source=None):
        self.rgb = tuple(max(0, min(255, int(c))) for c in rgb)
        h, s, l = rgb_to_hsl(self.rgb)
        hh, ss, vv = rgb_to_hsv(self.rgb)
        texts = {"hex": to_hex(self.rgb), "rgb": "%d, %d, %d" % self.rgb,
                 "hsl": "%d, %d%%, %d%%" % (h, s, l), "hsv": "%d, %d%%, %d%%" % (hh, ss, vv)}
        for key, text in texts.items():
            if key != source:
                self.vars[key].set(text)
        self.preview.config(bg=to_hex(self.rgb), fg=text_colour(self.rgb), text=to_hex(self.rgb))

    def on_edit(self, key):
        text = self.vars[key].get()
        rgb = None
        if key == "hex":
            rgb = parse_hex(text)
        elif key == "rgb":
            v = parse_triple(text, (255, 255, 255))
            rgb = tuple(round(x) for x in v) if v else None
        elif key == "hsl":
            v = parse_triple(text, (360, 100, 100))
            rgb = hsl_to_rgb(*v) if v else None
        elif key == "hsv":
            v = parse_triple(text, (360, 100, 100))
            rgb = hsv_to_rgb(*v) if v else None
        if rgb is None:
            self.status.set("Not a valid %s value yet." % key.upper())
        else:
            self.status.set("OK")
            self.set_rgb(rgb, source=key)

    def choose(self):
        picked = colorchooser.askcolor(color=to_hex(self.rgb), parent=self.root)
        if picked and picked[0]:
            self.set_rgb(picked[0])

    def copy(self, key):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.vars[key].get())
        self.status.set("Copied %s to the clipboard." % key.upper())

    def _load_history(self):
        try:
            with open(self.history_file) as fh:
                items = json.load(fh)
            return [h for h in items if parse_hex(str(h))][:MAX_SWATCHES]
        except (OSError, ValueError):
            return []

    def _write_history(self):
        try:
            with open(self.history_file, "w") as fh:
                json.dump(self.history, fh)
        except OSError:
            self.status.set("Could not write the swatch file.")

    def save_swatch(self):
        hexval = to_hex(self.rgb)
        if hexval in self.history:
            self.history.remove(hexval)
        self.history.insert(0, hexval)
        del self.history[MAX_SWATCHES:]
        self._write_history()
        self.draw_strip()
        self.status.set("Saved %s." % hexval)

    def clear_history(self):
        self.history = []
        self._write_history()
        self.draw_strip()

    def draw_strip(self):
        for child in self.strip.winfo_children():
            child.destroy()
        for i, hexval in enumerate(self.history):
            sw = tk.Label(self.strip, bg=hexval, width=3, height=1, relief="raised", cursor="hand2")
            sw.grid(row=i // 8, column=i % 8, padx=1, pady=1)
            sw.bind("<Button-1>", lambda e, h=hexval: self.set_rgb(parse_hex(h)))

    def close(self):
        self.root.destroy()


def main():
    root = tk.Tk()
    Tinct(root)
    root.mainloop()


if __name__ == "__main__":
    main()
