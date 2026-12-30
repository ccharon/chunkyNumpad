# Specification

One big cap covers a field of 2 x 2 units; the two rows above get matching 1u caps.
- A: four 1u switches (1x). B: two 1u switches and one 2u switch with stabilizer (3x: "+", Enter,
  and turned 90 degrees clockwise for the "0").
- Only one switch per big cap gets a key assigned. Under A the spring of the bottom right switch was removed,
  so that all four big keys feel equally heavy [TEST].

## Sources
- [KSA] `ksa_profile_20260410.stp`, [PLATE] `Q0-Plus-Plate.dxf`, [Q0P] `Q0-Plus-US-Full-Model-20230105.stp`:
  linked in the READMEs `Keycap Profiles/KSA Profile` and `Q-Series/Q0 Plus` of
  github.com/Keychron/Keychron-Keyboards-Hardware-Design. Measured 2026-12-30.
- [TEST] printed and tried on a real Keychron Q0, 2026-12-30.
- The board is a Q0 (4 columns). Keychron publishes no CAD files for it, so the Q0 Plus stands in.
  The caps fit the Q0 [TEST], but its exact 2u offsets were not measured.

## Dimensions (mm)
| Item | Value | Source |
|---|---|---|
| Key pitch | 19.05 | [PLATE] |
| 2u switch off the grid | "+" -0.15/-0.30, Enter -0.15/-0.20, "0" -0.04/0 | [PLATE], [Q0P] |
| Stabilizer stem to switch stem (2u) | 12.0 | [KSA], [Q0P] |
| Cap at the skirt | 2u 37.0, 1u 18.0 | [KSA] |
| Side profile, wall 1.5, row 3 height 11.4 | see `PROFILE` in `lib/keycap.py` | [KSA] row 3 |
| Post | dia. 5.5, ends 0.4 above the skirt edge | [KSA] |
| Cross slot | 4.2 long; 1.10 / 1.20 wide in the original | [KSA] |
| Slot width for printing | 1.30, both arms | [TEST] 3 notches fits best |
| Ribs start | 6.0 above the skirt edge | [KSA] 5.9 |
| Switch travel | 4.0 | ESTIMATE (usual MX value) |

## Design
- Flat top instead of the KSA dish: prints face down without supports.
- B: 2u posts shifted by the mean plate offset, their slots 0.1 wider (`SHIFT_B`, `FLOAT_2U`).
- Symbols are inlays, 0.6 deep, flush with the top, second filament. Big: stroke 2.6. Small: about 9 mm,
  stroke 1.4. Triangle on A; square, circle, X on the three B, because these look the same turned by
  90 degrees. Row 1 diamond, hexagon, star, plus; row 2 chevron, bars, target, drop.

## Collision check
Done once against the switches in [Q0P]; the script is not included because it needs Keychron's files.
Method: convert the STEP file to one STL per solid (e.g. with FreeCAD or OpenCascade), load them as
manifold3d bodies, put the cap on the stem shoulder, and intersect it with all fixed parts at rest and
pressed 4 mm (moving parts: switch sliders, stabilizer stems; springs left out).
- No contact with fixed parts. Closest distance: A 0.30, B on "+" 0.24, 1u 0.30.
- The "+" stem overlaps its slot by 0.06; the play of the switch absorbs that.
- B on Enter and "0" was not simulated; both fit in reality [TEST].

## Slicer project
`orca/make_project.py` writes `out/<model>/<model>_project.3mf` with the print profile "Keycaps 0.20mm",
a copy of "0.20mm Standard @BBL X1C"; the changes are listed in the script (`CHANGES`).
The base `orca/p1s_0.20_standard_pla.json` holds OrcaSlicer 2.5.5 stock values for the P1S and Bambu PLA Basic; the script
sets PLA Matte. Wall speeds stay at the standard values so that the fit test remains valid.

| Model | Time | Filament 1 + 2 |
|---|---|---|
| `caps` | 1 h 36 min | 28.3 g + 1.6 g |
| `caps_1u` | 1 h 3 min | 14.5 g + 2.1 g |
| `fit_test` | 21 min | 3.6 g |

Values from trial slices. Filament 2 appears only in the first three layers.

## Printed files
- `print/fit_test.3mf`: output of `make_project.py fit_test`.
- `print/chunky_numpad.3mf`: `caps` and `caps_1u` put together on one plate by hand in OrcaSlicer, with the
  same settings (shown as "0.20mm Standard" with changes). This is the set in the photos.
