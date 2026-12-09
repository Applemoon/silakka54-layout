# silakka54-layout

My layout for the [Silakka54](https://github.com/Squalius-cephalus/silakka54), a 54-key split keyboard. It is a [Vial](https://get.vial.today/) layout file. QWERTY, home row mods on the index fingers, two momentary layers and three combos. I type English and Russian on a Mac, and a few keys exist only for that, see [Russian](#russian).

![Base layer](img/layer0.svg)

## Layers

| Layer | Access | Contents |
| --- | --- | --- |
| Base | default | QWERTY with the number row, Hyper where Caps Lock would be |
| 1 | hold the left thumb key | Numpad, brackets, media and brightness keys |
| 2 | hold the right thumb key | Arrows, navigation block, F1-F12, mouse |

Layers 3-7 are empty.

![Layer 1](img/layer1.svg)

![Layer 2](img/layer2.svg)

## Principles

**Modifiers.** F and J are Shift when held. Ctrl and Alt sit on the bottom row, Z and X on the left, `/` and `.` on the right. The outer bottom corners are Shift when held and `(` or `)` when tapped (QMK Space Cadet keys). Cmd is a plain key on the left thumb.

**Modifiers keep their places on every layer.** On layers 1 and 2 Shift, Ctrl and Alt are plain keys at the same positions, so Shift + arrow works while layer 2 is held.

**Layers are momentary.** Two thumb keys, no toggles, no one-shots.

**Esc.** In the top left corner. R + T sends it too.

**Other combos.** F + J is Caps Word. M + N types `]`, which is ъ on the Russian layout.

**Layer 2.** Arrows on H J K L, vim style. Mouse movement on W A S D, buttons on Tab and G.

**Layer 1.** The numpad sits on U I O, J K L and M , . with 0 on the right thumb key. `[ ] { } \ |` go around it.

**Mac shortcuts on their own keys.** On layer 1, Ctrl+Shift+Cmd+4 takes a screenshot of a screen area and copies it to the clipboard on macOS. On layer 2, Shift+Cmd+[ and Shift+Cmd+] (usually previous and next tab).

## Russian

Four keys on the top row of layer 1 type brackets while the Russian layout is active, where `[` and `]` are the keys of х and ъ:

| Sends | Types on the Russian layout |
| --- | --- |
| Alt+` | `[` |
| Shift+Alt+` | `]` |
| Shift+Alt+9 | `{` |
| Shift+Alt+0 | `}` |

On the English layout they type other characters. M + N is the same story, ь + т on the Russian layout gives ъ. If you only type English, ignore these five keys and take the plain brackets next to the numpad.

## Settings

Vial QMK Settings stored in the file. The meanings come from the [QMK tap-hold docs](https://docs.qmk.fm/tap_hold).

| Setting | Value | Meaning |
| --- | --- | --- |
| Tapping term | 150 ms | How long a key is held before it counts as a hold |
| Permissive Hold | on | Press a mod-tap key, tap another key and release the mod-tap, all inside the tapping term, and the hold wins |
| Chordal Hold | on | A mod-tap counts as a tap when the next key is on the same hand |
| Quick Tap Term | 0 | A tapped mod-tap does not auto-repeat when pressed again and held, the second press is the hold |
| Combo term | 50 ms | The keys of a combo have to go down within this time |
| Hold On Other Key Press, Retro Tapping, Flow Tap | off | |

Everything else (Auto Shift, one-shot keys, mouse key speeds) is in the `settings` block of `silakka54.vil`.

## Using it

In Vial: File, Load saved layout..., pick `silakka54.vil`. To save changes: File, Save current layout...

The pictures are drawn from the file with `python3 scripts/draw.py`. It needs Python 3 and nothing else.
