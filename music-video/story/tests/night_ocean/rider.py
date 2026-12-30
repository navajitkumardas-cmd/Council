"""HIM on the superbike, side on, facing right, transparent, on twos (12 fps). Hair is simulated in a 22 m/s ride.
ASSETS=.../assets python3 rider.py OUT first last [px] | --names"""
import sys, os, math; V_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../vroid_leads'); sys.path[:0] = [V_, os.environ['ASSETS']]
import bpy, numpy as np; from mathutils import Vector, Matrix
import leads as Ld, hair as Hr, ride as Rd
L = Ld.build('him'); arm = L['arm']; own = set(bpy.data.objects); from lib3d import toon as T, bikes as Bk
T.lights('studio'); r_, mo = Bk.superbike(); bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o not in own and o.type == 'MESH' and not o.get('no_outline') and 'outline' not in o.modifiers]: T.outline(o, .005 * o.get('ow', 1.0))
NAMES = None
if '--names' in sys.argv:
    for o in bpy.data.objects:
        if o not in own: print('OBJ', o.name, o.type, o.parent and o.parent.name, [round(v, 2) for v in o.matrix_world.translation], [round(v, 2) for v in o.dimensions])
    print(mo); sys.exit()
out, a0, a1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); px = int(sys.argv[4]) if len(sys.argv) > 4 else 960
Rd.seat(arm, mo, .80); bpy.context.view_layer.update(); hb = arm.pose.bones['J_Bip_C_Head']; H0 = hb.matrix.copy()
P = Hr.Physics('him', L['hair'][0], arm); 
for o in [o for o in bpy.data.objects if o not in own and o.type == 'MESH' and any(k in o.name for k in ('fend', 'mudg', 'hugger'))]: o.hide_render = True; print('hidden', o.name)
W = {}                                          # wheels turn with real motion blur
for k in ('_fw_', '_rw_'):
    ob = [o for o in bpy.data.objects if o not in own and k in o.name and o.type == 'MESH']; ty = next(o for o in ob if 'tire' in o.name); bb = [ty.matrix_world @ Vector(b) for b in ty.bound_box]; e = bpy.data.objects.new('spin' + k, None); bpy.context.scene.collection.objects.link(e); e.location = sum(bb, Vector()) / 8; bpy.context.view_layer.update()
    for o in ob: mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_world = mw
    W[k] = e
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.cycles.transparent_max_bounces = 40; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True; sc.world = bpy.data.worlds.new('w')
cd = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cd); sc.collection.objects.link(c); sc.camera = c; cd.type = 'ORTHO'; cd.ortho_scale = 3.3; c.location = (-6, .02, .86); c.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
sc.render.resolution_x, sc.render.resolution_y = px, px * 9 // 16; os.makedirs(out, exist_ok=True)
def pose(t):                                    # small head life: road buzz and one glance down the road
    w = arm.matrix_world; M = w @ H0; o = M.translation; g = 6 * math.sin(t * 1.3); hb.matrix = w.inverted() @ Matrix.Translation(o) @ Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Rotation(math.radians(1.2 * math.sin(t * 9)), 4, 'X') @ Matrix.Translation(-o) @ M; bpy.context.view_layer.update()
pose(0); [P.step((0, 13 * min(1, i / 20), 1.0)) for i in range(48)]
for f in range(a1 * 2):
    t = f / 24; pose(t); P.step((0, 13 + 3 * math.sin(t * 2.1), 1.0))
    if f % 2 == 0 and f // 2 >= a0:
        for e in W.values():
            e.animation_data_clear()
            for q in (0, 2): e.rotation_euler.x = f * 1.9 + (q - 1) * .55; e.keyframe_insert('rotation_euler', index=0, frame=q)
            for fc in e.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        sc.frame_set(1); pose(t); sc.render.filepath = f'{out}/r_{f // 2:03d}.png'; bpy.ops.render.render(write_still=True)
