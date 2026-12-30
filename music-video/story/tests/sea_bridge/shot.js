// Sea bridge at night. Place: a long low bridge over open sea, thin mist. The one thing: one tiny ember tail-light. Light: a huge moon
// low behind the bridge, warm lamps on it. Camera: one crane, from the wave tops up to the deck, riding along. The surprise: at second
// four a gold light comes up from behind and rides beside his. Our own shot; the engine (3D Animator Lite) is not in this repo.
import { THREE, V, curve, hash, lerp } from 'lite/engine.js';
import { water, pack } from 'lite/water.js';
const SECONDS = 8, SPEED = 20, DECK = 7, Z = -30, GAP = 26;
const him = (t) => SPEED * t + 1.2 * Math.sin(t * 0.7);
const her = (t) => him(t) - curve([[0, 46], [2.6, 34], [5.4, 3.4], [6.6, 2.6], [8, 2.9]])(t);
function bike(body, trim) {                        // small silhouette: enough for a figure 80 pixels tall
  const g = new THREE.Group(), M = (c, r = 0.35, m = 0.3) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m }), black = M('#08080c'), paint = M(body), cloth = M(trim, 0.7, 0);
  const flat = (pts, d, mat, z = 0) => { const s = new THREE.Shape(); s.moveTo(...pts[0]); s.splineThru(pts.slice(1).concat([pts[0]]).map((p) => new THREE.Vector2(...p))); const e = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.04, bevelSegments: 3, curveSegments: 40 }); e.translate(0, 0, -d / 2 + z); const m = new THREE.Mesh(e, mat); g.add(m); return m; };
  const limb = (a, b, r, mat, z) => { const p = V(a[0], a[1], z), q = V(b[0], b[1], z), l = p.distanceTo(q), m = new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 6, 14), mat); m.position.copy(p).lerp(q, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), q.sub(p).normalize()); g.add(m); };
  for (const x of [-0.70, 0.72]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.065, 14, 48), black); w.position.set(x, 0.31, 0); g.add(w); const h = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.09, 24), M('#33343f')); h.rotation.x = Math.PI / 2; h.position.set(x, 0.31, 0); g.add(h); }
  flat([[0.86, 0.80], [0.66, 0.99], [0.44, 1.02], [0.16, 0.92], [-0.12, 0.76], [-0.05, 0.42], [0.30, 0.30], [0.50, 0.46]], 0.22, paint); flat([[-0.10, 0.78], [-0.46, 0.82], [-0.92, 1.00], [-0.96, 0.92], [-0.60, 0.72], [-0.20, 0.66]], 0.13, paint);
  limb([0.72, 0.31], [0.50, 0.92], 0.028, M('#777a88'), 0.09); limb([-0.70, 0.31], [-0.10, 0.45], 0.04, black, 0.08);
  limb([-0.38, 0.92], [0.06, 1.26], 0.15, cloth, 0); limb([-0.02, 1.24], [0.10, 1.26], 0.16, cloth, 0); limb([0.10, 1.22], [0.22, 0.98], 0.055, cloth, 0.17); limb([0.22, 0.98], [0.50, 0.96], 0.045, cloth, 0.19);
  limb([-0.36, 0.88], [0.04, 0.76], 0.085, black, 0.15); limb([0.04, 0.76], [-0.26, 0.44], 0.062, black, 0.16);
  const hel = new THREE.Mesh(new THREE.SphereGeometry(0.145, 32, 24), paint); hel.scale.set(1.12, 1.05, 0.95); hel.position.set(0.27, 1.40, 0); g.add(hel);
  const vis = new THREE.Mesh(new THREE.SphereGeometry(0.147, 24, 16, -0.9, 1.8, 1.2, 0.7), black); vis.scale.copy(hel.scale); vis.position.set(0.275, 1.40, 0); vis.rotation.y = Math.PI; g.add(vis);
  return g;
}
export default async function (stage, q) {
  const moon = V(0.115, 0.165, -1);
  stage.sky({ sun: moon, zenith: [0.004, 0.012, 0.050], horizon: [0.022, 0.042, 0.115], glow: [0.10, 0.10, 0.17], disc: 0, lit: [0.12, 0.14, 0.27], shade: [0.010, 0.016, 0.055], ground: [0.003, 0.005, 0.014], cover: 0.46, thick: 1.0, stars: 7, seed: 0.77, size: 4096 });
  const uA = { value: V() }, uB = { value: V() }, uGold = { value: 0 };
  stage.setAir({ haze: [0.0005, 40, 0.75], steps: 40, reach: [3, 190], uniforms: { uA, uB, uGold }, medium: `uniform vec3 uA, uB; uniform float uGold;
    vec4 medium(vec3 p, vec3 d, float far) { if (p.y > 26.0) return vec4(0.0);
      float n = noise(vec3(p.x * 0.012 + uTime * 0.02, p.y * 0.06, p.z * 0.014)).r * 0.6 + noise(vec3(p.x * 0.04, p.y * 0.12 - uTime * 0.03, p.z * 0.04)).a * 0.4;
      float k = 0.018 * exp(-max(p.y, 0.0) / 5.0) * smoothstep(0.32, 0.75, n) * smoothstep(6.0, 30.0, -p.z) + 0.0012;
      vec3 l = vec3(mod(p.x, ${GAP}.0) - ${GAP / 2}.0, p.y - ${DECK + 6.6}, p.z - ${Z - 1.4}); vec3 c = vec3(1.0, 0.52, 0.18) * 2.6 / (dot(l, l) + 1.2);
      vec3 a = p - uA, b = p - uB; float ca = max(a.x, 0.0), cb = max(b.x, 0.0);
      c += vec3(0.85, 0.93, 1.0) * step(0.0, a.x) * 3.0 * exp(-dot(a.yz, a.yz) / (0.03 + 0.012 * ca * ca)) * exp(-ca / 9.0);
      c += vec3(1.0, 0.86, 0.55) * step(0.0, b.x) * 3.0 * exp(-dot(b.yz, b.yz) / (0.03 + 0.012 * cb * cb)) * exp(-cb / 9.0);
      return vec4(c + skyAt(vec3(d.x, 0.14, d.z), 6.0) * 0.8, k); }` });
  const add = (o) => { stage.scene.add(o); return o; }, glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), r = x.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, '#fff'); r.addColorStop(0.12, 'rgba(255,255,255,.55)'); r.addColorStop(0.4, 'rgba(255,255,255,.10)'); r.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = r; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const glow = (col, s) => { const g = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); g.scale.set(s, s, 1); return g; };
  const disc = add(new THREE.Mesh(new THREE.CircleGeometry(92, 96), new THREE.ShaderMaterial({ vertexShader: 'varying vec2 v; void main() { v = position.xy / 92.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec2 v; float h(vec2 p) { return fract(sin(dot(p, vec2(12.9, 78.2))) * 43758.5); } float n(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + 1.0), f.x), f.y); }
      void main() { float m = 0.6 * n(v * 2.6 + 4.0) + 0.3 * n(v * 6.0) + 0.1 * n(v * 14.0); vec3 c = mix(vec3(1.15, 1.08, 0.88), vec3(0.80, 0.80, 0.76), smoothstep(0.36, 0.72, m)); gl_FragColor = vec4(c * (0.80 + 0.2 * sqrt(max(0.0, 1.0 - dot(v, v)))), 1.0); }` })));
  const key = add(new THREE.DirectionalLight('#aebfff', 1.6)); add(key.target);
  // the bridge
  const conc = stage.weather(new THREE.MeshStandardMaterial({ color: '#4c4f60', roughness: 0.85 })), iron = new THREE.MeshStandardMaterial({ color: '#23242e', roughness: 0.5, metalness: 0.5 });
  const box = (w, h, d, x, y, z, m) => { const b = add(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m)); b.position.set(x, y, z); return b; };
  box(1400, 0.35, 6.4, 100, DECK - 0.18, Z - 1.2, conc); box(1400, 1.0, 0.9, 100, DECK - 0.8, Z + 0.9, conc); box(1400, 1.0, 0.9, 100, DECK - 0.8, Z - 3.4, conc); box(1400, 0.05, 0.05, 100, DECK + 0.62, Z + 1.9, iron); box(1400, 0.05, 0.05, 100, DECK + 0.36, Z + 1.9, iron);
  const posts = add(new THREE.InstancedMesh(new THREE.BoxGeometry(0.06, 0.65, 0.06), iron, 460)), m4 = new THREE.Matrix4(); for (let i = 0; i < 460; i++) posts.setMatrixAt(i, m4.makeTranslation(-250 + i * 1.7, DECK + 0.32, Z + 1.9)); posts.frustumCulled = false;
  const bulbs = [];
  for (let i = -9; i < 24; i++) { const x = GAP / 2 + i * GAP; for (const z of [Z + 0.6, Z - 3.2]) { const p = add(new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.95, DECK + 3, 20), conc)); p.position.set(x + GAP / 2, DECK / 2 - 2, z); } box(1.9, 0.9, 6, x + GAP / 2, DECK - 1.6, Z - 1.3, conc);
    const p = add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.10, 7, 10), iron)); p.position.set(x, DECK + 3.5, Z - 3.6); box(0.07, 0.07, 2.2, x, DECK + 6.95, Z - 2.5, iron); const b = add(new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.10, 0.7), new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 3.0, 1.2) }))); b.position.set(x, DECK + 6.85, Z - 1.6); const g = add(glow(new THREE.Color(1.0, 0.50, 0.17), 5.2)); g.position.set(x, DECK + 6.8, Z - 1.4); bulbs.push(x); }
  const spots = [0, 1, 2, 3].map(() => add(new THREE.PointLight('#ff9a48', 95, 26, 2)));
  // a far shore with a town
  for (let i = 0; i < 1100; i++) { if (i === 0) { stage.town = add(new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial(), 1100)); stage.town.frustumCulled = false; } const x = lerp(-700, 900, hash(i, 1)), y = 3 + 34 * Math.pow(hash(i, 2), 2.6) * (0.5 + 0.5 * Math.sin(x * 0.011 + 2)), s = 1.1 + 1.0 * hash(i, 3), k = hash(i, 4); stage.town.setMatrixAt(i, m4.makeScale(s, s * 0.8, 1).setPosition(x, y, -760)); stage.town.setColorAt(i, new THREE.Color(...(k < 0.6 ? [1.3, 0.72, 0.28] : k < 0.85 ? [0.5, 1.1, 1.3] : [1.3, 0.35, 0.8])).multiplyScalar(1.2 + 2.2 * hash(i, 5))); }
  const land = box(2600, 5, 20, 100, 0.5, -775, new THREE.MeshBasicMaterial({ color: '#04060f' }));
  // two riders
  const A = add(bike('#3a070c', '#07070b')), B = add(bike('#3b2608', '#15110d'));
  const lamp = (g, tail, s) => { const h = glow(new THREE.Color(1.5, 1.6, 1.7), 0.9); h.position.set(0.92, 0.86, 0.2); g.add(h); const r = glow(tail, s); r.position.set(-0.98, 0.98, 0.15); g.add(r); const c = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), new THREE.MeshBasicMaterial({ color: tail.clone().multiplyScalar(2.5) })); c.position.set(-0.97, 0.97, 0); g.add(c); const l = new THREE.PointLight(tail, 3.5, 7, 2); l.position.set(-1.5, 0.9, 0.7); g.add(l); const f = new THREE.PointLight('#dfe8ff', 14, 10, 2); f.position.set(2.4, 0.7, 0.4); g.add(f); };
  lamp(A, new THREE.Color(2.4, 0.16, 0.06), 1.35); lamp(B, new THREE.Color(1.8, 1.0, 0.2), 1.35);
  // light trails that hang behind them
  const trail = (col, y) => { const g = new THREE.PlaneGeometry(1, 0.10, 60, 1); g.translate(-0.5, 0, 0); const m = add(new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { c: { value: col } }, vertexShader: 'varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform vec3 c; varying vec2 v; void main() { float e = 1.0 - abs(v.y - 0.5) * 2.0; gl_FragColor = vec4(c * pow(v.x, 2.2) * e * e, 1.0); }' }))); m.scale.x = 17; m.userData.y = y; return m; };
  const tA = trail(new THREE.Vector3(2.2, 0.16, 0.06), 0.97), tB = trail(new THREE.Vector3(2.0, 1.15, 0.25), 0.97);
  const camX = (t) => him(t) + curve([[0, 7], [4, 1.5], [8, -1.2]])(t), camY = curve([[0, 1.35], [2.5, 2.4], [6, 7.9], [8, 8.5]]), camZ = curve([[0, 2], [4, -5], [8, -7]]);
  water(stage, { loop: SECONDS, waves: 72, longest: 20, steep: 0.030, wind: 0.6, fan: 1.2, foam: 0.10, rows: 1000, cols: 800, swells: [[46, 0.7, 0.9]],
    net: (t) => [pack(1000, -900, 900, (d) => 0.05 + Math.abs(d) * 0.012).map((d) => d + camX(t)), pack(800, -1000, 4, (d) => 0.04 + Math.abs(d) * 0.011)],
    deep: [0.004, 0.016, 0.045], glow: [0.03, 0.14, 0.20], sunLight: [0.85, 0.82, 0.72], mirror: { far: 60, hide: [disc] } });
  return {
    seconds: SECONDS, shutter: 0.5, look: { exposure: +(q.get('e') || 0.92), contrast: 1.22, colour: 1.12, bloom: [0.34, 0.75, 0.9], grain: 0.05, corner: 0.45 },
    at(t) {
      const a = him(t), b = her(t), bob = (s) => 0.012 * Math.sin(t * 17 + s); A.position.set(a, DECK + bob(0), Z + 0.75); B.position.set(b, DECK + bob(2), Z - 0.75); uA.value.set(a + 0.95, DECK + 0.86, Z + 0.75); uB.value.set(b + 0.95, DECK + 0.86, Z - 0.75);
      tA.position.set(a - 0.95, DECK + 0.97, Z + 0.75); tB.position.set(b - 0.95, DECK + 0.97, Z - 0.75); disc.position.set(camX(t) + moon.x * 900, moon.y * 900, -900); key.position.set(a + 30, DECK + 60, -330); key.target.position.set(a, DECK, Z);
      const i0 = Math.round((a - GAP / 2) / GAP); spots.forEach((s, k) => s.position.set(GAP / 2 + (i0 + k - 2) * GAP, DECK + 6.5, Z - 0.6));
    },
    camera: (t) => ({ eye: V(camX(t), camY(t), camZ(t)), look: V(camX(t) + curve([[0, 1.5], [8, -0.4]])(t), curve([[0, 8.6], [4, 8.4], [8, 8.35]])(t), Z), fov: curve([[0, 40], [8, 35]])(t) }),
  };
}
