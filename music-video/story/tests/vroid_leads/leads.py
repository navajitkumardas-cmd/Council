"""HIM and HER on CC0 VRoid bases (OpenGameArt "VRoid Studio CC0 models"): aged-up proportions, repainted clothes,
cast-shadow-free two-tone shading and ink hulls. usage: leads.py him|her OUT [size]"""
import sys, os, math, bpy, bmesh, numpy as np
from PIL import Image
from mathutils import Vector, Matrix, Quaternion
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.environ.get('VRM_ADDON', '/home/user/saturday06/VRM-Addon-for-Blender/src')]
import paint as P, polish as Q, hair as Hr, graft as Gr
R = math.radians
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def imp(f):
    before = set(bpy.data.objects); bpy.ops.import_scene.vrm(filepath=f); n = [o for o in bpy.data.objects if o not in before]
    return next(o for o in n if o.type == 'ARMATURE'), [o for o in n if o.type == 'MESH']
def img(mat):
    try: i = mat.vrm_addon_extension.mtoon1.pbr_metallic_roughness.base_color_texture.index.source
    except Exception: i = None
    i = i or next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image)
    t = f'/tmp/_v{os.getpid()}.png'; i.filepath_raw = t; i.file_format = 'PNG'; i.save(); return Image.open(t).copy()
def warp_all(objs, arm, fn):
    for o in objs:
        me = o.data; mw = np.array(o.matrix_world); inv = np.linalg.inv(mw)
        for kb in ([me.vertices] if not me.shape_keys else [me.vertices] + [k.data for k in me.shape_keys.key_blocks]):
            c = np.zeros(len(kb) * 3, np.float32); kb.foreach_get('co', c); c = c.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
            c = fn(c.astype(np.float64)); c = c @ inv[:3, :3].T + inv[:3, 3]; kb.foreach_set('co', c.astype(np.float32).ravel())
        me.update()
    if arm:
        bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
        for b in arm.data.edit_bones: h, t = fn(np.array([b.head[:], b.tail[:]], np.float64)); b.head, b.tail = h, t
        bpy.ops.object.mode_set(mode='OBJECT')
def head_warp(who, ez, ex, chin):
    """Age the face: longer, squarer jaw, shorter eye openings, lower brows."""
    lid, jaw, wid = (.66, 1.20, .10) if who == 'him' else (.66, 1.17, .02)
    def f(p):
        p = p.copy(); x, y, z = p.T; front = 1 - ss(y, -.045, .01); low = ss(ez - .012 - z, 0, .05) * front
        z2 = z - low * (jaw - 1) * (ez - z); x2 = x * (1 + wid * low * (1 - ss(ez - z, .085, .13) * .3))
        z2 = z2 if who != 'him' else z2 - .004 * front * np.exp(-((z - ez - .03) / .02) ** 2); g = np.exp(-((np.abs(x) - ex) / .034) ** 2 - ((z - ez) / .024) ** 2) * front
        ear = np.maximum(0, np.abs(x2) - .080) * ss(y, -.05, -.02) * ss(z, 1.53, 1.56); x2 = x2 - np.sign(x2) * ear * .55
        return np.stack([x2, y, z2 - g * (1 - lid) * (z - ez)], -1)
    return f
def body_warp(who):
    wide, slim, hs = (1.2, 1.06, .95) if who == 'him' else (.97, .9, .98)
    def f(p):
        p = p.copy(); x, y, z = p.T; a = np.abs(x); s = np.sign(x); arm = a > .15
        k = 1 + (wide - 1) * ss(z, 1.02, 1.38); hips = 1 if who == 'him' else 1.06
        k = k * (slim if who == 'her' else 1) if who == 'her' else k
        k = np.where(z < 1.02, (hips if who == 'her' else 1.0) * (1.1 if who == 'her' else 1.06), k) if False else k
        x2 = np.where(arm, s * (.15 * wide + (a - .15) * .97), x * k); th = 1.12 if who == 'him' else .9
        z2 = np.where(arm & (z > 1.2), 1.396 + (z - 1.396) * th, z); y2 = np.where(z < 1.44, y * (1.12 if who == 'him' else .95), y)
        h = ss(z, 1.455, 1.50) * (1 - arm); c = np.array([0, 0, 1.50])
        return np.stack([x2 + h * (0 - x2) * (1 - hs), y2 + h * (c[1] - y2) * (1 - hs), z2 + h * (c[2] - z2) * (1 - hs)], -1)
    return f
