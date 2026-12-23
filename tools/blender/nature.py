# Végétation 3D de Kartattack (23/12/2026) : sapins, chêne, bouleau doré, buisson, rochers. Un seul GLB, un objet par espèce,
# couleurs ET occlusion peintes par sommet (attribut « Col ») : le jeu les pose par milliers en instances, un seul matériau.
# Pied du modèle à l'origine ; hauteur réelle en mètres (le jeu met à l'échelle).
# Depuis la VM : bash ../Youtube/_commun/tools/onmac.sh bash tools/blender/blender.sh tools/blender/nature.py assets/models
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, noise
import deco_kit as K
from deco_kit import lin, hexc

random.seed(11)
MAT = bpy.data.materials.new("Nature")
MAT.use_nodes = True
_nt = MAT.node_tree
_a = _nt.nodes.new("ShaderNodeVertexColor"); _a.layer_name = "Col"
_nt.links.new(_a.outputs["Color"], _nt.nodes["Principled BSDF"].inputs["Base Color"])
_nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0


def H(h):
    return Vector(lin(hexc(h)))


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return a * (1 - t) + b * t


def finish(name, bm, colf, smooth=True):
    """bmesh -> objet ; colf(co, normale, matière) donne la couleur linéaire du sommet."""
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index != 3])
    lay = bm.verts.layers.float_vector.get("nrm")
    bm.verts.ensure_lookup_table()
    nrm = [v[lay].copy() for v in bm.verts] if lay else None
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    att = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = att
    me.update()
    for p in me.polygons:
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            n = nrm[v.index] if p.material_index == 3 else (p.normal if not smooth else v.normal)
            c = colf(v.co, n, p.material_index)
            att.data[li].color = (c.x, c.y, c.z, 1)
    if nrm:                                          # feuilles : éclairées comme la boule qui les porte, pas comme des plaques
        me.normals_split_custom_set([tuple(nrm[me.loops[li].vertex_index]) if p.material_index == 3 else tuple(me.vertices[me.loops[li].vertex_index].normal)
                                     for p in me.polygons for li in p.loop_indices])
    for p in me.polygons:
        p.material_index = 0
    me.materials.append(MAT)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tube(bm, pts, mi, n=7):
    """Tronc / branche : pts = [(centre, rayon)]."""
    rings = []
    for c, r in pts:
        rings.append([bm.verts.new(Vector(c) + Vector((math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r, 0))) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            f = bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]); f.material_index = mi


def pine(name, height, base_r, tiers, pts, dark, mid, light, snow=0.0):
    bm = bmesh.new()
    tube(bm, [((0, 0, -0.6), height * 0.034), ((0, 0, height * 0.3), height * 0.024)], 1)
    z0, top = height * 0.13, height
    for t in range(tiers):
        f = t / (tiers - 1)
        r = base_r * (1 - f) ** 0.85 * 0.93 + base_r * 0.17
        zb = z0 + (top - z0) * (f * 0.80)
        zt = zb + (top - z0) * (0.36 - 0.10 * f)
        if t == tiers - 1:
            zt = top
        ph, n = random.random() * 6.28, pts - (2 if f > 0.6 else 0)
        apex = bm.verts.new((0, 0, zt))
        inner = bm.verts.new((0, 0, zb + (zt - zb) * 0.30))
        ringm, ringe = [], []
        for k in range(2 * n):
            a = ph + math.pi * k / n
            tip = k % 2 == 0
            jit = random.uniform(0.9, 1.1)
            re = r * (jit if tip else 0.70)
            ze = zb - (r * 0.20 * jit if tip else -r * 0.10)
            rm = r * (0.50 if tip else 0.40)
            ringm.append(bm.verts.new((math.cos(a) * rm, math.sin(a) * rm, zb + (zt - zb) * (0.42 if tip else 0.38))))
            ringe.append(bm.verts.new((math.cos(a) * re, math.sin(a) * re, ze)))
        for k in range(2 * n):
            j = (k + 1) % (2 * n)
            bm.faces.new([apex, ringm[k], ringm[j]])
            bm.faces.new([ringm[k], ringe[k], ringe[j], ringm[j]])
            fu = bm.faces.new([inner, ringe[j], ringe[k]]); fu.material_index = 2

    def col(co, n, mi):
        if mi == 1:
            return H("5a3b24")
        h = co.z / height
        rr = math.hypot(co.x, co.y) / (base_r * (1.05 - h * 0.95) + 0.01)
        if mi == 2:
            return dark * 0.42
        c = mix(dark, mid, 0.15 + rr * 0.9)
        c = mix(c, light, max(0, rr - 0.55) * 1.3 + h * 0.25)
        if snow and h > 0.25:
            c = mix(c, H("f4f8ff"), snow * max(0, n.z) * 1.2)
        return c
    return finish(name, bm, col, smooth=True)


