"""The full set for the numpad: cap A with the triangle, three caps B with the
symbols that look the same turned by 90 degrees (one B is mounted turned)."""
import keycap as k
from p3d import scene

TITLE = "Chunky numpad keycaps"
VIEWS = ("iso", "bottom")          # printed face down: "bottom" shows the symbols
CAP_COLOUR, SYMBOL_COLOUR = (0.05, 0.05, 0.05), (1.0, 1.0, 1.0)


def build():
    d = k.SIZE / 2 + 4
    out = []
    for name, stems, symbol, x, y in (("cap_A", k.STEMS_A, "triangle", -d, d),
                                      ("cap_B1", k.STEMS_B, "square", d, d),
                                      ("cap_B2", k.STEMS_B, "circle", -d, -d),
                                      ("cap_B3", k.STEMS_B, "cross", d, -d)):
        body, inlay = (k.for_print(p, x, y) for p in k.cap_with_symbol(name, stems, symbol))
        scene.colour(body, CAP_COLOUR, "cap")
        scene.colour(inlay, SYMBOL_COLOUR, "symbol")
        out += [body, inlay]
    return out
