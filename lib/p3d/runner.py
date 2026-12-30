"""Build one model inside Blender: run its build(), save .blend, export 3MF,
render previews, check the 3MF. Called by build.sh:

    blender -b --factory-startup --python lib/p3d/runner.py -- models/<name> [opts]

Options after `--`: --no-preview, --bed WxDxH (default: printer.BED)
"""

import importlib.util
import os
import sys
import time
import traceback

LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(LIB)
sys.path.insert(0, LIB)
sys.path.append(os.environ["P3D_PYLIB"])  # lib3mf, manifold3d: set by build.sh

import bpy  # noqa: E402

from p3d import check3mf, export3mf, preview, printer, scene  # noqa: E402


def load_model(model_dir):
    path = os.path.join(model_dir, "model.py")
    spec = importlib.util.spec_from_file_location("model", path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, model_dir)
    spec.loader.exec_module(mod)
    return mod


def main(argv):
    model_dir = os.path.abspath(argv[0])
    opts = argv[1:]
    name = os.path.basename(model_dir.rstrip("/"))
    bed = printer.BED
    if "--bed" in opts:
        bed = tuple(float(x) for x in opts[opts.index("--bed") + 1].split("x"))

    mod = load_model(model_dir)
    out = os.path.join(ROOT, "out", name)
    os.makedirs(out, exist_ok=True)

    t = time.time()
    scene.reset()
    os.chdir(model_dir)  # so models can open their own files relatively
    objs = mod.build() or scene.mesh_objects()
    print(f"[p3d] built {name} in {time.time() - t:.1f}s: {[o.name for o in objs]}")

    blend = os.path.join(out, f"{name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    path = os.path.join(out, f"{name}.3mf")
    export3mf.export(path, objs, title=getattr(mod, "TITLE", name))
    print(f"[p3d] wrote {path}")

    if "--no-preview" not in opts:
        for p in preview.render(objs, os.path.join(out, "preview"),
                                getattr(mod, "VIEWS", ("iso", "top"))):
            print(f"[p3d] preview {p}")

    print("[p3d] check:")
    ok = check3mf.check(path, bed)
    print(f"[p3d] {'OK' if ok else 'FAILED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    try:
        code = main(argv)
    except Exception:
        traceback.print_exc()
        code = 2
    sys.stdout.flush()
    os._exit(code)
