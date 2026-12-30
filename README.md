# Chunky Numpad

Creating a Macro Keyboard using my Keychron Q0 number pad.

The project is intended for an AI Agent that with the help of Python and Blender will create or modify the keys as needed.

<img src="img/finished.png" alt="The finished numpad" width="500">

## The idea

I did not like the key layout with the `+`, `Enter` and
`0` keys, so I made each of them into a big button.

- **A** sits on four normal 1u switches.
- **B** sits on two 1u switches plus one 2u switch with its stabilizer. The same part fits three
  times: over `+`, over `Enter`, and turned 90° clockwise over `0`.

Only one of the switches under each big cap gets a key assigned. On the A button I removed the spring of the
bottom right key, so the 4 big buttons feel equal when pushed.

<img src="img/idea.png" alt="Sketch on the bare numpad: one field A, three fields B" width="500">

## The print

The printed plate, stems up:

<img src="img/printed-stems.png" alt="Caps on the print bed, stems facing up" width="500">


The printed "letters":

<img src="img/printed-caps.png" alt="Caps turned over, white symbols on black" width="500">

The square, circle and X look the same when turned by 90°, so each of them can go in any of the three B places.
The triangle belongs on A.

## 3D Print Files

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

Tested on a Keychron Q0. Other numpads need the same layout, MX-style stems
and 2u stabilizers; the 2u switches of Keychron boards are slightly off the grid, and cap B is
tuned for that. See [SPEC.md](SPEC.md).

## Modifications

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
