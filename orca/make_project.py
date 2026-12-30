#!/usr/bin/env python3
"""Turn out/<model>/<model>.3mf into a ready OrcaSlicer project with the print profile
"Keycaps 0.20mm" (a copy of "0.20mm Standard @BBL X1C" with the changes below).

p1s_0.20_standard_pla.json is a complete P1S / Bambu PLA Basic configuration
saved by OrcaSlicer 2.5.5, reduced to two filaments. OrcaSlicer itself writes the
final file. Filament: Bambu PLA Matte, charcoal (caps) and ivory white (symbols).
Usage: ./orca/make_project.py [caps|caps_1u|fit_test]   (after ./build.sh)
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = sys.argv[1] if len(sys.argv) > 1 else "caps"
SRC, DST = ROOT / f"out/{MODEL}/{MODEL}.3mf", ROOT / f"out/{MODEL}/{MODEL}_project.3mf"
APP = "com.orcaslicer.OrcaSlicer"
NAME, PARENT = "Keycaps 0.20mm", "0.20mm Standard @BBL X1C"

CHANGES = {
    "wall_loops": "3",                          # stems practically solid
    "wall_generator": "arachne",                # 0.65 mm walls beside the slots
    "enable_support": "0",
    "brim_type": "no_brim",
    "bottom_shell_layers": "5",                 # with 5 top layers the 2 mm roof is solid
    "sparse_infill_pattern": "gyroid",
    # first layer = visible face with the symbols: slow, fine lines
    "initial_layer_speed": ["30", "30"],
    "initial_layer_infill_speed": ["50", "50"],
    "initial_layer_line_width": "0.45",
    "enable_prime_tower": "1",
}
COLOURS = ["#000000", "#FFFFFF"]                # Matte Charcoal (cap), Matte Ivory White (symbol)
# Where the system preset "Bambu PLA Matte @BBL P1S 0.4 nozzle" differs from PLA Basic,
# taken from a project saved with it. Values per filament (two nozzle variants where listed).
MATTE = {
    "filament_settings_id": ["Bambu PLA Matte @BBL P1S 0.4 nozzle"],
    "filament_ids": ["OFXIbw5D"],
    "filament_density": ["1.32"],
    "filament_change_length": ["10"],
    "filament_prime_volume": ["45"],
    "filament_max_volumetric_speed": ["22", "29"],
    "filament_retraction_speed": ["nil", "40"],
    "filament_deretraction_speed": ["nil", "40"],
}
FLUSH = ["0", "650", "150", "0"]                # mm3: black -> white needs much more

cfg = json.loads((ROOT / "orca/p1s_0.20_standard_pla.json").read_text())
changed = sorted(k for k, v in CHANGES.items() if cfg[k] != v)
cfg.update(CHANGES)
cfg.update({k: v * 2 for k, v in MATTE.items()})
cfg["print_settings_id"] = NAME
cfg["inherits_group"] = [PARENT, "", "", ""]    # process, two filaments, printer
cfg["different_settings_to_system"] = [";".join(changed), "", "", ""]
cfg["filament_colour"] = cfg["filament_multi_colour"] = COLOURS
cfg["flush_volumes_matrix"] = FLUSH
cfg["wipe_tower_x"], cfg["wipe_tower_y"] = ["110"], ["190"]

with tempfile.TemporaryDirectory(dir=ROOT / "out") as tmp:
    tmp = pathlib.Path(tmp)
    with zipfile.ZipFile(SRC) as zi, zipfile.ZipFile(tmp / "in.3mf", "w", zipfile.ZIP_DEFLATED) as zo:
        for n in zi.namelist():
            data = zi.read(n)
            if n == "3D/3dmodel.model":         # put the set in the middle of the plate
                text = data.decode()
                data = text.replace('<item objectid="', '<item transform="1 0 0 0 1 0 0 0 1 128 128 0" objectid="').encode()
            zo.writestr(n, data)
        zo.writestr("Metadata/project_settings.config", json.dumps(cfg, indent=1))
    subprocess.run(["flatpak", "run", f"--filesystem={tmp}", f"--env=HOME={tmp}", APP, "--arrange", "0",
                    "--export-3mf", DST.name, "--outputdir", str(tmp), str(tmp / "in.3mf")],
                   check=True, timeout=100, stdout=subprocess.DEVNULL)
    # The command line export cuts these two lists to two entries; restore them.
    with zipfile.ZipFile(tmp / DST.name) as zi, zipfile.ZipFile(tmp / "out.3mf", "w", zipfile.ZIP_DEFLATED) as zo:
        for n in zi.namelist():
            data = zi.read(n)
            if n == "Metadata/project_settings.config":
                full = json.loads(data)
                for k in ("inherits_group", "different_settings_to_system"):
                    full[k] = cfg[k]
                data = json.dumps(full, indent=4, ensure_ascii=False).encode()
            zo.writestr(n, data)
    (tmp / "out.3mf").replace(DST)
print("wrote", DST, "| changed:", ", ".join(changed))
