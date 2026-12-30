"""Minimal 3MF writer (3MF Core Spec 1.3) for Blender objects.

Blender has no 3MF exporter of its own, so this writes the package directly:
one <object> per Blender mesh object, evaluated with modifiers and world
transform, coordinates in millimetres (1 Blender unit = 1 mm, see scene.py).
If an object has a material, its viewport colour becomes a basematerial,
which slicers show as the object's colour.
Objects with the same custom property "group" become parts of one object
(components), so the slicer keeps them together, e.g. for inlays in a second colour.
"""

import zipfile
from xml.sax.saxutils import quoteattr

import bpy

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
 <Default Extension="config" ContentType="application/xml"/>
</Types>
"""

RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""


def _fmt(x):
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _hex_colour(rgba):
    return "#" + "".join(f"{round(max(0.0, min(1.0, c)) * 255):02X}" for c in rgba)


def mesh_data(obj, depsgraph):
    """Return (vertices, triangles) of the evaluated object in world space."""
    ev = obj.evaluated_get(depsgraph)
    me = ev.to_mesh()
    try:
        me.calc_loop_triangles()
        mw = obj.matrix_world
        verts = [tuple(mw @ v.co) for v in me.vertices]
        tris = [tuple(t.vertices) for t in me.loop_triangles]
        # A negative scale flips the winding; undo that so normals stay outward.
        if mw.determinant() < 0:
            tris = [(a, c, b) for a, b, c in tris]
    finally:
        ev.to_mesh_clear()
    return verts, tris


def export(path, objects, title=None):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    parts = []
    groups = {}   # build item name -> part indices
    colours = []  # list of (name, hex)

    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<model unit="millimeter" xml:lang="en-US" '
           'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">']
    if title:
        out.append(f' <metadata name="Title">{title}</metadata>')
    out.append(' <metadata name="Application">print3d (Blender '
               f'{bpy.app.version_string})</metadata>')

    for obj in objects:
        verts, tris = mesh_data(obj, depsgraph)
        if not tris:
            continue
        colour = None
        mat = obj.active_material
        if mat is not None:
            colour = _hex_colour(mat.diffuse_color)
            if colour not in [c for _, c in colours]:
                colours.append((mat.name, colour))
        parts.append((obj.name, verts, tris, colour))
        groups.setdefault(obj.get("group") or obj.name, []).append(len(parts) - 1)

    out.append(" <resources>")
    if colours:
        out.append('  <basematerials id="1">')
        for name, col in colours:
            out.append(f"   <base name={quoteattr(name)} displaycolor=\"{col}\"/>")
        out.append("  </basematerials>")

    first_id = 2
    for i, (name, verts, tris, colour) in enumerate(parts):
        oid = first_id + i
        attrs = f'id="{oid}" type="model" name={quoteattr(name)}'
        if colour:
            idx = [c for _, c in colours].index(colour)
            attrs += f' pid="1" pindex="{idx}"'
        out.append(f"  <object {attrs}>")
        out.append("   <mesh>")
        out.append("    <vertices>")
        out.extend(f'     <vertex x="{_fmt(x)}" y="{_fmt(y)}" z="{_fmt(z)}"/>'
                   for x, y, z in verts)
        out.append("    </vertices>")
        out.append("    <triangles>")
        out.extend(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
        out.append("    </triangles>")
        out.append("   </mesh>")
        out.append("  </object>")
    items = []
    config = []   # filament per part, read by OrcaSlicer / Bambu Studio
    next_id = first_id + len(parts)
    for name, idx in groups.items():
        if len(idx) == 1:
            items.append(first_id + idx[0])
            continue
        out.append(f'  <object id="{next_id}" type="model" name={quoteattr(name)}>')
        out.append("   <components>")
        out.extend(f'    <component objectid="{first_id + i}"/>' for i in idx)
        out.append("   </components>")
        out.append("  </object>")
        items.append(next_id)
        config.append(f' <object id="{next_id}">\n  <metadata key="name" value={quoteattr(name)}/>\n'
                      '  <metadata key="extruder" value="1"/>')
        for i in idx:
            pname, _, _, col = parts[i]
            filament = [c for _, c in colours].index(col) + 1 if col else 1
            config.append(f'  <part id="{first_id + i}" subtype="normal_part">\n'
                          f'   <metadata key="name" value={quoteattr(pname)}/>\n'
                          f'   <metadata key="extruder" value="{filament}"/>\n  </part>')
        config.append(" </object>")
        next_id += 1
    out.append(" </resources>")

    out.append(" <build>")
    out.extend(f'  <item objectid="{i}"/>' for i in items)
    out.append(" </build>")
    out.append("</model>")

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", "\n".join(out) + "\n")
        if config:
            z.writestr("Metadata/model_settings.config", "\n".join(
                ['<?xml version="1.0" encoding="UTF-8"?>', "<config>", *config, "</config>"]) + "\n")
    return [p[0] for p in parts]
