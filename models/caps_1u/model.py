"""Eight 1u caps for the top two rows, in the style of the big ones."""
import keycap as k
from p3d import scene

TITLE = "Chunky numpad keycaps 1u"
VIEWS = ("iso", "bottom")          # printed face down: "bottom" shows the symbols
CAP_COLOUR, SYMBOL_COLOUR = (0.05, 0.05, 0.05), (1.0, 1.0, 1.0)
ROWS = (("diamond", "hexagon", "star", "plus"),
        ("chevron", "bars", "target", "drop"))


def build():
    pitch, out = k.SIZE_1U + 6, []
    for r, row in enumerate(ROWS):
        for c, symbol in enumerate(row):
            parts = k.cap_with_symbol(f"cap_{r + 1}{c + 1}", k.STEMS_1U, symbol, k.SIZE_1U)
            body, inlay = (k.for_print(p, (c - 1.5) * pitch, (0.5 - r) * pitch) for p in parts)
            scene.colour(body, CAP_COLOUR, "cap")
            scene.colour(inlay, SYMBOL_COLOUR, "symbol")
            out += [body, inlay]
    return out
