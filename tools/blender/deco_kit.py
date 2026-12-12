# Outils communs aux décors 3D de Kartattack (Blender sans fenêtre, sur le Mac).
# Un script de décor : construit le modèle (repère Blender : Z en haut, FACE AVANT vers -Y = +Z dans Three.js),
# puis appelle export(nom) : GLB dans assets/models/<nom>.glb et aperçus PNG dans assets/raw/blender/<nom>_*.png.
# Lancement depuis la VM : bash ../Youtube/_commun/tools/onmac.sh bash tools/blender/blender.sh tools/blender/<script>.py assets/models
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Euler, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTDIR = ARGS[0] if ARGS else os.path.abspath("assets/models")
ROOTDIR = os.path.abspath(os.path.join(OUTDIR, "..", ".."))
PREVIEW = os.path.join(ROOTDIR, "assets", "raw", "blender")
os.makedirs(OUTDIR, exist_ok=True)
os.makedirs(PREVIEW, exist_ok=True)
scene = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
random.seed(7)

LINE = 0.06          # épaisseur du contour par défaut (m), réglée par chaque script


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def hexc(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


_MATS = {}


def mat(name, hx, rough=0.9, emit=0.0):
    """Couleur unie (le jeu la reprend en MeshToonMaterial / Lambert)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*lin(hexc(hx)), 1.0)
    p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = (*lin(hexc(hx)), 1.0)
        p.inputs["Emission Strength"].default_value = emit
    _MATS[name] = m
    return m


OUTLINE = bpy.data.materials.new("Contour")
OUTLINE.use_nodes = True
OUTLINE.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin(hexc("2a1a10")), 1)
OUTLINE.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
OUTLINE.use_backface_culling = True     # glTF : simple face -> coque inversée = contour

PARTS = {}           # groupe -> liste d'objets (fusionnés à l'export : un objet par groupe)
ORIGINS = {}         # groupe -> point de pivot (la pièce est construite autour de l'origine, puis posée là)


def _done(ob, m, group, line, smooth):
    if m is not None:
        ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = smooth
    ob["line"] = LINE if line is None else line
    PARTS.setdefault(group, []).append(ob)
    return ob


def _apply(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects:
        o.select_set(o is ob)
    for md in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def box(size, pos, m, rot=(0, 0, 0), bevel=0.0, group="main", line=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=pos, rotation=rot)
    ob = bpy.context.active_object
    ob.scale = size
    _apply(ob)
    if bevel > 0:
        b = ob.modifiers.new("b", "BEVEL")
        b.width = min(bevel, min(size) * 0.45)
        b.segments = 2
        _apply(ob)
    return _done(ob, m, group, line, False)


def cyl(r, h, pos, m, rot=(0, 0, 0), r2=None, verts=16, group="main", line=None, smooth=True, bevel=0.0):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=h,
                                    location=pos, rotation=rot)
    ob = bpy.context.active_object
    _apply(ob)
    if bevel > 0:
        b = ob.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = 2
        b.limit_method = "ANGLE"
        _apply(ob)
    return _done(ob, m, group, line, smooth)


def sphere(r, pos, m, sc=(1, 1, 1), seg=16, group="main", line=None, rings=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings or max(6, seg // 2), radius=r, location=pos)
    ob = bpy.context.active_object
    ob.scale = sc
    _apply(ob)
    return _done(ob, m, group, line, True)


def between(a, b, r, m, verts=10, group="main", line=None, r2=None):
    """Cylindre (rondin, poteau, corde) de a à b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return cyl(r, d.length, (a + b) / 2, m, rot=rot, verts=verts, group=group, line=line, r2=r2)


def poly(pts, m, thick=0.03, group="main", line=None, smooth=False):
    """Polygone plat (fanion, panneau) donné en 3D, épaissi."""
    me = bpy.data.meshes.new("poly")
    me.from_pydata([tuple(p) for p in pts], [], [list(range(len(pts)))])
    ob = bpy.data.objects.new("poly", me)
    scene.collection.objects.link(ob)
    if thick > 0:
        s = ob.modifiers.new("s", "SOLIDIFY")
        s.thickness = thick
        s.offset = 0
    _apply(ob)
    return _done(ob, m, group, line, smooth)


def mesh(verts, faces, m, group="main", line=None, smooth=False, thick=0.0):
    me = bpy.data.meshes.new("mesh")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    ob = bpy.data.objects.new("mesh", me)
    scene.collection.objects.link(ob)
    if thick > 0:
        s = ob.modifiers.new("s", "SOLIDIFY")
        s.thickness = thick
        s.offset = 0
    _apply(ob)
    return _done(ob, m, group, line, smooth)


def catenary(a, b, sag, n=24):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in (i / n for i in range(n + 1))]