KEYL = Vector((-.55, -.62, .56)).normalized()
def toon(name, path, shade, bias=0., alpha=False, soft=.03, occl=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); g = N('ShaderNodeNewGeometry'); d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = KEYL
    r = N('ShaderNodeMapRange'); r.inputs[1].default_value = bias - soft; r.inputs[2].default_value = bias + soft; L(g.outputs['Normal'], d.inputs[0]); L(d.outputs['Value'], r.inputs[0])
    mul = N('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; mul.inputs[7].default_value = (*shade, 1); L(t.outputs[0], mul.inputs[6])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; src_ = r.outputs[0]
    if occl: at = N('ShaderNodeAttribute'); at.attribute_name = occl; ml = N('ShaderNodeMath'); ml.operation = 'MULTIPLY'; st = N('ShaderNodeMapRange'); st.inputs[1].default_value = -.0015; st.inputs[2].default_value = .0015; L(at.outputs['Fac'], st.inputs[0]); L(st.outputs[0], ml.inputs[0]); L(r.outputs[0], ml.inputs[1]); src_ = ml.outputs[0]
    L(src_, mx.inputs[0]); L(mul.outputs[2], mx.inputs[6]); L(t.outputs[0], mx.inputs[7])
    e = N('ShaderNodeEmission'); L(mx.outputs[2], e.inputs[0]); o = N('ShaderNodeOutputMaterial')
    if alpha: tr = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); L(t.outputs[1], x.inputs[0]); L(tr.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])
    else: L(e.outputs[0], o.inputs[0])
    return m
def ink():
    m = bpy.data.materials.new('ink'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    g = N('ShaderNodeNewGeometry'); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (.012, .008, .009, 1); t = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); lp = N('ShaderNodeLightPath')
    L(g.outputs['Backfacing'], x.inputs[0]); L(e.outputs[0], x.inputs[1]); L(t.outputs[0], x.inputs[2]); o = N('ShaderNodeOutputMaterial'); L(x.outputs[0], o.inputs[0]); return m
def split(o, pick):
    """Separate faces whose material index satisfies pick into a new object."""
    n = o.copy(); n.data = o.data.copy(); bpy.context.scene.collection.objects.link(n)
    for ob, keep in ((o, lambda i: not pick(i)), (n, pick)):
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.material_index)], context='FACES'); bm.to_mesh(ob.data); bm.free()
    return n
