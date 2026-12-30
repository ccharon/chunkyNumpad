"""Chunky 2x2-unit keycaps for MX switches. Dimensions and sources: SPEC.md.

Modelled as mounted: origin = centre of the cap, Z 0 = lower edge of the skirt,
+Y = away from the user. for_print() turns the cap over (flat face on the bed).
"""
import math

import bmesh
import bpy
import manifold3d as m3d

from p3d import mf
from p3d.csg import _new, cube, cylinder, difference, rotate, translate, union

U = 19.05             # key pitch
SIZE = 37.0           # 2u cap at the skirt
SIZE_1U = 18.0        # 1u cap at the skirt
HEIGHT = 11.4         # KSA row 3, but with a flat top
WALL = 1.5
ROOF = 2.0
# KSA side profile: (height, inset per side); the last points round the top edge
PROFILE = ((0, 0), (1, .11), (2, .25), (3, .41), (4, .60), (5, .81), (6, 1.05), (7, 1.30),
           (8, 1.58), (9, 1.88), (10, 2.20), (10.6, 2.42), (11.0, 2.70), (11.4, 3.10))
R_BOTTOM, R_TOP = 0.5, 4.0    # corner radius at the skirt / at the top
# ---- posts (stems)
POST_D = 5.5          # must dip into the switch housing: do not make it thicker
POST_Z = 0.4          # post ends this far above the skirt edge
SLOT_L = 4.2
SLOT_W = 1.30         # both arms equal, so that B also fits turned by 90 degrees
SLOT_DEPTH = 5.0
LEAD_IN = 0.3         # wider slot mouth
STAB = 12.0           # 2u stabilizer stem to switch stem
# The Q0 Plus plate has its 2u switches slightly off the grid: "+" (-0.15, -0.30),
# Enter (-0.15, -0.20), "0" (0, -0.04) in the axes of cap B. One B for all three
# places sits in the middle, at most 0.13 off per axis;
# FLOAT_2U widens their slots a little to absorb that (the 1u posts do the gripping).
SHIFT_B = (-0.08, -0.17)
FLOAT_2U = 0.1
# ---- ribs
RIB_T = 1.6
RIB_Z = 6.0           # KSA ribs start at 5.9; housing top reaches about 4.4 when pressed

# ---- symbols: inlays in a second colour, flush with the top face
SYM_DEPTH = 0.6       # three layers
STROKE = 2.6
STROKE_1U = 1.4       # for the small symbols, about 9 mm in size
CIRCLE_D, SQUARE, TRIANGLE, CROSS = 18.0, 16.4, 20.0, 16.4   # outer size

H = U / 2
STEMS_1U = ((0.0, 0.0),)
STEMS_A = ((-H, H), (H, H), (-H, -H), (H, -H))
STEMS_B = ((-H, H), (-H, -H),
           *((H + SHIFT_B[0], y + SHIFT_B[1]) for y in (0, STAB, -STAB)))


def _inset(z):
    for (z0, i0), (z1, i1) in zip(PROFILE, PROFILE[1:]):
        if z <= z1:
            return i0 + (i1 - i0) * (z - z0) / (z1 - z0)
    return PROFILE[-1][1]


def _rounded_square(size, r, n=12):
    c = size / 2 - r
    return [(sx * c + r * math.cos(math.radians(a0 + 90 * k / n)),
             sy * c + r * math.sin(math.radians(a0 + 90 * k / n)))
            for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))
            for k in range(n + 1)]


def _loft(sections, name):
    """Closed solid from (z, size, corner radius), bottom to top."""
    bm = bmesh.new()
    rings = [[bm.verts.new((x, y, z)) for x, y in _rounded_square(s, r)]
             for z, s, r in sections]
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return _new(bm, name)


def _radius(z):
    return R_BOTTOM + (R_TOP - R_BOTTOM) * z / HEIGHT


def _box(cx, cy, sx, sy, z0, z1):
    return translate((cx - sx / 2, cy - sy / 2, z0), cube([sx, sy, z1 - z0]))


def _slot(x, y, width, extra=0.0):
    cut = []
    length, width = SLOT_L + extra, width + extra
    for sx, sy in ((length, width), (width, length)):
        cut.append(_box(x, y, sx, sy, POST_Z - 1, POST_Z + SLOT_DEPTH))
        cut.append(_box(x, y, sx + 0.4, sy + 0.4, POST_Z - 1, POST_Z + LEAD_IN))
    return cut


def _post(x, y, top):
    return translate((x, y, POST_Z), cylinder(h=top - POST_Z, d=POST_D, fn=64))


def cap(name, stems, slot_w=SLOT_W, size=SIZE):
    top_in = HEIGHT - ROOF
    outer = _loft([(z, size - 2 * i, _radius(z)) for z, i in PROFILE], name)
    zs = [-1] + [z for z, _ in PROFILE if z < top_in] + [top_in]
    inner = _loft([(z, size - 2 * (_inset(max(z, 0)) + WALL), _radius(max(z, 0)))
                   for z in zs], "inner")
    body = difference(outer, inner)

    # Ribs run through every stem from wall to wall, plus one on the centre lines.
    top = top_in + 0.5
    span = size - 2 * (_inset(top) + WALL / 2)
    xs = sorted({x for x, _ in stems} | {0.0})
    ys = sorted({y for _, y in stems} | {0.0})
    ribs = [_box(x, 0, RIB_T, span, RIB_Z, top) for x in xs]
    ribs += [_box(0, y, span, RIB_T, RIB_Z, top) for y in ys]
    body = union(body, *ribs, *[_post(x, y, top) for x, y in stems])
    for x, y in stems:
        extra = 0.0 if (abs(x), abs(y)) in ((H, H), (0, 0)) else FLOAT_2U   # 0.0 for 1u switches
        body = difference(body, *_slot(x, y, slot_w, extra))
    body.name = name
    return body


