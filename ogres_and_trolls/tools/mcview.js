/* Bedrock geometry + animation JSON -> three.js (r128). Shared by the preview renderer, the GLB export and the 3D page. */
const MCView = (() => {
  const D = Math.PI / 180;

  function boxGeometry(c, tw, th) {
    const [w, h, d] = c.size, [u, v] = c.uv, i = c.inflate || 0;
    const x1 = c.origin[0] - i, y0 = c.origin[1] - i, z0 = c.origin[2] - i;
    const X0 = -(x1 + w + 2 * i), X1 = -x1, y1 = y0 + h + 2 * i, z1 = z0 + d + 2 * i; // x is mirrored
    // corner order: texture top-left, top-right, bottom-right, bottom-left
    const F = [
      [[X1, y1, z1], [X1, y1, z0], [X1, y0, z0], [X1, y0, z1], u, v + d, d, h, [1, 0, 0]],
      [[X1, y1, z0], [X0, y1, z0], [X0, y0, z0], [X1, y0, z0], u + d, v + d, w, h, [0, 0, -1]],
      [[X0, y1, z0], [X0, y1, z1], [X0, y0, z1], [X0, y0, z0], u + d + w, v + d, d, h, [-1, 0, 0]],
      [[X0, y1, z1], [X1, y1, z1], [X1, y0, z1], [X0, y0, z1], u + 2 * d + w, v + d, w, h, [0, 0, 1]],
      [[X1, y1, z1], [X0, y1, z1], [X0, y1, z0], [X1, y1, z0], u + d, v, w, d, [0, 1, 0]],
      [[X1, y0, z1], [X0, y0, z1], [X0, y0, z0], [X1, y0, z0], u + d + w, v, w, d, [0, -1, 0]],
    ];
    const P = [], N = [], U = [], I = [], e = 0.02;
    F.forEach(([a, b, q, r, fu, fv, fw, fh, n], k) => {
      if (!fw || !fh) return;
      const s = P.length / 3;
      P.push(...a, ...b, ...q, ...r);
      for (let j = 0; j < 4; j++) N.push(...n);
      const l = (fu + e) / tw, R = (fu + fw - e) / tw, t = 1 - (fv + e) / th, B = 1 - (fv + fh - e) / th;
      U.push(l, t, R, t, R, B, l, B);
      I.push(...(k === 5 ? [s, s + 1, s + 2, s, s + 2, s + 3] : [s, s + 3, s + 2, s, s + 2, s + 1]));
    });
    return { P, N, U, I };
  }

  const euler = (r) => new THREE.Euler(-r[0] * D, -r[1] * D, r[2] * D, 'ZYX');

  function build(geo, material) {
    const g = geo['minecraft:geometry'][0], { texture_width: tw, texture_height: th } = g.description;
    const bones = {}, root = new THREE.Group();
    for (const b of g.bones) {
      const o = new THREE.Group(), p = b.pivot;
      o.name = b.name;
      const pp = b.parent ? bones[b.parent].pivot : [0, 0, 0];
      const pos = [-(p[0] - pp[0]), p[1] - pp[1], p[2] - pp[2]];
      o.position.set(...pos);
      o.rotation.copy(euler(b.rotation || [0, 0, 0]));
      const P = [], N = [], U = [], I = [], v = new THREE.Vector3(), m = new THREE.Matrix4(), a = new THREE.Matrix4();
      for (const c of b.cubes || []) {
        const q = boxGeometry(c, tw, th), s = P.length / 3;
        m.makeTranslation(p[0], -p[1], -p[2]);
        if (c.rotation) {
          const k = c.pivot;
          m.multiply(a.makeTranslation(-k[0], k[1], k[2])).multiply(a.makeRotationFromEuler(euler(c.rotation)))
            .multiply(a.makeTranslation(k[0], -k[1], -k[2]));
        }
        for (let i = 0; i < q.P.length; i += 3) {
          v.set(q.P[i], q.P[i + 1], q.P[i + 2]).applyMatrix4(m); P.push(v.x, v.y, v.z);
          v.set(q.N[i], q.N[i + 1], q.N[i + 2]).transformDirection(m); N.push(v.x, v.y, v.z);
        }
        U.push(...q.U); I.push(...q.I.map((i) => i + s));
      }
      if (P.length) {
        const bg = new THREE.BufferGeometry();
        bg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
        bg.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
        bg.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
        bg.setIndex(I);
        const mesh = new THREE.Mesh(bg, material);
        mesh.name = b.name + '_mesh'; mesh.castShadow = mesh.receiveShadow = true;
        o.add(mesh);
      }
      bones[b.name] = { o, pivot: p, pos, rot: b.rotation || [0, 0, 0] };
      (b.parent ? bones[b.parent].o : root).add(o);
    }
    return { root, bones };
  }

  /* the subset of Molang the pack uses, compiled to JS (sin/cos in degrees) */
  const cache = {};
  function molang(e, q) {
    if (typeof e === 'number') return e;
    const f = cache[e] || (cache[e] = new Function('math', 'query', 'variable', 'return ' + e.replace(/;\s*$/, '')));
    return f(M, q.query, q.variable);
  }
  const M = { sin: (x) => Math.sin(x * D), cos: (x) => Math.cos(x * D), abs: Math.abs, max: Math.max, min: Math.min,
    clamp: (x, a, b) => Math.min(b, Math.max(a, x)), pow: Math.pow };

  function channel(ch, t, q) {
    if (Array.isArray(ch)) return ch.map((e) => molang(e, q));
    const ks = Object.keys(ch).map(Number).sort((a, b) => a - b), at = (k) => ch[Object.keys(ch).find((s) => +s === k)];
    if (t <= ks[0]) return at(ks[0]);
    for (let i = 1; i < ks.length; i++) if (t <= ks[i]) {
      const f = (t - ks[i - 1]) / (ks[i] - ks[i - 1]), a = at(ks[i - 1]), b = at(ks[i]);
      return a.map((v, j) => v + (b[j] - v) * f);
    }
    return at(ks[ks.length - 1]);
  }

  /* layers: [{anim, t, w}] - summed like Bedrock does */
  function pose(model, layers, q) {
    const R = {}, T = {};
    for (const { anim, t = 0, w = 1 } of layers) for (const [n, b] of Object.entries(anim.bones)) {
      if (!model.bones[n]) continue;
      if (b.rotation) { const r = channel(b.rotation, t, q); R[n] = (R[n] || [0, 0, 0]).map((v, i) => v + r[i] * w); }
      if (b.position) { const r = channel(b.position, t, q); T[n] = (T[n] || [0, 0, 0]).map((v, i) => v + r[i] * w); }
    }
    for (const [n, b] of Object.entries(model.bones)) {
      const r = R[n] || [0, 0, 0], p = T[n] || [0, 0, 0];
      b.o.rotation.copy(euler(b.rot.map((v, i) => v + r[i])));
      b.o.position.set(b.pos[0] - p[0], b.pos[1] + p[1], b.pos[2] + p[2]);
    }
  }

  function texture(src) {
    return new Promise((ok, no) => new THREE.TextureLoader().load(src, (t) => {
      t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; ok(t);
    }, undefined, no));
  }
  return { build, pose, texture };
})();
if (typeof window !== 'undefined') window.MCView = MCView;
