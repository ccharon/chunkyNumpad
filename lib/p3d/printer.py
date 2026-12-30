"""The printer the models are designed for: Bambu Lab P1S, 0.4 mm hardened
steel nozzle, sliced in OrcaSlicer, mostly PLA. Models can use these values to size walls, holes and fits.
"""

NAME = "Bambu Lab P1S, 0.4 mm hardened steel nozzle"
SLICER = "OrcaSlicer"
MATERIAL = "PLA"             # usual: Sunlu PLA+ 2.0, Bambu Lab PLA

BED = (256.0, 256.0, 256.0)  # build volume X, Y, Z in mm

NOZZLE = 0.4
LINE_WIDTH = 0.42            # Bambu default extrusion width for 0.4 nozzle
LAYER = 0.2                  # standard layer height; 0.08-0.28 possible

MIN_WALL = 2 * LINE_WIDTH    # thinnest wall that still prints as two lines
MIN_FEATURE = LINE_WIDTH     # anything thinner disappears in the slicer

CLEARANCE = 0.2              # gap per side for parts that must fit together
HOLE_EXTRA = 0.2             # add to small vertical hole diameters (they print undersize)


def hole(d):
    """Diameter to model for a vertical hole that should come out as d."""
    return d + HOLE_EXTRA


def layers(h):
    """Round a height to whole layers (keeps steps and tops exact)."""
    return round(h / LAYER) * LAYER