def _outline(symbol):
    """2D shape of a symbol: strokes of equal width with round outer corners."""
    s, rnd = STROKE / 2, m3d.JoinType.Round

    def ring(pts):
        cs = m3d.CrossSection([pts])
        return cs.offset(s, rnd, 2.0, 64) - cs.offset(-s, rnd, 2.0, 64)

    if symbol == "circle":
        return (m3d.CrossSection.circle(CIRCLE_D / 2, 128)
                - m3d.CrossSection.circle(CIRCLE_D / 2 - STROKE, 128))
    if symbol == "square":
        c = SQUARE / 2 - s
        return ring([(-c, -c), (c, -c), (c, c), (-c, c)])
    if symbol == "triangle":
        a = TRIANGLE - STROKE                      # side of the centre line
        h = a * math.sqrt(3) / 2
        y = -h * 5 / 12                            # between centroid and box centre
        return ring([(-a / 2, y), (a / 2, y), (0, y + h)])
    if symbol == "cross":
        c = CROSS / 2 - s
        dot = m3d.CrossSection.circle(s, 64)
        return (m3d.CrossSection.batch_hull([dot.translate((-c, -c)), dot.translate((c, c))])
                + m3d.CrossSection.batch_hull([dot.translate((-c, c)), dot.translate((c, -c))]))
    raise ValueError(symbol)


def _outline_1u(symbol):
    """2D shape of the small symbols on the 1u caps, same style with a thinner stroke."""
    s, rnd = STROKE_1U / 2, m3d.JoinType.Round
    dot = m3d.CrossSection.circle(s, 48)

    def ring(pts):
        cs = m3d.CrossSection([pts])
        return cs.offset(s, rnd, 2.0, 48) - cs.offset(-s, rnd, 2.0, 48)

    def line(*pts):
        out = m3d.CrossSection()
        for a, b in zip(pts, pts[1:]):
            out += m3d.CrossSection.batch_hull([dot.translate(a), dot.translate(b)])
        return out

    def polar(radius, deg):
        return (radius * math.cos(math.radians(deg)), radius * math.sin(math.radians(deg)))

    if symbol == "diamond":
        return ring([(4.1, 0), (0, 4.1), (-4.1, 0), (0, -4.1)])
    if symbol == "hexagon":
        return ring([polar(4.0, 60 * k) for k in range(6)])
    if symbol == "star":
        return ring([(x, y - 0.35) for x, y in
                     (polar(4.5 if k % 2 == 0 else 2.2, 90 + 36 * k) for k in range(10))])
    if symbol == "plus":
        return line((-3.7, 0), (3.7, 0)) + line((0, -3.7), (0, 3.7))
    if symbol == "chevron":
        return line((-3.7, -1.9), (0, 1.9), (3.7, -1.9))
    if symbol == "bars":
        return line((-3.5, 1.8), (3.5, 1.8)) + line((-3.5, -1.8), (3.5, -1.8))
    if symbol == "target":
        c = m3d.CrossSection.circle
        return c(4.5, 96) - c(4.5 - STROKE_1U, 96) + c(1.2, 48)
    if symbol == "drop":
        # circle of radius q with its two tangents to the tip
        q, tip, y0 = 2.9, 5.2, -1.2
        a0 = math.degrees(math.asin(q / tip))
        arc = [polar(q, 180 - a0 + (180 + 2 * a0) * k / 48) for k in range(49)]
        return ring([(x, y + y0) for x, y in [*arc, (0, tip)]])
    raise ValueError(symbol)


def _symbol_body(symbol, name, extra=0.0, outline=_outline):
    solid = outline(symbol).extrude(SYM_DEPTH + extra).translate((0, 0, HEIGHT - SYM_DEPTH))
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    bpy.context.scene.collection.objects.link(obj)
    return mf.set_mesh(obj, solid)


def cap_with_symbol(name, stems, symbol, size=SIZE):
    """Returns [cap with a pocket, inlay]; both are parts of one printed object."""
    shape = _outline_1u if size == SIZE_1U else _outline
    body = difference(cap(name, stems, size=size), _symbol_body(symbol, "pocket", 1.0, shape))
    parts = [body, _symbol_body(symbol, f"{name}_{symbol}", 0.0, shape)]
    for p in parts:
        p["group"] = f"{name}_{symbol}"
    body.name = name
    return parts


def fit_piece(name, slot_w, notches):
    """Small stub with one post; `notches` in the edge identify it."""
    size, top_in = 14.0, HEIGHT - ROOF
    body = union(_box(0, 0, size, size, top_in, HEIGHT), _post(0, 0, top_in + 0.5))
    cuts = _slot(0, 0, slot_w)
    for k in range(notches):
        cuts.append(_box(-size / 2 + 2 + 2.5 * k, size / 2, 1.2, 2.4, top_in - 1, HEIGHT + 1))
    body = difference(body, *cuts)
    body.name = name
    return body


def for_print(obj, x=0, y=0):
    """Turn over: flat face on the bed, stems pointing up."""
    return translate((x, y, HEIGHT), rotate((180, 0, 0), obj))
