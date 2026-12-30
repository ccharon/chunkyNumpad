"""Five stubs with different slot widths, to find the one that grips the stems."""
import keycap as k

TITLE = "Keycap stem fit test"
WIDTHS = (1.20, 1.25, 1.30, 1.35, 1.40)


def build():
    return [k.for_print(k.fit_piece(f"slot_{w:.2f}", w, i + 1), (i - 2) * 18)
            for i, w in enumerate(WIDTHS)]
