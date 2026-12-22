"""Seat a VRoid lead on a bike by two-bone IK. usage: ASSETS=.../assets ride.py him|her superbike|her_naked OUT [px]"""
import sys, os, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.environ['ASSETS']]
import bpy, numpy as np; from mathutils import Vector, Matrix
import leads as Ld
def head(arm, b): return arm.matrix_world @ arm.pose.bones[b].head
def ik(arm, up, lo, tgt, pole):
    bpy.context.view_layer.update(); a = arm.pose.bones[up].head.copy(); L1 = (arm.pose.bones[lo].head - a).length; end = {'UpperArm': 'Hand', 'UpperLeg': 'Foot'}[up.split('_')[-1]]; L2 = (arm.pose.bones[up.rsplit('_', 1)[0] + '_' + end].head - arm.pose.bones[lo].head).length
    d = tgt - a; D = min(d.length, (L1 + L2) * .995); u = d.normalized(); c = (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D); h = L1 * math.sqrt(max(0, 1 - c * c)); p = pole - u * pole.dot(u); p.normalize(); k = a + u * L1 * c + p * h
    Ld.aim(arm, up, k - a); bpy.context.view_layer.update(); Ld.aim(arm, lo, tgt - arm.pose.bones[lo].head); return (a + u * D - tgt).length
def seat(arm, mo, lean=.62, look=.35, wide=0):
    bpy.context.view_layer.update(); hips = arm.pose.bones['J_Bip_C_Hips']; m = hips.matrix.copy(); m = Matrix.Rotation(lean * .45, 4, 'X') @ m; m.translation = mo['seat'] + Vector((0, .02, .115)); hips.matrix = m; bpy.context.view_layer.update()
    for b, f in (('Spine', .80), ('Chest', 1.05), ('UpperChest', 1.2), ('Neck', .55), ('Head', .12)):
        a_ = lean * f if b not in ('Neck', 'Head') else lean * f; Ld.aim(arm, 'J_Bip_C_' + b, (0, -math.sin(a_), math.cos(a_)))
    for s, k in (('L', 1), ('R', -1)):
        g = Vector((abs(mo['grips'].x) * k, mo['grips'].y, mo['grips'].z)); p = Vector((abs(mo['pegs'].x) * k, mo['pegs'].y, mo['pegs'].z)); pre = f'J_Bip_{s}_'
        Ld.aim(arm, pre + 'Shoulder', (k, -.30, -.06)); wr = g + Vector((k * .005, .085, .045)); e1 = ik(arm, pre + 'UpperArm', pre + 'LowerArm', wr, Vector((k * 1.0, .25, -.55)))
        e2 = ik(arm, pre + 'UpperLeg', pre + 'LowerLeg', p + Vector((k * .035, .075, .105)), Vector((k * .30, -1, .55))); print('miss', s, round(e1, 3), round(e2, 3)); bpy.context.view_layer.update()
        Ld.aim(arm, pre + 'Hand', (k * -.05, -.9, -.35)); Ld.aim(arm, pre + 'Foot', (k * .06, -.86, -.5)); bpy.context.view_layer.update()
        for f in ('Index', 'Middle', 'Ring', 'Little'):
            for j, (y, z) in enumerate(((-.75, -.65), (-.05, -1), (.8, -.55)), 1): Ld.aim(arm, f'{pre}{f}{j}', (0, y, z)); bpy.context.view_layer.update()
        for j in (1, 2, 3): Ld.aim(arm, f'{pre}Thumb{j}', (-k * .75, -.45, -.45)); bpy.context.view_layer.update()
def main():
    who, bike, out = sys.argv[1:4]; px = int(sys.argv[4]) if len(sys.argv) > 4 else 900
    L = Ld.build(who); own = set(bpy.data.objects); from lib3d import toon as T, bikes as Bk
    T.lights('studio'); r_, mo = getattr(Bk, bike)(); print({k: (tuple(round(x, 3) for x in v) if hasattr(v, 'x') else v) for k, v in mo.items()}); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in own and o.type == 'MESH' and not o.get('no_outline') and 'outline' not in o.modifiers]: T.outline(o, .005 * o.get('ow', 1.0))
    seat(L['arm'], mo, .80 if who == 'him' else .38)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.transparent_max_bounces = 40; sc.view_settings.view_transform = 'Standard'; sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.89, .82, .69, 1)
    # paper backdrop must not light the toon bike: camera-only background
    nt = sc.world.node_tree; lp = nt.nodes.new('ShaderNodeLightPath'); nt.links.new(lp.outputs['Is Camera Ray'], bg.inputs[1])
    cd = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cd); sc.collection.objects.link(c); sc.camera = c
    for n, yaw, z, tz, s, lens, dist in (('side', 90, .80, .80, 2.55, 0, 6), ('q', 38, 1.05, .80, 0, 60, 5.2), ('close', 40, 1.38, 1.30, 0, 85, 2.9)):
        a = math.radians(yaw); t = Vector((0, -.12 if n != 'close' else -.28, tz)); c.location = t + Vector((dist * math.sin(a), -dist * math.cos(a), z - tz)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler()
        cd.type = 'ORTHO' if s else 'PERSP'; cd.ortho_scale = s or 1; cd.lens = lens or 50; sc.render.resolution_x, sc.render.resolution_y = px, int(px * .72); sc.render.filepath = f'{out}_{n}.png'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
