#!/usr/bin/env python3
"""Draw one SVG per used layer of silakka54.vil into img/.

Standard library only. Usage: python3 scripts/draw.py

Key positions come from the Vial definition of the board (vial-kb/vial-qmk,
keyboards/silakka54/keymaps/vial/vial.json, a KLE layout in key units):
staggered columns and a lowered thumb cluster. The right half is the left one
mirrored.
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIL = ROOT / "silakka54.vil"
OUT = ROOT / "img"

# Names are shown in the image titles; edit them when the layers change purpose.
LAYER_NAMES = {0: "Base · QWERTY",
               1: "Layer 1 · numpad, brackets, media",
               2: "Layer 2 · arrows, F-keys, mouse"}

# --- geometry --------------------------------------------------------------
PITCH, KEY, RADIUS = 64, 58, 9
MARGIN, TITLE_H = 28, 64

# Left half, in key units: how far each column sits below the top row, and the
# x and y of the three thumb keys (matrix columns 3..5 of row 4).
STAGGER = [0.25, 0.25, 0.0, 0.0, 0.25, 0.5]
THUMB_X = {3: 2.75, 4: 3.75, 5: 5.0}
THUMB_Y = 4.75
WIDTH_U = 13.25


def position(row, col):
    """Matrix (row, col) -> (x, y) of the key in key units."""
    r = row % 5
    x, y = (col, r + STAGGER[col]) if r < 4 else (THUMB_X[col], THUMB_Y)
    return (x if row < 5 else WIDTH_U - 1 - x), y


# --- labels ----------------------------------------------------------------
SYMBOLS = {
    "KC_MINUS": "-", "KC_EQUAL": "=", "KC_LBRACKET": "[", "KC_RBRACKET": "]",
    "KC_BSLASH": "\\", "KC_SCOLON": ";", "KC_QUOTE": "'", "KC_GRAVE": "`",
    "KC_COMMA": ",", "KC_DOT": ".", "KC_SLASH": "/",
}
NAMED = {
    "KC_ESCAPE": "Esc", "KC_TAB": "Tab", "KC_SPACE": "Space", "KC_BSPACE": "Bksp",
    "KC_ENTER": "Enter", "KC_DELETE": "Del",
    "KC_LSHIFT": "Shift", "KC_RSHIFT": "Shift", "KC_LCTRL": "Ctrl", "KC_RCTRL": "Ctrl",
    "KC_LALT": "Alt", "KC_RALT": "Alt", "KC_LGUI": "Cmd",
    "KC_HOME": "Home", "KC_END": "End", "KC_PGUP": "PgUp", "KC_PGDOWN": "PgDn",
    "KC_LEFT": "←", "KC_RIGHT": "→", "KC_UP": "↑", "KC_DOWN": "↓",
    "KC_BRIU": "Bri+", "KC_BRID": "Bri-", "KC_VOLU": "Vol+", "KC_VOLD": "Vol-",
    "KC_MUTE": "Mute", "KC_MRWD": "Prev", "KC_MPLY": "Play", "KC_MFFD": "Next",
    "KC_BTN1": "LMB", "KC_BTN2": "RMB",
    "KC_MS_U": "Ms↑", "KC_MS_D": "Ms↓", "KC_MS_L": "Ms←", "KC_MS_R": "Ms→",
    "QK_CAPS_WORD_TOGGLE": "Caps Word",
}
SHIFTED = {"`": "~", "\\": "|", "[": "{", "]": "}"}
MODS = {"LSFT": "Sh", "LCTL": "Ctl", "LALT": "Alt", "LGUI": "Cmd",
        "RSFT": "Sh", "RCTL": "Ctl", "RALT": "Alt",
        "LSA": "Sh+Alt", "SGUI": "Sh+Cmd"}
HOLD_NAMES = {"LSFT_T": "Shift", "RSFT_T": "Shift", "LCTL_T": "Ctrl", "RCTL_T": "Ctrl",
              "LALT_T": "Alt", "RALT_T": "Alt", "LGUI_T": "Cmd", "RGUI_T": "Cmd"}
# Alt chords that type a bracket while the Russian layout is active (macOS).
RUSSIAN_BRACKETS = {"LALT(KC_GRAVE)": "[", "LSA(KC_GRAVE)": "]", "LSA(KC_9)": "{", "LSA(KC_0)": "}"}
# What a combo's output is on the Russian layout.
COMBO_NOTES = {"KC_RBRACKET": "ъ on the Russian layout"}
# Footnotes for keys whose chord is not obvious from the legend.
KEY_NOTES = {"0xb21": "4 with Ctl+Sh+Cmd: macOS screenshot of an area, copied to the clipboard"}
QMK_MOD_BITS =((0x0100, "Ctl"), (0x0200, "Sh"), (0x0400, "Alt"), (0x0800, "Cmd"))


def basic(code):
    """A plain keycode -> its legend."""
    if code in SYMBOLS:
        return SYMBOLS[code]
    if code in NAMED:
        return NAMED[code]
    name = code.removeprefix("KC_").removeprefix("KP_")
    if len(name) == 1 or (name.startswith("F") and name[1:].isdigit()):
        return name
    raise ValueError(f"no legend for keycode {code}")


def legend(code):
    """Vial keycode -> (tap legend, hold legend, kind). kind: key | layer | chord | trans | empty."""
    if code == "KC_NO":
        return "", "", "empty"
    if code == "KC_TRNS":
        return "", "", "trans"
    if code in RUSSIAN_BRACKETS:
        return RUSSIAN_BRACKETS[code], "RU", "russian"
    if code.startswith("0x"):
        value = int(code, 16)
        mods = "+".join(word for bit, word in QMK_MOD_BITS if value & bit)
        return basic_by_usage(value & 0xFF), mods, "chord"
    if code == "KC_LSPO":
        return "(", "Shift", "key"
    if code == "KC_RSPC":
        return ")", "Shift", "key"
    if code.startswith("MO("):
        return "", "L" + code[3:-1], "layer"
    if code.startswith("LT") and "(" in code:
        layer, inner = code[2:].split("(", 1)
        return basic(inner[:-1]), "L" + layer, "layer"
    if "(" in code:
        head, inner = code.split("(", 1)
        inner = inner[:-1]
        if head in HOLD_NAMES:
            return basic(inner), HOLD_NAMES[head], "key"
        if head == "HYPR" and inner == "KC_NO":
            return "Hyper", "", "key"
        base = basic(inner)
        if head == "LSFT" and base in SHIFTED:
            return SHIFTED[base], "", "key"
        return base, MODS[head], "chord"
    return basic(code), "", "key"


def basic_by_usage(usage):
    """HID usage of a letter or digit key (0x04..0x27) -> its legend."""
    if 0x04 <= usage <= 0x1D:
        return chr(ord("A") + usage - 0x04)
    if 0x1E <= usage <= 0x27:
        return "1234567890"[usage - 0x1E]
    raise ValueError(f"no legend for HID usage {usage:#x}")


# --- drawing ---------------------------------------------------------------
BG, KEYFILL, DIM, TEXT = "#282828", "#3c3836", "#32302f", "#ebdbb2"
HOLD, ACCENT, COMBO, MUTED = "#83a598", "#fabd2f", "#b8bb26", "#a89984"
CHORD = "#d3869b"
FONT = "Menlo, 'DejaVu Sans Mono', Consolas, monospace"


def text(x, y, s, size, fill=TEXT, weight="normal", anchor="middle"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{html.escape(s)}</text>')


def tap_size(s):
    return 22 if len(s) == 1 else 14 if len(s) <= 5 else 11


def key_svg(x, y, tap, hold, kind, layer_key=False, badge=None):
    left, top = MARGIN + x * PITCH, MARGIN + TITLE_H + y * PITCH
    cx, cy = left + KEY / 2, top + KEY / 2
    fill = DIM if kind in ("trans", "empty") else KEYFILL
    stroke = f' stroke="{ACCENT}" stroke-width="3"' if layer_key else ""
    parts = [f'<rect x="{left}" y="{top}" width="{KEY}" height="{KEY}" rx="{RADIUS}" fill="{fill}"{stroke}/>']
    if tap and hold:
        parts.append(text(cx, cy + 2, tap, tap_size(tap)))
        chord = kind in ("chord", "russian")
        parts.append(text(cx, top + KEY - 8, hold, 9 if chord else 10, CHORD if chord else HOLD))
    elif tap:
        parts.append(text(cx, cy + tap_size(tap) / 3, tap, tap_size(tap)))
    elif hold:
        parts.append(text(cx, cy + 5, hold, 15, ACCENT if kind == "layer" else HOLD, "bold"))
    if layer_key and not (tap or hold):
        parts.append(text(cx, cy + 4, "hold", 12, ACCENT))
    if badge:
        bx, by = left + KEY - 10, top + 10
        parts.append(f'<circle cx="{bx}" cy="{by}" r="8" fill="{COMBO}"/>')
        parts.append(text(bx, by + 4, str(badge), 11, BG, "bold"))
    return "\n".join(parts)


def grid(vil, layer):
    """{(x, y): keycode} for one layer."""
    cells = {}
    for row, cols in enumerate(vil["layout"][layer]):
        for col, code in enumerate(cols):
            if code != -1:
                cells[position(row, col)] = code
    return cells


def draw_layer(vil, layer, layer_keys, combos):
    cells = grid(vil, layer)
    base = grid(vil, 0)
    badges = {}
    if layer == 0:
        by_code = {code: pos for pos, code in base.items()}
        for number, combo in enumerate(combos, 1):
            for code in combo[:4]:
                if code != "KC_NO":
                    badges[by_code[code]] = number

    width = round(MARGIN * 2 + WIDTH_U * PITCH - (PITCH - KEY))
    legends = [f"{n}  {' + '.join(legend(c)[0] for c in combo[:4] if c != 'KC_NO')}  →  {legend(combo[4])[0]}"
               + (f"  ({COMBO_NOTES[combo[4]]})" if combo[4] in COMBO_NOTES else "")
               for n, combo in enumerate(combos, 1)] if layer == 0 else []
    notes = []
    if layer != 0:
        kinds = {legend(code)[2] for code in cells.values()}
        if "chord" in kinds:
            notes.append("pink under a key: modifiers sent together with it")
        if "russian" in kinds:
            notes.append("RU: types this bracket while the Russian layout is active")
        notes += [KEY_NOTES[code] for code in cells.values() if code in KEY_NOTES]
    foot = round(MARGIN + TITLE_H + THUMB_Y * PITCH + KEY + 28)
    height = foot + (40 if layer == 0 else 12 + 20 * len(notes)) + MARGIN

    title = LAYER_NAMES.get(layer, f"Layer {layer}")
    how = "default" if layer == 0 else "hold the " + layer_keys[layer] + " thumb key"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
           f'<rect width="{width}" height="{height}" rx="14" fill="{BG}"/>',
           text(MARGIN, MARGIN + 22, title, 22, TEXT, "bold", "start"),
           text(MARGIN, MARGIN + 44, how, 13, MUTED, anchor="start")]
    for (x, y), code in sorted(cells.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        tap, hold, kind = legend(code)
        is_layer_key = layer != 0 and base[(x, y)] == f"MO({layer})"
        out.append(key_svg(x, y, tap, hold, kind, is_layer_key, badges.get((x, y))))
    if layer == 0:
        out.append(text(MARGIN, foot + 12, "combos (press both at once)", 12, MUTED, anchor="start"))
        x = MARGIN
        for line in legends:
            out.append(text(x, foot + 40, line, 15, COMBO, anchor="start"))
            x += len(line) * 9 + 36  # 9 px per glyph at font-size 15, plus a gap
    else:
        out.append(text(MARGIN, foot + 12, "dimmed keys fall through to the base layer", 12, MUTED, anchor="start"))
        for i, note in enumerate(notes):
            out.append(text(MARGIN, foot + 32 + i * 20, note, 12, CHORD, anchor="start"))
    out.append("</svg>")
    return "\n".join(out)


def main():
    vil = json.loads(VIL.read_text())
    base = grid(vil, 0)
    layer_keys = {}
    for (x, _), code in base.items():
        if code.startswith("MO(") or code.startswith("LT"):
            layer_keys[int(code[3:-1]) if code.startswith("MO(") else int(code[2])] = "left" if x < 6 else "right"
    combos = [c for c in vil["combo"] if c[0] != "KC_NO"]
    OUT.mkdir(exist_ok=True)
    for layer, rows in enumerate(vil["layout"]):
        used = any(code not in (-1, "KC_TRNS") for cols in rows for code in cols)
        if not used:
            continue
        path = OUT / f"layer{layer}.svg"
        path.write_text(draw_layer(vil, layer, layer_keys, combos) + "\n")
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
