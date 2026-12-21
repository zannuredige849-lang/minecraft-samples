/* Contact sheets with three.js r128 in headless Chromium.
   THREE_JS=<three.min.js> node render.js <dir with *.geo.json + *.png> <out.png|jpg> [mobs=a,b] [views=f,q,r,Q] [px=300] [scale=38] [cols=N]
        [anims=<animation.json> pose=attack:0.2,walk:0.1]
   views: f front, q 3/4 front, r right, l left, b back, Q 3/4 back, t top; a number zooms on the head (f12). */
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const VIEWS = { f: [0, 6], q: [35, 14], p: [-35, 14], r: [90, 6], l: [-90, 6], b: [180, 8], Q: [145, 18], t: [30, 50] };

const page_fn = async ({ jobs, px, scale, cols, labels, bg }) => {
  const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  gl.setSize(px, px);
  const n = jobs.reduce((s, j) => s + j.cams.length, 0), cv = document.createElement('canvas');
  cv.width = px * cols; cv.height = px * Math.ceil(n / cols);
  const cx = cv.getContext('2d'); let k = 0;
  for (const j of jobs) {
    const mat = new THREE.MeshLambertMaterial({ map: await MCView.texture(j.tex), alphaTest: .5, side: THREE.DoubleSide });
    const m = MCView.build(j.geo, mat);
    if (j.layers.length) MCView.pose(m, j.layers, j.q);
    const s = new THREE.Scene(); s.background = new THREE.Color(bg); s.add(m.root);
    s.add(new THREE.HemisphereLight(0xffffff, 0x857f78, .68));
    const key = new THREE.DirectionalLight(0xfff4e2, .4); s.add(key, key.target);
    m.root.updateMatrixWorld(true);
    for (const [yaw, pitch, zoom] of j.cams) {
      const hh = zoom || scale, c = new THREE.Vector3(0, hh - 9, -2);
      if (zoom) { (m.bones.head).o.getWorldPosition(c); c.y += 3; }
      const cam = new THREE.OrthographicCamera(-hh, hh, hh, -hh, .1, 900), a = yaw * Math.PI / 180, b = pitch * Math.PI / 180;
      cam.position.set(c.x + 300 * Math.sin(a) * Math.cos(b), c.y + 300 * Math.sin(b), c.z - 300 * Math.cos(a) * Math.cos(b));
      cam.lookAt(c);
      key.position.set(c.x + 250 * Math.sin(a + .7), 320, c.z - 250 * Math.cos(a + .7)); key.target.position.copy(c);
      gl.render(s, cam);
      const X = k % cols * px, Y = Math.floor(k / cols) * px; k++;
      cx.drawImage(gl.domElement, X, Y);
      if (labels) { cx.fillStyle = '#222'; cx.font = '13px sans-serif'; cx.fillText(j.name, X + 8, Y + 18); }
    }
  }
  return cv.toDataURL('image/png');
};

async function open() {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.log('page error', e.message));
  await page.addScriptTag({ path: process.env.THREE_JS });
  await page.addScriptTag({ path: path.join(__dirname, 'mcview.js') });
  return { browser, page };
}
module.exports = { open, page_fn, VIEWS };

if (require.main === module) (async () => {
  const [dir, out, ...rest] = process.argv.slice(2), o = Object.fromEntries(rest.map((s) => s.split(/=(.*)/s).slice(0, 2)));
  const names = o.mobs ? o.mobs.split(',') : fs.readdirSync(dir).filter((f) => f.endsWith('.geo.json')).map((f) => f.slice(0, -9));
  const cams = (o.views || 'f,q,r,Q').split(',').map((v) => v.length > 1 ? [...VIEWS[v[0]], +v.slice(1)] : VIEWS[v]);
  const an = o.anims && JSON.parse(fs.readFileSync(o.anims)).animations;
  const jobs = [];
  for (const n of names) for (const p of (o.pose ? o.pose.split(',') : [''])) {
    const lay = !p ? [] : p.split('+').map((x) => { const [a, t] = x.split(':'); return { anim: an[`animation.ot.${n}.${a}`], t: +t || 0 }; });
    const t = +(p.split(':').pop()) || 0;
    jobs.push({ name: n + ' ' + p, geo: JSON.parse(fs.readFileSync(`${dir}/${n}.geo.json`)), cams, layers: lay,
      tex: 'data:image/png;base64,' + fs.readFileSync(`${dir}/${n}.png`).toString('base64'),
      q: { query: { life_time: t, target_x_rotation: 0, target_y_rotation: 0 }, variable: { walk: 1, phase: t * 360 } } });
  }
  const { browser, page } = await open();
  const url = await page.evaluate(page_fn, { jobs, px: +(o.px || 300), scale: +(o.scale || 38), cols: +(o.cols || cams.length * (o.pose ? o.pose.split(',').length : 1)), labels: true, bg: '#b9c3cc' });
  fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64'));
  await browser.close();
})();
