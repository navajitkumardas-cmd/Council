"""Hair physics demo: rest, head turn, gust. python3 hairtest.py him out/ht/him [px] [every] [start] [end]"""
import sys, math, os, numpy as np, bpy
import leads as Ld, hair as Hr
from mathutils import Matrix
who, out = sys.argv[1:3]; px, ev, a0, b0 = [int(v) for v in sys.argv[3:7]] if len(sys.argv) > 6 else (560, 2, 0, 120)
N = 120; ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def yaw(t): return 38 * ss(t, .7, 1.05) - 70 * ss(t, 1.45, 1.9) + 32 * ss(t, 2.3, 2.6)      # degrees
def wind(t): return 11 * ss(t, 3.0, 3.4) * (1 - ss(t, 4.4, 4.7))                             # m/s from the front
L = Ld.build(who); arm = L['arm']; Ld.stand(arm); pb = arm.pose.bones['J_Bip_C_Head']; bpy.context.view_layer.update(); M0 = pb.matrix.copy(); W = arm.matrix_world.copy()
P = Hr.Physics(who, L['hair'][0], arm)
def head(deg):
    w = W @ M0; o = w.translation; pb.matrix = W.inverted() @ Matrix.Translation(o) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation(-o) @ w; bpy.context.view_layer.update()
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.transparent_max_bounces = 40; sc.view_settings.view_transform = 'Standard'; sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.89, .82, .69, 1)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = .56; c = bpy.data.objects.new('c', cd); sc.collection.objects.link(c); sc.camera = c; a = math.radians(48); c.location = (6 * math.sin(a), -6 * math.cos(a), 1.59); c.rotation_euler = (math.pi / 2, 0, a); sc.render.resolution_x = sc.render.resolution_y = px
os.makedirs(os.path.dirname(out), exist_ok=True); head(0)
for _ in range(48): P.step()
rest = P.x.copy(); st = 0
for f in range(b0):
    t = f / 24; head(yaw(t)); P.step((0, wind(t), 0)); d = np.linalg.norm(np.diff(P.x, axis=0), axis=1); st = max(st, float((np.abs(d - P.seg) / P.seg)[~P.brk].max()))
    if f % 24 == 0: print('F', f, 'move cm', round(100 * float(np.linalg.norm(P.x - rest, axis=1).max()), 1), 'stretch', round(st, 3), 'nan', bool(np.isnan(P.x).any()), flush=True)
    if f >= a0 and f % ev == 0: sc.render.filepath = f'{out}_{f:03d}.png'; bpy.ops.render.render(write_still=True)
