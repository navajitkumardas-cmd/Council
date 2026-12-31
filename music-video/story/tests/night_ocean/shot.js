// S06 test: night ocean and far skyline, seen from beside the bike. Water at y = 0, the coast road 4 m above it. Our own shot code;
// it runs on the 3D Animator Lite engine, which is NOT in this repo (licence: no redistribution).
import { THREE, V, hash, lerp } from 'lite/engine.js';
import { water, pack } from 'lite/water.js';
const SECONDS = 5, ROAD = 4;
export default async function (stage, q) {
  const Q_ = (k, d) => +(q.get(k) ?? d), SPEED = Q_('v', 22), X0 = Q_('x0', 0), moon = V(Q_('mx', 0.17), Q_('my', 0.092), -1);
  stage.sky({ sun: moon, zenith: [0.006, 0.014, 0.060], horizon: [0.030, 0.045, 0.13], glow: [0.05, 0.06, 0.14], disc: 0, lit: [0.09, 0.11, 0.24], shade: [0.012, 0.018, 0.07], ground: [0.004, 0.006, 0.016], cover: 0.40, thick: 1.0, stars: 5, seed: 0.31 });
  stage.setAir({ haze: [0.0006, 40, 0.75] });
  const all = [];                                       // things that ride along with the camera get moved in at()
  const disc = new THREE.Mesh(new THREE.CircleGeometry(Q_('mr', 19), 64), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.95, 0.93, 0.82), fog: false }));
  stage.scene.add(disc);
  // skyline: boxes with lit windows, three depths
  const N = 560, box = new THREE.BoxGeometry(1, 1, 1), city = new THREE.InstancedMesh(box, new THREE.ShaderMaterial({
    vertexShader: `varying vec3 vW, vN; varying float vI; void main() { vec4 p = instanceMatrix * vec4(position, 1.0); vW = p.xyz; vN = normal; vI = float(gl_InstanceID); gl_Position = projectionMatrix * modelViewMatrix * p; }`,
    fragmentShader: `varying vec3 vW, vN; varying float vI; float h(vec3 p) { return fract(sin(dot(p, vec3(12.99, 78.23, 37.71))) * 43758.5453); }
      void main() { vec2 q = vec2(vW.x / 2.5, vW.y / 2.7); vec2 c = floor(q), f = fract(q); float on = step(0.56 + 0.34 * h(vec3(vI, 1.0, 2.0)), h(vec3(c, vI)));
        float row = step(0.90, h(vec3(c.y, vI, 9.0))); on = max(on, row); float pane = step(0.16, f.x) * step(f.x, 0.86) * step(0.22, f.y) * step(f.y, 0.80);
        float k = h(vec3(vI, 4.0, 4.0)), j = h(vec3(c, vI + 3.0)); vec3 cool = vec3(0.25, 0.85, 1.0), pink = vec3(1.0, 0.25, 0.75), gold = vec3(1.0, 0.62, 0.22);
        vec3 col = k < 0.52 ? cool : k < 0.72 ? pink : gold; col = mix(col, vec3(0.9, 0.95, 1.0), 0.35 * step(0.7, j));
        vec3 wall = vec3(0.012, 0.014, 0.045) + vec3(0.02, 0.015, 0.05) * smoothstep(60.0, 0.0, vW.y); if (abs(vN.y) > 0.5) on = 0.0;
        gl_FragColor = vec4(wall + col * on * pane * (0.35 + 0.9 * j), 1.0); }`,
  }), N), m = new THREE.Matrix4(), Q = new THREE.Quaternion();
  for (let i = 0; i < N; i++) { const L = i % 3, x = lerp(-420, 560, hash(i, 1)), w = 7 + 13 * hash(i, 2), swell = 0.55 + 0.45 * Math.sin(x * 0.013 + 1), tall = (9 + 58 * Math.pow(hash(i, 3), 2.2) * swell + 8 * L) * (hash(i, 7) > 0.95 ? 1.45 : 1); m.compose(V(x, tall / 2 + 1.5, -560 - 70 * L - 30 * hash(i, 4)), Q, V(w, tall, 16)); city.setMatrixAt(i, m); }
  city.frustumCulled = false; stage.scene.add(city);
  const reds = new THREE.InstancedMesh(new THREE.SphereGeometry(0.9, 8, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 0.15, 0.12) }), 60);
  for (let i = 0; i < 60; i++) { city.getMatrixAt(i * 9, m); const e = m.elements; reds.setMatrixAt(i, new THREE.Matrix4().makeTranslation(e[12], e[13] + e[5] / 2 + 1.5, e[14] + 9)); }
  reds.frustumCulled = false; stage.scene.add(reds);
  const shore = new THREE.Mesh(new THREE.BoxGeometry(3000, 3, 30), new THREE.MeshBasicMaterial({ color: '#04050d' })); shore.position.set(0, 0.6, -548); stage.scene.add(shore);
  const eyeX = (t) => X0 + SPEED * t;
  water(stage, { loop: SECONDS, waves: 64, longest: 16, steep: 0.030, wind: 0.5, fan: 1.3, foam: 0.05, rows: 1000, cols: 700,
    net: (t) => [pack(1000, -700, 700, (d) => 0.10 + Math.abs(d) * 0.012).map((d) => d + eyeX(t)), pack(700, -900, -6, (d) => 0.08 + Math.abs(d + 6) * 0.010)],
    deep: [0.004, 0.014, 0.045], glow: [0.02, 0.10, 0.16], sunLight: [0.55, 0.53, 0.48], mirror: { far: 420, hide: [] } });
  // road edge: rail, posts, lamp posts
  const steel = new THREE.MeshBasicMaterial({ color: '#1d2036' }), lit = new THREE.MeshBasicMaterial({ color: '#4a4358' }), dark = new THREE.MeshBasicMaterial({ color: '#0b0c17' });
  const bar = (y, h, z, mat) => { const b = new THREE.Mesh(new THREE.BoxGeometry(60, h, 0.05), mat); b.position.set(0, ROAD + y, z); stage.scene.add(b); all.push(b); return b; };
  bar(0.66, 0.17, -2.2, steel); bar(0.735, 0.025, -2.17, lit); bar(0.40, 0.13, -2.2, steel); bar(0.455, 0.018, -2.17, lit);
  const ground = new THREE.Mesh(new THREE.BoxGeometry(60, 0.3, 8), dark); ground.position.set(0, ROAD - 0.15, 1.6); stage.scene.add(ground); all.push(ground);
  const line = new THREE.Mesh(new THREE.BoxGeometry(60, 0.02, 0.12), new THREE.MeshBasicMaterial({ color: '#565064' })); line.position.set(0, ROAD + 0.005, -1.5); stage.scene.add(line); all.push(line);
  for (let i = -3; i < 60; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.9, 0.1), steel); p.position.set(i * 3, ROAD + 0.35, -2.3); stage.scene.add(p); }
  for (let i = 0; i < 5; i++) { const x = 8 + i * 30.25, p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 9, 12), dark); p.position.set(x, ROAD + 4.5, -2.7); stage.scene.add(p); }
  return {
    seconds: SECONDS, shutter: 0.35, look: { exposure: 0.88, contrast: 1.18, colour: 1.18, bloom: [0.20, 0.8, 0.9], grain: 0, corner: 0.25 },
    at(t) { const x = eyeX(t); all.forEach((o) => { o.position.x = x; }); disc.position.set(x + moon.x * 900, moon.y * 900 + 5, -900); },
    camera: (t) => ({ eye: V(eyeX(t), ROAD + 1.15, 5), look: V(eyeX(t), ROAD + 1.15 - Q_('pitch', 0.035) * 100, 5 - 100), fov: Q_('fov', 21) }),
  };
}
