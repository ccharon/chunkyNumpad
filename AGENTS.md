# Instructions for AI agents

Chunky 3D-printed keycaps for a Keychron Q0 numpad, modelled in Python with headless Blender.
Read `SPEC.md` (dimensions with sources, design decisions, print results) before changing geometry.

## Commands
```sh
./setup.sh                               # once: toolchain into .tools/ (about 1.2 GB, Linux x64)
./build.sh                               # all models; or: ./build.sh models/caps_1u [--no-preview]
./orca/make_project.py caps_1u           # after a build: OrcaSlicer project with print settings
P3D_PYLIB=$PWD/.tools/p3d-pylib .tools/blender/blender -b --factory-startup --python orca/preview_numpad.py
```
- `P3D_TOOLS=<folder>` makes `setup.sh` and `build.sh` use a toolchain elsewhere.
- `make_project.py` needs OrcaSlicer 2.5.5 as flatpak `com.orcaslicer.OrcaSlicer`. Without it, load
  `out/<model>/<model>.3mf` into any slicer and enter the settings from `CHANGES` in that script.
- The last command renders all twelve caps as mounted to `out/numpad.png`.

## Files
| Path | Content |
|---|---|
| `lib/keycap.py` | All geometry and parameters. Most changes happen here. |
| `models/caps/model.py` | The four big caps: A triangle, B square, circle, cross |
| `models/caps_1u/model.py` | The eight small caps, symbols listed in `ROWS` |
| `models/fit_test/model.py` | Stubs for finding the slot width |
| `lib/p3d/` | Helpers: CSG through manifold3d, 3MF export and check, previews, bed size (`printer.py`) |
| `orca/` | Print profile, slicer project, picture of the full set |
| `print/` | The project files that were really printed. Not build output. |
| `img/` | Pictures for the README |
| `out/` | Build output, not in git, overwritten by every build |

## Model conventions
- 1 Blender unit = 1 mm. Caps are modelled as mounted: origin = centre of the cap, Z 0 = lower edge
  of the skirt, +Y = away from the user. `for_print()` turns them face down.
- A model is `models/<name>/model.py` with `build()` returning the objects; `TITLE` and `VIEWS` are optional.
- Objects with the same `"group"` property become parts of one 3MF object. Material order sets the
  filament: first = cap, second = symbol.
- Stem positions are lists of (x, y) from the cap centre: `STEMS_A`, `STEMS_B`, `STEMS_1U`.

## Common changes
- **New small symbol:** add a branch to `_outline_1u()`, put its name into `ROWS`. Keep it within about
  10 x 10 mm (the flat top is 11.8 mm wide), stroke `STROKE_1U`, round ends. No enclosed detail narrower than 0.8 mm.
- **New big symbol:** `_outline()`, stroke `STROKE`, within about 20 mm. On a B cap it must look right
  turned by 90 degrees, because one B is mounted turned.
- **Tighter or looser grip:** `SLOT_W`, from the fit test. Nothing else.
- **Other cap size or key combination:** new stem list and `size` for `cap()`; skirt size is
  pitch x units minus about 1.1 mm. 2u stabilizer stems are `STAB` = 12.0 from the switch stem.
- **Other keyboard:** check pitch, stabilizer distance and the offset of the 2u switches (`SHIFT_B`,
  `FLOAT_2U`) in its CAD data, or ask the user to measure.
- **Other printer:** `BED` in `lib/p3d/printer.py`; the Orca base profile is for the P1S.

## Do not break
- `POST_D` 5.5 must not grow: the posts dip into the switch housings.
- `RIB_Z` 6.0 must not shrink: the housings come up to about 4.4 when a key is pressed.
- The top stays flat and the caps print face down; a dish would need supports on the visible side.
- Slots stay the same width in both arms, otherwise B does not fit turned.
- Symbol depth is a whole number of layers (0.6 = 3 x 0.2).
- Never invent dimensions of real parts. Each goes into `SPEC.md` with its source; mark estimates as ESTIMATE.

## Before calling it done
1. `./build.sh` ends with exit code 0. It reads each 3MF back and checks that it is watertight, has no parts
   starting in mid-air and fits the bed.
2. Look at the preview images in `out/<model>/` and at `out/numpad.png`.
3. After changes to stems, ribs, walls or height: compare with the switch data in `SPEC.md`, at rest and
   pressed 4 mm. If you can, repeat the collision check described there.
4. Tell the user what is only calculated and what was printed. Recommend printing `fit_test` or one small
   cap before a full set.
5. Update `SPEC.md`, and the README if the visible result changed.

## Privacy
This repository is meant to be public. Phone photos contain GPS positions: crop them, convert to sRGB, and re-encode as
PNG without metadata, for example
`magick in.jpeg -auto-orient -crop WxH+X+Y +repage -resize 1000x -strip img/out.png` (add
`-profile sRGB.icc` before `-strip` if the photo has another colour profile), then check with `exiftool`.
Never commit the originals, home directory paths, names or e-mail addresses. `.blend` files store
absolute paths, so they stay in `out/`. Search slicer projects for such data before putting them into `print/`.
Code, comments and docs are in English.