PENNANT = ["e8342c", "ffd23a", "2f8fe0", "3cb44b", "ff8a1f", "f4f0e6", "9b59d0"]


def pennants(a, b, sag, size=0.7, gap=1.0, group="main", rope="3a2a20"):
    """Guirlande de fanions entre a et b (corde + triangles de couleur)."""
    pts = catenary(a, b, sag, 40)
    for i in range(len(pts) - 1):
        between(pts[i], pts[i + 1], 0.025, mat("Corde", rope), verts=5, group=group, line=0)
    L = (Vector(b) - Vector(a)).length
    k = int(L / gap)
    for j in range(k):
        t = (j + 0.5) / k
        p = Vector(a).lerp(Vector(b), t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        d = (Vector(b) - Vector(a)).normalized() * size * 0.42
        tri = [p - d, p + d, p - Vector((0, 0, size))]
        poly(tri, mat("Fanion" + PENNANT[j % len(PENNANT)], PENNANT[j % len(PENNANT)]), thick=0.02, group=group,
             line=0.015)


def outline_and_join():
    """Contour par coque inversée sur chaque pièce, puis une seule pièce par groupe."""
    out = {}
    for g, obs in PARTS.items():
        for ob in obs:
            th = ob.get("line", LINE)
            if th <= 0:
                continue
            ob.data.materials.append(OUTLINE)
            s = ob.modifiers.new("Contour", "SOLIDIFY")
            s.thickness = th
            s.offset = 1.0
            s.use_flip_normals = True
            s.use_rim = False
            s.material_offset = len(ob.data.materials) - 1
            _apply(ob)
        for o in bpy.context.view_layer.objects:
            o.select_set(o in obs)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        j = bpy.context.active_object
        j.name = g
        if g in ORIGINS:
            j.location = ORIGINS[g]
        out[g] = j
    return out


def preview(name, views, target=(0, 0, 3), dist=40, lens=50, size=900, elev=12):
    """Aperçus éclairés comme le jeu (ciel + soleil), sur fond vert prairie."""
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            pass
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = size
    scene.render.resolution_y = int(size * 0.66)
    w = bpy.data.worlds.new("Ciel")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*lin(hexc("9fc4e8")), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    scene.world = w
    sd = bpy.data.lights.new("Soleil", "SUN")
    sd.energy = 3.5
    sd.angle = math.radians(3)
    sun = bpy.data.objects.new("Soleil", sd)
    scene.collection.objects.link(sun)
    sun.rotation_euler = Vector((0.5, -0.4, 0.75)).to_track_quat("Z", "Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.02))
    gnd = bpy.context.active_object
    gnd.data.materials.append(mat("Prairie", "7aa65a"))
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.clip_end = 1000
    cam = bpy.data.objects.new("Cam", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam
    T = Vector(target)
    for k, az in enumerate(views):
        a, e = math.radians(az), math.radians(elev)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = T + d * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREVIEW, f"{name}_{k}.png")
        bpy.ops.render.render(write_still=True)
    print("BLENDER aperçus", name, len(views))


def export(name, views=(0, 35, 140), **kw):
    objs = outline_and_join()
    for o in bpy.context.view_layer.objects:
        o.select_set(o.name in objs)
    path = os.path.join(OUTDIR, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7)
    tris = sum(len(p.vertices) - 2 for o in objs.values() for p in o.data.polygons)
    print("BLENDER export", path, "triangles", tris, "pièces", list(objs))
    preview(name, views, **kw)