def blob(name, balls, trunk, dark, mid, light, target, voxel, leaves=0, leaf=0.6, rough=0.35, trunkcol="6a4a30", bark2=None):
    """Feuillage : boules fusionnées (remaillage), un peu bosselées, puis simplifiées ; tronc à part."""
    bm = bmesh.new()
    for (x, y, z, r) in balls:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=__import__("mathutils").Matrix.Translation((x, y, z)))
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("b", me); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects:
        o.select_set(o is ob)
    m = ob.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier="r")
    for v in ob.data.vertices:                       # touffes : bosses de deux tailles
        q = v.co * (1.1 / rough * 0.35)
        v.co += v.normal * (noise.noise(q) * rough + noise.noise(q * 2.3) * rough * 0.45)
    m = ob.modifiers.new("d", "DECIMATE"); m.ratio = min(1, target / max(1, len(ob.data.polygons) * 2))
    bpy.ops.object.modifier_apply(modifier="d")
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bpy.data.objects.remove(ob, do_unlink=True)
    if leaves:                                       # touffes de feuilles : losanges pliés, plantés en surface, tournés vers l'extérieur
        bm.normal_update()
        lay = bm.verts.layers.float_vector.new("nrm")
        fs = list(bm.faces); ar = [f.calc_area() for f in fs]
        spots = [(f.calc_center_median(), f.normal.copy()) for f in random.choices(fs, ar, k=leaves)]
        for c, n in spots:
            t = n.orthogonal().normalized(); a = random.random() * 6.28
            t = (t * math.cos(a) + n.cross(t) * math.sin(a) + n * random.uniform(0.15, 0.75) - Vector((0, 0, 0.25))).normalized()
            b = n.cross(t).normalized(); L = leaf * random.uniform(0.7, 1.35)
            o = c + n * 0.02
            pts = [o - t * L * 0.25, o + t * L * 0.4 + b * L * 0.42, o + t * L * 1.05 - n * L * 0.12, o + t * L * 0.4 - b * L * 0.42]
            vs = [bm.verts.new(q) for q in pts]
            sh = random.uniform(-0.22, 0.22)
            for v in vs:
                v[lay] = (n + Vector((sh, sh * 0.6, sh))).normalized()
            for tri in ((0, 1, 2), (0, 2, 3)):
                f = bm.faces.new([vs[k] for k in tri]); f.material_index = 3
    for path in trunk:
        tube(bm, path, 1)
    zs = [b[2] - b[3] for b in balls]; ze = [b[2] + b[3] for b in balls]
    z0, z1 = min(zs), max(ze)

    def col(co, n, mi):
        if mi == 1:
            if bark2 and noise.noise(Vector((co.x * 2, co.y * 2, co.z * 3.1))) > 0.12:
                return H(bark2)
            return H(trunkcol)
        h = (co.z - z0) / (z1 - z0)
        # creux entre deux boules : sombre (occlusion) ; dessus et bosses : clair
        d = min((Vector((co.x - b[0], co.y - b[1], co.z - b[2])).length / b[3]) for b in balls)
        c = mix(dark, mid, h * 1.25 + n.z * 0.35 + 0.05)
        c = mix(c, light, max(0, n.z * 0.75 + h * 0.6 - 0.62))
        crease = max(0, 1.02 - d) * 1.6
        if mi == 3:
            return mix(c, light, 0.12 + 0.25 * max(0, n.z)) * 1.04
        return c * (1 - min(0.35, crease)) * (0.80 + 0.2 * max(0, min(1, n.z + 0.7)))
    return finish(name, bm, col)


