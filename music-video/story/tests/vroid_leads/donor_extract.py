"""Artist-made locks from a CC0 VRoid sample -> src/<name>.npz (rings of 4 points per lock: left, front, right, back;, metres from the head bone).
usage: donor_extract.py FILE.vrm NAME"""
import sys, bpy, numpy as np, leads as Ld
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
bpy.ops.wm.read_factory_settings(use_empty=True); import io_scene_vrm; a = bpy.context.preferences.addons.new(); a.module = 'io_scene_vrm'; io_scene_vrm.register()
arm, ms = Ld.imp(sys.argv[1]); hb = np.array(arm.matrix_world @ arm.data.bones['J_Bip_C_Head'].head_local); locks, bad = [], 0
for h in [o for o in ms if o.name.startswith('Hair')]:
    me = h.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); W = np.array(h.matrix_world); V = V @ W[:3, :3].T + W[:3, 3] - hb
    E = np.array([e.vertices[:] for e in me.edges]); n, l = cc(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(V), len(V))), False); I = [np.where(l == i)[0] for i in range(n)]; big = [i for i in I if len(i) >= 12]
    adj = [[] for _ in V]
    for a_, b_ in E: adj[a_].append(b_); adj[b_].append(a_)
    used = set()
    def grow(isl, cap):                  # rows of 3 from the root cap down
        row = [v for v in isl if np.linalg.norm(V[cap] - V[v], axis=1).min() < 2e-5]; seen = set(); out = []
        while len(row) == 3:
            mid = next((v for v in row if sum(w in row for w in adj[v]) == 2), None)
            if mid is None: return None
            e = [v for v in row if v != mid]
            if out and np.linalg.norm(V[e[0]] - V[out[-1][0]]) + np.linalg.norm(V[e[1]] - V[out[-1][2]]) > np.linalg.norm(V[e[1]] - V[out[-1][0]]) + np.linalg.norm(V[e[0]] - V[out[-1][2]]): e = e[::-1]
            out.append([e[0], mid, e[1]]); seen |= set(row); row = sorted({w for v in row for w in adj[v]} - seen)
        return V[np.array(out)] if out and len(seen) == len(isl) else None
    k = 0
    while k + 3 < n:
        A, B, C_, D = I[k:k + 4]
        if len(A) == len(B) and len(A) >= 9 and len(C_) == 4 and len(D) == 4:
            f, b = grow(A, C_), grow(B, C_)
            if f is not None and b is not None and len(f) == len(b):
                if np.linalg.norm(f[0, 0] - b[0, 0]) > np.linalg.norm(f[0, 0] - b[0, 2]): b = b[:, ::-1]
                locks.append(np.stack([f[:, 0], f[:, 1], f[:, 2], b[:, 1]], 1))
            else: bad += 1
            k += 4
        else: k += 1; bad += 1
if '-v' in sys.argv:
    for i, r in enumerate(locks): c = r.mean(1); print(i, len(r), 'root', c[0].round(3), 'tip', c[-1].round(3), 'w', np.linalg.norm(r[:, 0] - r[:, 2], axis=1).max().round(3), 'th', np.linalg.norm(r[:, 1] - r[:, 3], axis=1).max().round(3), 'step', np.linalg.norm(np.diff(c, axis=0), axis=1).max().round(3))
np.savez(f'{Ld.H}/src/{sys.argv[2]}.npz', n=[len(r) for r in locks], p=np.concatenate(locks)); print('locks', len(locks), 'skipped', bad)