def collar(who, arm, mat_col, hz):
    """Open collar with two folded points, following the neck."""
    him = who == 'him'; vs, fs = [], []; n = 28; w = 1.10 if him else .95
    rows = [(.056, .050, 1.462, .0), (.066, .062, 1.500, .0), (.094, .074, 1.488, .0), (.152, .094, 1.428, 1.)]
    for j, (rx, ry, z, tip) in enumerate(rows):
        for i in range(n + 1):
            a = R(-90 + 26 + (360 - 52) * i / n); e = min(i, n - i) / n; pt = max(0, 1 - e * 5)
            vs.append((rx * w * math.cos(a) * (1 + .05 * tip * pt), .012 + ry * w * math.sin(a) * (1 + .22 * tip * pt), z - tip * pt * .02 - (0 if tip else pt * .012)))
    for j in range(len(rows) - 1):
        for i in range(n): a = j * (n + 1) + i; fs.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new('collar'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('collar', me); bpy.context.scene.collection.objects.link(o)
    uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', (.5, .5)) for i in range(len(uv.data))]
    for p in me.polygons: p.use_smooth = True
    s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = 2; me.materials.append(mat_col); g = o.vertex_groups.new(name='J_Bip_C_UpperChest'); g.add(range(len(vs)), 1, 'REPLACE'); o.parent = arm; o.modifiers.new('arm', 'ARMATURE').object = arm; return o
def build(who):
    bpy.ops.wm.read_factory_settings(use_empty=True); import io_scene_vrm
    a = bpy.context.preferences.addons.new(); a.module = 'io_scene_vrm'; io_scene_vrm.register()
    arm, ms = imp(H + '/src/HairSample_Male.vrm'); by = lambda k, l: next(o for o in l if o.name.startswith(k)); body = by('Body', ms); face, hair = by('Face', ms), [by('Hair', ms)]
    im = {s.material.name.split('_')[3]: img(s.material) for s in body.material_slots}; ez, ex, chin = 1.603, .040, 1.496
    if who == 'her':
        for o in [face] + hair: bpy.data.objects.remove(o)
        known = set(bpy.data.objects)
        arm2, m2 = imp(H + '/src/AvatarSample_D.vrm'); face = by('Face', m2); b2 = by("Body", m2); hf = by("Hair", m2); idx = {i for i, s in enumerate(b2.material_slots) if 'HairBack' in s.material.name}
        back = split(b2, lambda i: i in idx); bpy.data.objects.remove(b2); hair = [hf, back]; off = np.array([0, -.014, .157]); warp_all([face] + hair, None, lambda p: p + off)
        ez = 1.445 + .157; ex = .041
        def longer(p): p = p.copy(); d = np.maximum(0, 1.60 - p[:, 2]); p[:, 2] -= d * .20; p[:, :2] *= (1 + .5 * d)[:, None]; return p
        warp_all(hair, None, longer)
        for o in [face] + hair:
            o.vertex_groups.clear(); o.vertex_groups.new(name='J_Bip_C_Head').add(range(len(o.data.vertices)), 1, 'REPLACE'); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
            for md in list(o.modifiers): o.modifiers.remove(md)
            o.parent = arm; o.modifiers.new('arm', 'ARMATURE').object = arm
        bpy.data.objects.remove(arm2)
    fi = {s.material.name: img(s.material) for s in face.material_slots}; hi = [(o, s, img(s.material)) for o in hair for s in o.material_slots if s.material]
    def islands(o, test):
        bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); dead = []
        for v in bm.verts:
            if v in seen: continue
            st, grp = [v], []; seen.add(v)
            while st:
                a_ = st.pop(); grp.append(a_)
                for e in a_.link_edges:
                    b_ = e.other_vert(a_)
                    if b_ not in seen: seen.add(b_); st.append(b_)
            if test(np.array([g.co[:] for g in grp]), {f.material_index for g in grp for f in g.link_faces}): dead += grp
        bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(o.data); bm.free(); return len(dead)
    if who == 'him':
        print('ahoge', islands(hair[0], lambda c, m: c[:, 2].max() > 1.795 or (np.ptp(c[:, 0]) < .1 and c[:, 2].min() > 1.74)))
        fringe = lambda c, m: c[:, 1].max() > .085 and np.abs(c[:, 0]).max() < .105 and c[:, 2].min() < 1.70 and c[:, 1].min() > -.02
        print('fringe', islands(hair[0], fringe))
        def crop(p):
            p = p.copy(); fr = (1 - ss(p[:, 1], -.085, -.045)); d = np.maximum(0, 1.685 - p[:, 2]); p[:, 2] += fr * d * .48; p[:, 0] += fr * d * .35 * np.sin(p[:, 0] * 60 + .8); return p
        warp_all(hair, None, crop)
    else:
        print('clip', islands(hair[0], lambda c, m: 1 in m))
        print('fringe', islands(hair[0], lambda c, m: c[:, 1].max() > .070 and np.abs(c[:, 0]).max() < .085 and c[:, 1].min() > -.03))
        def part(p):
            p = p.copy(); x, y, z = p.T; fr = 1 - ss(y, -.075, -.03); d = np.maximum(0, 1.715 - z); s_ = np.sign(x - .006); far = np.exp(-((x - .006) / .05) ** 2)
            p[:, 0] += fr * s_ * np.minimum(d, .12) * .42 * far; p[:, 2] += fr * d * .42 * np.exp(-((x - .012) / .042) ** 2); low = np.maximum(0, 1.60 - z)
            wv = np.sin(z * 42 + np.round(np.arctan2(x, y) * 5) * 1.7); p[:, 0] += low * (.10 * wv + .16 * np.sign(x)); p[:, 1] += low * (.10 * np.cos(z * 37 + x * 40) + .08 * np.sign(y)); return p
        warp_all(hair, None, part)
    warp_all([face], None, head_warp(who, ez, ex, chin))
    # hood and strings go
    gi = {g.index for g in body.vertex_groups if 'Hood' in g.name}; bm = bmesh.new(); bm.from_mesh(body.data); dl = bm.verts.layers.deform.active
    ul = bm.loops.layers.uv.active; tp = next(i for i, s in enumerate(body.material_slots) if 'Tops' in s.material.name); kill = []
    for f in bm.faces:
        if f.material_index != tp: continue
        u = sum((l[ul].uv.x % 1) for l in f.loops) / len(f.loops) * 2048; v = (1 - sum((l[ul].uv.y % 1) for l in f.loops) / len(f.loops)) * 2048
        ct = f.calc_center_median(); nk = abs(ct.x) < .14 and v < 895
        if nk or (v < 880 and 625 < u < 1427) or (v < 170) or sum(sum(w for g, w in x[dl].items() if g in gi) for x in f.verts) / len(f.verts) > .3: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(body.data); bm.free()
    tv = sorted({v for p in body.data.polygons if p.material_index == tp for v in p.vertices}); cut = .64 if who == 'him' else .50
    for i in tv:                                        # cropped jacket, closer at the hem
        c = body.data.vertices[i].co; low = float(ss(1.2 - c.z, 0, .3))
        if abs(c.x) < .2 and c.z < 1.2: k = 1 - (.10 if who == 'him' else .02) * low; c.x *= k; c.y *= k; c.z = 1.2 - (1.2 - c.z) * cut
    gl = body.data.materials.__len__(); hand = [p.index for p in body.data.polygons if p.material_index == next(i for i, s in enumerate(body.material_slots) if 'Body' in s.material.name) and min(abs(body.data.vertices[v].co.x) for v in p.vertices) > .585]
    warp_all([body, face] + hair, arm, body_warp(who))
    if who == 'her':                                   # straighter, looser jeans
        ti = next(i for i, s in enumerate(body.material_slots) if 'Bottoms' in s.material.name); vs = sorted({v for p in body.data.polygons if p.material_index == ti for v in p.vertices})
        for v in vs:
            c = body.data.vertices[v].co; cx = math.copysign(.066, c.x); k = 1 + .32 * float(ss(1.0 - c.z, .1, .35))
            if c.z < .34: k *= .62 + .38 * float(ss(c.z, .27, .34))
            if c.z < .95: c.x = cx + (c.x - cx) * k; c.y *= k
    shi = next(i for i, s in enumerate(body.material_slots) if 'Shoes' in s.material.name)
    for i in sorted({v for p in body.data.polygons if p.material_index == shi for v in p.vertices}): c = body.data.vertices[i].co; cx = math.copysign(.049, c.x); c.x = cx + (c.x - cx) * 1.14; c.z *= 1.22
    skin = np.array([226, 172, 132]) if who == 'him' else np.array([246, 212, 184]); b = np.asarray(im['Body'].convert('RGB')).astype(np.float32); bs = P.save(skin * np.clip(b / np.array([249, 232, 214]), 0, 1.03), who + '_skin')
    sk = (.72, .50, .44); cl = (.50, .50, .62) if who == 'him' else (.66, .55, .52); jp = P.jacket(im['Tops'], who)
    M = {'Body': toon('skin', bs, sk, .12, occl='chin'), 'Tops': toon('jacket', jp, cl, .1), 'Bottoms': toon('pants', P.pants(im['Bottoms'], who), (.52, .52, .66), .1), 'Shoes': toon('shoes', P.recolor(im['Shoes'], who + '_shoes', (60, 52, 50), 1.6, .5), (.5, .5, .55), .1)}
    at_ = body.data.attributes.new('chin', 'FLOAT', 'POINT'); wm_ = body.matrix_world
    for i, v in enumerate(body.data.vertices): c = wm_ @ v.co; at_.data[i].value = (1.462 + 2.6 * c.x * c.x * 3 - .10 * c.x) - c.z if abs(c.x) < .14 and c.z > 1.3 else 1
    for s in body.material_slots: s.material = M[s.material.name.split('_')[3]]
    if who == 'him':
        body.data.materials.append(toon('glove', P.save(np.full((8, 8, 3), (38, 36, 40), np.uint8), 'glove'), cl, .15)); q = len(body.data.materials) - 1
        for p in hand: body.data.polygons[p].material_index = q
    brown = (64, 40, 28)
    for s in face.material_slots:
        n = s.material.name; k = n.split('_')[3]; i = fi[n]
        if k == 'Face': s.material = toon('face', P.face(i, who), sk, -.32, soft=.02)
        elif k == 'EyeIris': s.material = toon(k, P.recolor(i, who + '_iris', (120, 84, 62), 1.5), (1, 1, 1), -2, True)
        elif k == 'FaceBrow': s.material = toon(k, P.brow(i, who), (1, 1, 1), -2, True)
        elif k in ('FaceEyeline', 'FaceEyelash'): s.material = toon(k, P.recolor(i, who + k, (30, 18, 16), 0, 1), (1, 1, 1), -2, True)
        elif k == 'EyeWhite': s.material = toon(k, P.recolor(i, who + '_white', (238, 232, 226), .3, .7), (1, 1, 1), -2, True)
        else: p = np.asarray(i.convert('RGBA')); s.material = toon(k, P.save(p, who + k), (1, 1, 1), -2, True)
    for q, (o, s, i) in enumerate(hi):
        L = P.lum(np.asarray(i.convert('RGB'))); L = (L - np.percentile(L, 5)) / (np.percentile(L, 97) - np.percentile(L, 5) + 1e-6)
        c = P.ramp(L, [(0, (26, 19, 18)), (.55, (36, 26, 24)), (.8, (46, 34, 30)), (.93, (88, 68, 58)), (1, (96, 74, 62))] if who == 'him' else [(0, (46, 31, 26)), (.45, (58, 39, 32)), (.8, (64, 43, 35)), (.94, (104, 75, 60)), (1, (112, 82, 66))])
        al = np.asarray(i.convert('RGBA'))[..., 3:]; s.material = toon(f'hair{q}', P.save(np.dstack([c, al]), f'{who}_hair{q}'), (.55, .5, .56), .05, True)
    col = P.save(np.full((8, 8, 3), (34, 35, 41) if who == 'him' else (238, 224, 196), np.uint8), who + '_collar'); co = collar(who, arm, toon('collar', col, cl, .12), 0)
    bi_ = next(i for i, s in enumerate(body.data.materials) if s.name == 'skin'); body.data.materials.append(toon('under', col, cl, .12)); un = len(body.data.materials) - 1; wm_ = body.matrix_world
    for p in body.data.polygons:                       # skin that the jacket should cover never shows, however he bends
        c_ = wm_ @ p.center
        if p.material_index == bi_ and 1.0 < c_.z < 1.475 and (abs(c_.x) > .088 or c_.y > .035) and abs(c_.x) < .56 and not (abs(c_.x) < .07 and c_.z > 1.44): p.material_index = un
    eb = {s.material.name: i for i, s in enumerate(face.material_slots)}; mw = np.array(face.matrix_world)
    def pick(n): return sorted({v for p in face.data.polygons if p.material_index == eb[n] for v in p.vertices})
    kbs = [face.data.vertices] + [k.data for k in face.data.shape_keys.key_blocks]; bi = pick('FaceBrow'); ii = sorted(set(pick('EyeIris')) | set(pick('EyeHighlight')))
    uvb = {}; ul = face.data.uv_layers.active.data
    for p in face.data.polygons:
        if p.material_index == eb['FaceBrow']:
            for l_ in p.loop_indices: uvb[face.data.loops[l_].vertex_index] = ul[l_].uv.y
    bz = np.array([uvb[v] for v in bi]); bz = (bz - bz.mean()) / (np.ptp(bz) + 1e-6)
    for kb in kbs:
        c = np.zeros(len(kb) * 3, np.float32); kb.foreach_get('co', c); c = c.reshape(-1, 3); q = c[bi]
        q[:, 2] += bz * (.0085 if who == 'him' else .001); q[:, 1] += .0012; c[bi] = q
        if who == 'her':
            q = c[ii]; sg = np.sign(q[:, 0])
            for k in (-1, 1): m_ = sg == k; o_ = (q[m_].min(0) + q[m_].max(0)) / 2; q[m_] = o_ + (q[m_] - o_) * [.88, 1, .88]
            c[ii] = q
        kb.foreach_set('co', c.ravel())
    for k in face.data.shape_keys.key_blocks:
        if k.name.endswith('MTH_Fun'): k.value = .62 if who == 'him' else .2
    bv = Q.world_bvh(body); ex_ = []; hs_ = .95 if who == 'him' else .98
    cols = [(38, 29, 27), (24, 18, 18), (104, 84, 74)] if who == 'him' else [(66, 45, 37), (44, 30, 26), (134, 101, 82)]
    cm = toon('locks', P.save(Gr.texture(cols), who + '_locks'), (.50, .46, .54), -.02)
    for h_ in hair: bpy.data.objects.remove(h_)
    import mathutils.bvhtree; vv, ff = [], []
    for o_ in (face, body):
        b_ = len(vv); vv += [o_.matrix_world @ v.co for v in o_.data.vertices]; ff += [[b_ + i for i in p.vertices] for p in o_.data.polygons if o_.data.materials[p.material_index].name in ('face', 'skin')]
    hd, hh, cp = getattr(Gr, who)(mathutils.bvhtree.BVHTree.FromPolygons(vv, ff), cm, np.array(arm.matrix_world @ arm.data.bones['J_Bip_C_Head'].head_local)); Q.hang(hh, arm, 'J_Bip_C_Head'); Q.hang(cp, arm, 'J_Bip_C_Head'); hair = [hh, cp]
    leather = toon('lapel', P.save(np.full((8, 8, 3), (40, 40, 46), np.uint8), 'lapel') if who == 'him' else col, cl, -.05); steel = toon('steel', P.save(np.full((8, 8, 3), (176, 178, 184), np.uint8), 'steel'), (.5, .5, .6), .2); boot = toon('boot', P.save(np.full((8, 8, 3), (44, 39, 38), np.uint8), who + '_boot'), (.45, .45, .5), .15); sole = toon('sole', P.save(np.full((8, 8, 3), (22, 20, 21), np.uint8), 'sole'), (.6, .6, .6), .1)
    inkp = toon('inkp', P.save(np.full((8, 8, 3), (12, 10, 11), np.uint8), 'inkp'), (1, 1, 1), -2); D_ = Q.drape
    def lay(n_, poly, bv_, m_, off): ex_.append(D_('collarink' if n_ == 'collarpt' else 'lapelink', Q.grow(poly, .0032), bv_, inkp, off - .0035)); return D_(n_, poly, bv_, m_, off)
    for k in (-1, 1):
        if who == 'him':
            ex_ += [lay('lapel', [(k * x, z) for x, z in ((.050, 1.462), (.118, 1.462), (.162, 1.402), (.128, 1.378), (.158, 1.345), (.050, 1.205))], bv, leather, .016), lay('collarpt', [(k * x, z) for x, z in ((.046, 1.480), (.100, 1.486), (.150, 1.420), (.085, 1.402))], bv, leather, .027)]
            for x, z in ((.132, 1.420), (.138, 1.352)): h_ = bv.ray_cast(Vector((k * x, -.6, z)), Vector((0, 1, 0)))[0]; ex_.append(Q.ring([(k * x, h_.y - .019, z), (k * x, h_.y - .010, z)], .0052, steel, 'stud'))
        else:
            ex_.append(lay('collarpt', [(k * x, z) for x, z in ((.040, 1.474), (.098, 1.478), (.160, 1.392), (.066, 1.378))], bv, toon('flower%d' % k, P.flower(k), cl, -.05), .016))
            A_, B_ = Vector((k * .050, -.050, 1.452)), Vector((k * .076, -.088, 1.440)); black = toon('cup', P.save(np.full((8, 8, 3), (46, 45, 50), np.uint8), 'cup'), (.5, .5, .6), .25); ex_ += [Q.ring([A_, A_.lerp(B_, .45)], .026, sole, 'pad', 20), Q.ring([A_.lerp(B_, .45), A_.lerp(B_, .9), B_], [.029, .029, .023], black, 'cup', 20)]
        fx = k * (.049 * (1 if who == 'him' else .95)); top = .30 if who == 'her' else .17; rr = .060 if who == 'him' else .064
        ex_.append(Q.loft('shaft', [(fx, .030, .05, .046, .056), (fx, .030, .10, .047, .054), (fx, .028, .16, .052, .056)] + ([(fx, .022, .24, rr, .066), (fx, .020, top, rr + .004, .070), (fx, .020, top + .006, rr - .004, .062)] if who == 'her' else [(fx, .026, top, .053, .057)]), boot))
        ex_.append(Q.loft('strap', [(fx, .026, .118, .050, .058), (fx, .026, .121, .055, .063), (fx, .026, .139, .056, .064), (fx, .026, .142, .051, .059)], sole)); ex_.append(Q.loft('sole', [(fx, -.040, -.002, .052, .132), (fx, -.040, .020, .054, .134), (fx, -.040, .024, .046, .126)], sole, 28))
        for o_ in ex_[-3:]: Q.hang(o_, arm, f'J_Bip_{"L" if k > 0 else "R"}_Foot')
        for o_ in ex_[:]:
            if not o_.vertex_groups: Q.hang(o_, arm, None if o_.name.startswith(('lapel', 'collarpt', 'collarink', 'stud')) else 'J_Bip_C_UpperChest', body)
    if who == 'her':
        band = [(.075 * math.sin(R(a)), .012 - .080 * math.cos(R(a)) if False else .012 + .078 * math.cos(R(a)), 1.452 - .034 * (abs(a) / 125) ** 2) for a in range(-125, 126, 12)]; b_ = Q.ring(band, .0085, sole, 'band'); Q.hang(b_, arm, 'J_Bip_C_UpperChest'); ex_.append(b_)
    ik = ink()
    for o, w in ((body, .0032), (co, .003)) + tuple((e, .0022) for e in ex_ if 'ink' not in e.name) + ((hh, .0021), (cp, .0012)):
        o.data.materials.append(ik); md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = w; md.offset = 1; md.use_flip_normals = True; md.use_rim = False; md.material_offset = 99
        if o is hh: md.vertex_group = 'inkw'; md.thickness_vertex_group = .12
    f2 = split(face, lambda i: 'face' in (face.material_slots[i].material.name if False else face.data.materials[i].name) and face.data.materials[i].name == 'face') if False else None
    # face hull: only the skin gets a line
    si = next(i for i, s in enumerate(face.material_slots) if s.material.name == 'face'); vg = face.vertex_groups.new(name='inkface'); vg.add(sorted({v for p in face.data.polygons if p.material_index == si for v in p.vertices}), 1, 'REPLACE')
    hull = face.copy(); hull.data = face.data.copy(); bpy.context.scene.collection.objects.link(hull); hull.name = 'facehull'
    if hull.data.shape_keys: hull.shape_key_clear()
    bm = bmesh.new(); bm.from_mesh(hull.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != si], context='FACES'); bm.to_mesh(hull.data); bm.free()
    hull.data.materials.clear(); hull.data.materials.append(ik)
    for p in hull.data.polygons: p.material_index = 0
    md = hull.modifiers.new('ink', 'DISPLACE'); md.strength = .0016; md.mid_level = 0
    bm = bmesh.new(); bm.from_mesh(hull.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(hull.data); bm.free(); md.strength = -.0016
    return dict(arm=arm, body=body, face=face, hair=hair, collar=co)
def aim(arm, bone, d):
    pb = arm.pose.bones[bone]; bpy.context.view_layer.update(); M_ = pb.matrix.copy(); q = (pb.tail - pb.head).normalized().rotation_difference(Vector(d).normalized())
    m = q.to_matrix().to_4x4() @ M_.to_3x3().to_4x4(); m.translation = M_.translation; pb.matrix = m
def stand(arm):
    for s, k in (('L', 1), ('R', -1)):
        aim(arm, f'J_Bip_{s}_Shoulder', (k, 0, -.12)); aim(arm, f'J_Bip_{s}_UpperArm', (k * .30, .02, -1)); aim(arm, f'J_Bip_{s}_LowerArm', (k * .13, -.16, -1)); aim(arm, f'J_Bip_{s}_Hand', (k * .05, -.2, -1)); aim(arm, f'J_Bip_{s}_UpperLeg', (k * .07, 0, -1)); aim(arm, f'J_Bip_{s}_LowerLeg', (k * .05, .03, -1))
        for f in ('Index', 'Middle', 'Ring', 'Little'):
            for j in (1, 2, 3): pb = arm.pose.bones[f'J_Bip_{s}_{f}{j}']; pb.rotation_mode = 'XYZ'
def shots(out, px=560, only='f q p bf bq bb'):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.transparent_max_bounces = 40; sc.view_settings.view_transform = 'Standard'; sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.89, .82, .69, 1)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; c = bpy.data.objects.new('c', cd); sc.collection.objects.link(c); sc.camera = c
    for n, z, s, yaw, r in (('f', 1.60, .50, 0, (px, px)), ('q', 1.60, .50, 35, (px, px)), ('p', 1.60, .5, 90, (px, px)), ('bf', .92, 1.95, 0, (px // 2, px)), ('bq', .92, 1.95, 40, (px // 2, px)), ('bb', .92, 1.95, 180, (px // 2, px))):
        if n not in only.split(): continue
        a = R(yaw); c.location = (6 * math.sin(a), -6 * math.cos(a), z); c.rotation_euler = (math.pi / 2, 0, a); cd.ortho_scale = s; sc.render.resolution_x, sc.render.resolution_y = r; sc.render.filepath = f'{out}_{n}.png'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    L = build(sys.argv[1]); stand(L['arm']); shots(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 560, sys.argv[4] if len(sys.argv) > 4 else 'f q p bf bq bb')