def rock(name, r, sc, seed, cut):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in bm.verts:
        q = v.co.normalized() * 1.4 + Vector((seed, seed * 2, 0))
        k = 1 + noise.noise(q) * 0.45 + noise.noise(q * 2.7) * 0.16
        v.co = Vector((v.co.x * sc[0] * k, v.co.y * sc[1] * k, max(-r * 0.25, v.co.z * sc[2] * k)))
    for n, d in cut:                                 # pans coupés nets
        n = Vector(n).normalized()
        for v in bm.verts:
            e = v.co.dot(n) - d * r
            if e > 0:
                v.co -= n * e * 0.92
    g1, g2, moss = H("8f8a80"), H("b9b2a4"), H("6f9a3c")

    def col(co, n, mi):
        c = mix(g1, g2, 0.5 + 0.5 * n.z) * (0.72 + 0.28 * min(1, max(0, co.z / r + 0.3)))
        if n.z > 0.72 and noise.noise(co * 0.9) > -0.12:
            c = mix(c, moss, 0.75)
        return c
    return finish(name, bm, col, smooth=False)


OBS = [
    pine("Sapin1", 17.0, 3.7, 6, 8, H("12492f"), H("257a3a"), H("7dbb45")),
    pine("Sapin2", 11.5, 3.9, 4, 9, H("174f36"), H("2f8a48"), H("93c94f")),
    blob("Chene", [(0, 0, 7.4, 3.0), (2.5, 0.4, 6.3, 2.2), (-2.3, 0.9, 6.5, 2.3), (0.5, -2.3, 6.2, 2.1), (-0.4, 2.3, 6.4, 2.1), (0.8, 0.3, 9.5, 2.1), (-1.3, -0.9, 8.9, 1.8)],
         [[((0, 0, -0.6), 0.75), ((0, 0, 0.5), 0.5), ((0.1, 0, 3.0), 0.38), ((0.2, 0, 5.4), 0.3)],
          [((0.1, 0, 2.7), 0.26), ((1.7, 0.2, 5.2), 0.14)], [((0.1, 0, 3.1), 0.24), ((-1.6, 0.6, 5.4), 0.13)]],
         H("1f6a2a"), H("48a532"), H("a9dc4c"), 420, 0.42, leaves=330, leaf=0.95),
    blob("Bouleau", [(0, 0, 8.6, 1.9), (0.9, 0.4, 6.9, 1.7), (-0.9, -0.3, 6.6, 1.7), (0.1, -0.5, 5.0, 1.5), (0.1, 0.4, 10.3, 1.25)],
         [[((0, 0, -0.6), 0.36), ((0.1, 0, 3.0), 0.24), ((0, 0, 6.0), 0.16)]],
         H("b0761a"), H("e8ac24"), H("ffe066"), 300, 0.36, leaves=240, leaf=0.75, rough=0.3, trunkcol="ece8dc", bark2="3b3632"),
    blob("Buisson", [(0, 0, 0.9, 1.35), (1.35, 0.2, 0.7, 1.0), (-1.25, 0.3, 0.75, 1.05), (0.2, -0.9, 0.6, 0.95), (0.1, 0.4, 1.6, 0.85)], [],
         H("1d6228"), H("3f9a34"), H("9ad44c"), 160, 0.24, leaves=120, leaf=0.6, rough=0.22),
    rock("Rocher1", 2.0, (1.25, 0.95, 0.95), 1.3, [((0.6, -0.5, 0.7), 0.72), ((-0.7, -0.3, 0.5), 0.8), ((0, 0.2, 1), 0.85)]),
    rock("Rocher2", 2.0, (0.9, 0.85, 1.5), 4.1, [((0.7, 0.4, 0.5), 0.7), ((-0.5, -0.8, 0.4), 0.74), ((0.1, 0, 1), 1.25)]),
]
for o in bpy.context.view_layer.objects:
    o.select_set(o in OBS)
path = os.path.join(K.OUTDIR, "nature.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7)
print("BLENDER export", path, {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OBS})
for k, o in enumerate(OBS):
    o.location = ((k - 3) * 8.5, 0, 0)
K.preview("nature", (12,), target=(0, 0, 6), dist=62, lens=38, size=1500, elev=10)
