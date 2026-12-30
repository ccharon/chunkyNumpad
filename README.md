# Chunky Numpad

Big, chunky, 3D-printed keycaps that turn a Keychron Q0 number pad into a game pad:
four huge keys, eight small ones, twelve simple shapes.

![The finished numpad](img/finished.png)

## The idea

A numpad has more keys than a game needs, and all of them are small. So why not let one cap
cover four units at once? The sketch on the bare switches shows that two cap types are enough:

- **A** sits on four normal 1u switches.
- **B** sits on two 1u switches plus one 2u switch with its stabilizer. The same part fits three
  times: over `+`, over `Enter`, and turned 90° clockwise over `0`.

Only one of the switches under each big cap gets a key assigned, the others just come along for the ride.

<img src="img/idea.png" alt="Sketch on the bare numpad: one field A, three fields B" width="500">

## The print

All twelve caps print in one go, face down and without supports. The symbols are 0.6 mm deep inlays
in a second colour, flush with the surface, so they cannot wear off like a sticker. The printed
plate, stems up (the thing at the top is the prime tower of the colour change):

<img src="img/printed-stems.png" alt="Caps on the print bed, stems facing up" width="500">

Turned over, the texture of the build plate becomes the surface of the keys:

<img src="img/printed-caps.png" alt="Caps turned over, white symbols on black" width="500">

The square, circle and X look the same when turned by 90°, which is why they are on the B caps:
each of them can go in any of the three B places. The triangle belongs on A.

## Print your own

| File | Content |
|---|---|
| [`print/fit_test.3mf`](print/fit_test.3mf) | Five small stubs with different slot widths. About 20 minutes, 4 g. |
| [`print/chunky_numpad.3mf`](print/chunky_numpad.3mf) | All twelve caps on one plate, as an OrcaSlicer project. |

1. Print the fit test and push the stubs onto a switch. They have 1 to 5 notches for slots of
   1.20 / 1.25 / 1.30 / 1.35 / 1.40 mm. **Three notches (1.30)** was the best here, and the caps use it.
   If another one fits better on your printer, change `SLOT_W` in `lib/keycap.py` and rebuild.
2. Print the caps. Filament 1 is the cap, filament 2 the symbol.
3. Push them on and assign one key per big cap in VIA or the Keychron Launcher. Leave the other
   switches under the cap without a function.

Settings, already in the project files: 0.2 mm layers, 3 walls, Arachne, no supports, no brim, slow
first layer. Made for a Bambu Lab P1S with 0.4 mm nozzle, AMS, textured PEI plate and
PLA Matte in Charcoal and Ivory White. For another printer, open the file in your slicer and
keep the orientation.

**Does it fit my numpad?** Tested on a Keychron Q0. Other numpads need the same layout, MX-style stems
and 2u stabilizers; the 2u switches of Keychron boards are slightly off the grid, and cap B is
tuned for that. See [SPEC.md](SPEC.md).

## Build or change it

The caps are Python code, built by a headless Blender (Linux x64):

```sh
./setup.sh      # once: Blender and two Python packages into .tools/
./build.sh      # all models into out/, with checks and preview images
```

New symbol, other size, different layout? Edit `lib/keycap.py`, or let an AI agent do it:
[AGENTS.md](AGENTS.md) tells it how the project works, which dimensions must not be touched, and
how to check the result. A prompt like "replace the drop by a crescent moon" should be enough.

## Licence and credits

[GPL-3.0](LICENSE). The dimensions were measured in the CAD files that Keychron publishes in
[Keychron-Keyboards-Hardware-Design](https://github.com/Keychron/Keychron-Keyboards-Hardware-Design)
under its own source-available licence; none of those files are included here. This is a private hobby
project, not affiliated with or endorsed by Keychron. The caps were designed together with Claude Code.
