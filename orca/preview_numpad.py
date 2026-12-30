"""Picture of all twelve caps as mounted: out/numpad.png. Run with
P3D_PYLIB=$PWD/.tools/p3d-pylib .tools/blender/blender -b --factory-startup --python orca/preview_numpad.py"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT + "/lib", ROOT + "/models/caps_1u"]
sys.path.append(os.environ["P3D_PYLIB"])

import keycap as k  # noqa: E402
import model as small  # noqa: E402
from mathutils import Vector  # noqa: E402
from p3d import preview, scene  # noqa: E402
from p3d.csg import rotate, translate  # noqa: E402

scene.reset()
objs = []


def place(parts, x, y, turn=0):
    for p, col in zip(parts, ((.05, .05, .05), (1, 1, 1))):
        if turn:
            rotate(turn, p)
        translate((x, y, 0), p)
        objs.append(scene.colour(p, col))


for r, row in enumerate(small.ROWS):
    for c, sym in enumerate(row):
        place(k.cap_with_symbol(f"s{r}{c}", k.STEMS_1U, sym, k.SIZE_1U), (c - 1.5) * k.U, (3.5 - r) * k.U)
place(k.cap_with_symbol("a", k.STEMS_A, "triangle"), -k.U, k.U)
place(k.cap_with_symbol("b1", k.STEMS_B, "circle"), k.U, k.U)
place(k.cap_with_symbol("b2", k.STEMS_B, "square"), -k.U, -k.U, -90)
place(k.cap_with_symbol("b3", k.STEMS_B, "cross"), k.U, -k.U)
preview.VIEWS["numpad"] = Vector((0, -0.45, 1))
preview.render(objs, ROOT + "/out/view", views=("numpad",))
os.replace(ROOT + "/out/view_numpad.png", ROOT + "/out/numpad.png")
os._exit(0)
