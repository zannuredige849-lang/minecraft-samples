/* GLB models (rig + idle/walk/attack clips), Blockbench projects and preview images from the built packs.
   THREE_JS=<three r128 build/three.min.js> [BLOCKBENCH=<built blockbench repo>] node tools/export.js */
const fs = require('fs'), path = require('path'), http = require('http');
const { open, page_fn, VIEWS } = require('./render.js');
const ROOT = path.dirname(__dirname), RP = path.join(ROOT, 'packs/OgresTrolls_RP'), OUT = path.join(ROOT, 'models'), PREV = path.join(ROOT, 'previews');
const NAMES = ['hill_ogre', 'swamp_ogre', 'ogre_warlord', 'forest_troll', 'frost_troll', 'bridge_troll'];
const load = (n) => ({
  name: n, geo: JSON.parse(fs.readFileSync(`${RP}/models/entity/${n}.geo.json`)), anims: JSON.parse(fs.readFileSync(`${RP}/animations/${n}.animation.json`)).animations,
  tex: 'data:image/png;base64,' + fs.readFileSync(`${RP}/textures/entity/ot/${n}.png`).toString('base64'),
});
const save = (f, d) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(d.split(',').pop(), 'base64')); };

const glb = async ({ geo, anims, tex, name }) => {
  const mat = new THREE.MeshStandardMaterial({ map: await MCView.texture(tex), alphaTest: .5, side: THREE.DoubleSide, roughness: 1, metalness: 0 });
  mat.name = name;
  const m = MCView.build(geo, mat), top = new THREE.Group();
  top.name = name; top.scale.setScalar(1 / 16); top.rotation.y = Math.PI; top.add(m.root); m.root.name = name + '_rig';
  const clips = [];
  for (const [id, len] of [['idle', 360 / 35], ['walk', 1.4], ['attack', .75]]) {
    const a = anims[`animation.ot.${name}.${id}`], n = Math.round(len * (id === 'idle' ? 10 : 24)), T = [], tr = {};
    for (let i = 0; i <= n; i++) {
      const t = len * i / n; T.push(t);
      MCView.pose(m, [{ anim: a, t }], { query: { life_time: t }, variable: { walk: 1, phase: 360 * t / len } });
      for (const [b, o] of Object.entries(m.bones)) if (a.bones[b]) {
        const k = tr[b] || (tr[b] = { q: [], p: [] });
        k.q.push(...o.o.quaternion.toArray()); k.p.push(...o.o.position.toArray());
      }
    }
    clips.push(new THREE.AnimationClip(id, len, Object.entries(tr).flatMap(([b, k]) => [
      new THREE.QuaternionKeyframeTrack(b + '.quaternion', T, k.q), ...(a.bones[b].position ? [new THREE.VectorKeyframeTrack(b + '.position', T, k.p)] : [])])));
  }
  MCView.pose(m, [], {});
  const buf = await new Promise((ok) => new THREE.GLTFExporter().parse(top, ok, { binary: true, animations: clips }));
  let s = ''; const u = new Uint8Array(buf); for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192));
  return btoa(s);
};

async function blockbench(browser, dir, mobs) {
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png' };
  const srv = http.createServer((q, r) => {
    const f = path.join(dir, decodeURI(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
    fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
  }).listen(0);
  const page = await browser.newPage({ viewport: { width: 1200, height: 800 } });
  await page.goto(`http://localhost:${srv.address().port}/`); await page.waitForFunction('window.Codecs && Codecs.bedrock && window.Animator', null, { timeout: 60000 });
  await page.waitForTimeout(1500);
  for (const m of mobs) {
    const r = await page.evaluate(async ({ name, geo, anims, tex }) => {
      setupProject(Formats.bedrock); Codecs.bedrock.parse(geo, name + '.geo.json'); Project.name = name;
      const t = new Texture({ name: name + '.png' }).fromDataURL(tex).add(false); await new Promise((k) => setTimeout(k, 400));
      Animator.loadFile ? Animator.loadFile({ path: name + '.animation.json', content: JSON.stringify({ format_version: '1.8.0', animations: anims }) })
        : AnimationCodec.codecs.bedrock.loadFile({ path: name + '.animation.json', content: JSON.stringify({ format_version: '1.8.0', animations: anims }) });
      Canvas.updateAll(); await new Promise((k) => setTimeout(k, 300));
      const box = new THREE.Box3(); Cube.all.forEach((c) => box.expandByObject(c.mesh));
      const s = Codecs.project.compile({ compressed: false });
      const shot = await new Promise((k) => { const p = Preview.selected; p.loadAnglePreset({ position: [-60, 55, -90], target: [0, 24, 0] }); p.render(); p.screenshot({ width: 500, height: 500 }, k); });
      return { s: typeof s === 'string' ? s : JSON.stringify(s), shot, info: [Cube.all.length, Group.all.length, Animation.all.length, Texture.all.length, box.min.toArray().map(Math.round), box.max.toArray().map(Math.round)] };
    }, m);
    fs.writeFileSync(`${OUT}/${m.name}/${m.name}.bbmodel`, r.s);
    if (process.env.BB_SHOTS) save(`${process.env.BB_SHOTS}/bb_${m.name}.png`, r.shot);
    console.log('blockbench', m.name, JSON.stringify(r.info), (r.s.length / 1024 | 0) + ' KB');
  }
  srv.close();
}

(async () => {
  const { browser, page } = await open();
  await page.addScriptTag({ path: path.join(path.dirname(process.env.THREE_JS), '../examples/js/exporters/GLTFExporter.js') });
  const mobs = NAMES.map(load);
  for (const m of mobs) {
    save(`${OUT}/${m.name}/${m.name}.glb`, await page.evaluate(glb, m));
    fs.copyFileSync(`${RP}/models/entity/${m.name}.geo.json`, `${OUT}/${m.name}/${m.name}.geo.json`);
    fs.copyFileSync(`${RP}/animations/${m.name}.animation.json`, `${OUT}/${m.name}/${m.name}.animation.json`);
    save(`${OUT}/${m.name}/${m.name}.png`, m.tex);
  }
  if (process.env.BLOCKBENCH) await blockbench(browser, process.env.BLOCKBENCH, mobs);
  const job = (m, cams, id, t) => ({ name: '', geo: m.geo, tex: m.tex, cams: cams.map((c) => typeof c === 'string' ? VIEWS[c] : c),
    layers: id ? [{ anim: m.anims[`animation.ot.${m.name}.${id}`], t }] : [], q: { query: { life_time: 0 }, variable: { walk: 1, phase: 30 } } });
  const shot = async (f, jobs, px, cols, scale) => save(`${PREV}/${f}.png`, await page.evaluate(page_fn, { jobs, px, cols, scale, labels: false, bg: '#cfd8dc' }));
  await shot('all', mobs.map((m) => job(m, ['q'])), 640, 3, 38);
  await shot('faces', mobs.map((m) => job(m, [[14, 6, 15]])), 640, 3, 36);
  for (const m of mobs) await shot(m.name, [job(m, ['q', 'f', 'r', 'Q']), job(m, ['q', 'r'], 'walk', 0), job(m, ['q', 'r'], 'attack', .14)], 480, 4, 43);
  save(path.join(__dirname, 'pack_icon.png'), await page.evaluate(page_fn, { jobs: [job(mobs[2], [[14, 6, 17]])], px: 256, cols: 1, scale: 36, labels: false, bg: '#4e6430' }));
  await browser.close();
})();
