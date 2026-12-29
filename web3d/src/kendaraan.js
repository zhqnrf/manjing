// Bentuk kendaraan (dirakit dari Tukang). Depan = +z. Dipakai untuk parkir, lalu lintas, dan pemain.
import { gelap } from './alat.js';
const HITAM = '#1d1f23', KROM = '#c9ced3', KACA = '#22323c';
export function roda(t, x, y, z, r, l, c = '#b9bec4') { t.miring(x, y, z, 0, 0, Math.PI / 2, t => { t.putar('besi', 0, -l / 2, 0, [[r * .5, 0], [r * .93, 0], [r, l * .2], [r, l * .8], [r * .93, l], [r * .5, l]], 14, HITAM); t.putar('besi', 0, -l / 2 - .012, 0, [[0, 0], [r * .55, .01], [r * .62, .03]], 10, c); t.putar('besi', 0, l / 2 - .018, 0, [[r * .62, 0], [r * .55, .02], [0, .03]], 10, c); }); }
// badan dari penampang samping: profil [[z,y]...] diekstrusi selebar w, sisi atas menyempit
function badan(t, m, prof, w, c, sempit = 0, y0 = 0, y1 = 1) {
  const n = prof.length, W = y => w / 2 - sempit * Math.max(0, (y - y0) / (y1 - y0));
  for (let i = 0; i < n; i++) { const a = prof[i], b = prof[(i + 1) % n]; t.segi(m, [W(a[1]), a[1], a[0]], [-W(a[1]), a[1], a[0]], [-W(b[1]), b[1], b[0]], [W(b[1]), b[1], b[0]], c); }
  let mz = 0, my = 0; for (const p of prof) { mz += p[0] / n; my += p[1] / n; }
  for (let i = 0; i < n; i++) { const a = prof[i], b = prof[(i + 1) % n]; t.tiga(m, [W(my), my, mz], [W(a[1]), a[1], a[0]], [W(b[1]), b[1], b[0]], c); t.tiga(m, [-W(my), my, mz], [-W(b[1]), b[1], b[0]], [-W(a[1]), a[1], a[0]], c); }
}
export function mobil(t, c = '#c8483c', jenis = 'mpv') {
  const L = jenis === 'sedan' ? 4 : 3.9, w = 1.62, z = L / 2;
  badan(t, 'besi', [[z, .34], [z + .03, .62], [z - .12, .84], [z - .95, .98], [-z + .05, 1.0], [-z, .7], [-z + .03, .34]], w, c);
  const atap = jenis === 'sedan' ? [[z - 1.05, .97], [z - 1.75, 1.42], [-z + 1.25, 1.44], [-z + .55, .99]] : jenis === 'angkot' ? [[z - .45, .97], [z - .95, 1.68], [-z + .1, 1.7], [-z + .06, .98]] : [[z - .9, .97], [z - 1.55, 1.56], [-z + .35, 1.58], [-z + .08, .99]];
  badan(t, 'kaca', atap, w - .1, KACA, .1, .97, 1.6);
  const [a, b] = [atap[1], atap[2]]; t.kotak('besi', 0, a[1] - .035, (a[0] + b[0]) / 2, w - .26, .07, a[0] - b[0] + .06, c);
  for (const s of [-1, 1]) {
    for (const k of [.12, .5, .86]) { const zz = a[0] + (b[0] - a[0]) * k + (k < .2 ? .12 : 0); t.miring(s * (w / 2 - .1), .97, zz, 0, 0, s * .16, t => t.kotak('besi', 0, 0, 0, .05, a[1] - .99, k === .5 ? .1 : .08, c)); }
    t.batang('besi', [s * (w / 2 - .08), .97, atap[0][0]], [s * (w / 2 - .17), a[1] - .02, a[0]], .035, 4, c);
    t.kotak('lampu', s * .58, .62, z - .01, .34, .16, .08, '#fff3cf'); t.kotak('lampu', s * .64, .68, -z + .0, .22, .2, .06, '#e0402f');
    t.kotak('besi', s * (w / 2 + .1), 1.0, z - 1.12, .16, .13, .08, c); t.kotak('cat', s * (w / 2 + .005), .8, -.1, .02, .035, .2, KROM); t.kotak('cat', s * (w / 2 + .004), .42, 0, .02, .06, L * .55, gelap(c, .6));
    roda(t, s * (w / 2 - .06), .33, z - .78, .33, .2); roda(t, s * (w / 2 - .06), .33, -z + .72, .33, .2);
  }
  t.kotak('cat', 0, .32, z + .0, w - .1, .16, .12, HITAM); t.kotak('cat', 0, .32, -z, w - .1, .18, .12, HITAM); t.kotak('cat', 0, .56, z + .02, .62, .14, .04, '#2a2c30'); t.kotak('cat', 0, .4, z + .065, .42, .12, .02, '#f5f5f0'); t.kotak('cat', 0, .56, -z - .02, .42, .12, .02, '#f5f5f0');
  t.kotak('cat', 0, .22, 0, w - .3, .16, L - .7, '#17181b');
  if (jenis === 'taksi') t.kotak('lampu', 0, a[1] + .03, (a[0] + b[0]) / 2, .5, .15, .18, '#ffe9a8');
  if (jenis === 'angkot') t.kotak('cat', 0, .8, 0, w + .015, .1, L - .3, '#f3e7c6');
}
export function motor(t, c = '#c8483c', jaket = false) {
  roda(t, 0, .29, .62, .29, .09, KROM); roda(t, 0, .29, -.58, .29, .1, KROM);
  t.batang('besi', [.07, .3, .62], [.07, .86, .42], .025, 5, KROM); t.batang('besi', [-.07, .3, .62], [-.07, .86, .42], .025, 5, KROM);
  badan(t, 'besi', [[.5, .52], [.5, .92], [.36, 1.0], [.26, .62], [.05, .36], [-.3, .36], [-.3, .5], [.0, .5], [.2, .66], [.34, .5]], .28, c, .02, .4, 1);
  badan(t, 'besi', [[.1, .46], [.02, .68], [-.72, .78], [-.86, .7], [-.5, .46]], .26, c, .03, .46, .8);
  badan(t, 'cat', [[.08, .68], [.02, .75], [-.35, .78], [-.7, .85], [-.72, .77]], .27, '#26262a');
  t.kotak('besi', 0, .3, -.05, .2, .2, .36, '#5a5e64'); t.batang('besi', [.15, .3, -.05], [.17, .36, -.78], .045, 6, KROM);
  t.batang('besi', [-.33, 1.02, .28], [.33, 1.02, .28], .022, 5, HITAM); t.kotak('lampu', 0, .93, .49, .17, .13, .07, '#fff3cf'); t.kotak('lampu', 0, .72, -.87, .15, .08, .05, '#e0402f');
  for (const s of [-1, 1]) { t.batang('besi', [s * .28, 1.03, .28], [s * .34, 1.2, .3], .01, 4, KROM); t.kotak('besi', s * .36, 1.18, .3, .13, .08, .02, HITAM); t.kotak('cat', s * .17, .3, .02, .16, .03, .07, HITAM); }
  badan(t, 'besi', [[.92, .5], [.72, .62], [.45, .58], [.45, .54], [.72, .58]], .13, c); t.kotak('cat', 0, .5, -.9, .16, .14, .02, '#f5f5f0');
  if (jaket) t.kotak('cat', 0, .84, -.72, .42, .4, .38, '#1f9d55');
}
export function bus(t, c = '#2d6fa8', c2 = '#f3efe4') {
  const L = 9, w = 2.4, z = L / 2;
  t.kotak('besi', 0, .45, 0, w, .85, L, c); t.kotak('besi', 0, 1.3, 0, w, .2, L, c2); t.kotak('kaca', 0, 1.5, 0, w - .06, .95, L - .08, KACA); t.kotak('besi', 0, 2.45, 0, w, .42, L, c2); t.kotak('besi', 0, 2.87, -.6, w - .5, .16, 2.4, '#d9d6cc');
  for (const s of [-1, 1]) { for (let i = 0; i < 6; i++) t.kotak('besi', s * (w / 2 - .02), 1.5, -z + .3 + i * 1.62, .07, .95, .12, c2); t.kotak('cat', s * (w / 2 + .01), .95, 0, .02, .12, L - .4, '#f2b63c'); t.kotak('lampu', s * .88, .72, z + .01, .36, .2, .05, '#fff3cf'); t.kotak('lampu', s * .95, .8, -z - .01, .26, .3, .05, '#e0402f'); roda(t, s * (w / 2 - .1), .48, z - 1.7, .48, .28); roda(t, s * (w / 2 - .1), .48, -z + 1.9, .48, .28); t.kotak('besi', s * (w / 2 + .14), 1.9, z + .1, .2, .4, .08, HITAM); }
  t.kotak('cat', w / 2 + .012, .5, z - .75, .02, 1.95, .8, '#3a4a54'); t.kotak('cat', 0, .4, z + .02, w - .1, .22, .1, HITAM); t.kotak('lampu', 0, 2.52, z + .02, 1.5, .24, .04, '#ffb648');
}
export function truk(t, c = '#e2a93b', muatan = '#7a5a3a') {
  t.kotak('cat', 0, .55, -.4, .9, .22, 5.4, HITAM); t.kotak('besi', 0, .7, 1.75, 2, 1.5, 1.3, c); t.kotak('kaca', 0, 1.35, 1.8, 1.9, .65, 1.32, KACA); t.kotak('besi', 0, 2.05, 1.75, 2, .14, 1.3, c); t.kotak('besi', 0, .82, -1.1, 2.1, .1, 3.9, '#6a6e74');
  for (const [x, z, w, d] of [[0, .86, 2.1, .08], [0, -3.05, 2.1, .08], [1.02, -1.1, .08, 3.9], [-1.02, -1.1, .08, 3.9]]) t.kotak('besi', x, .9, z, w, .95, d, c);
  if (muatan) { t.limas('cat', 0, 1.6, -1.1, 1.9, 3.7, .55, 0, muatan); t.kotak('cat', 0, 1.3, -1.1, 1.95, .32, 3.7, muatan); }
  for (const s of [-1, 1]) { roda(t, s * .9, .48, 1.75, .48, .28); roda(t, s * .9, .48, -.9, .48, .4); roda(t, s * .9, .48, -2, .48, .4); t.kotak('lampu', s * .72, .85, 2.42, .3, .18, .05, '#fff3cf'); t.kotak('lampu', s * .8, .85, -3.12, .26, .16, .05, '#e0402f'); }
}
export function perahu(t, c = '#3f7fa8', c2 = '#f0c24b') {
  const N = 9, s = []; for (let i = 0; i <= N; i++) { const k = i / N, z = -3 + k * 6.4, w = .82 * Math.pow(Math.sin(Math.PI * Math.min(.98, k * .86 + .1)), .7), y = .55 + Math.pow(Math.abs(k - .42) * 1.7, 2.4) * .95; s.push([z, w, y]); }
  for (let i = 0; i < N; i++) { const [a, wa, ya] = s[i], [b, wb, yb] = s[i + 1]; for (const e of [1, -1]) { const q = (m, p, w) => e > 0 ? t.segi(m, ...p, w) : t.segi(m, p[1], p[0], p[3], p[2], w); q('kayu', [[wb * .5, -.25, b], [wa * .5, -.25, a], [wa, ya - .22, a], [wb, yb - .22, b]].map(p => [p[0] * e, p[1], p[2]]), c); q('cat', [[wb, yb - .22, b], [wa, ya - .22, a], [wa * 1.05, ya, a], [wb * 1.05, yb, b]].map(p => [p[0] * e, p[1], p[2]]), c2); q('kayu', [[wa * .95, ya - .02, a], [wb * .95, yb - .02, b], [wb * .4, .02, b], [wa * .4, .02, a]].map(p => [p[0] * e, p[1], p[2]]), '#b08a60'); } t.segi('kayu', [-wa * .5, .03, a], [-wb * .5, .03, b], [wb * .5, .03, b], [wa * .5, .03, a], '#9a7650', { dua: true }); }
  t.kotak('kayu', 0, .4, -1.3, 1.3, .07, .3, '#8a6642'); t.kotak('kayu', 0, .4, .5, 1.4, .07, .3, '#8a6642');
  for (const e of [-1, 1]) { t.batang('kayu', [e * 2.1, .05, -2.2], [e * 2.1, .05, 2.4], .09, 6, '#dfe3e0'); } for (const z of [-1.3, 1.1]) t.batang('kayu', [-2.1, .1, z], [2.1, .1, z], .05, 5, '#c8a878');
  t.batang('kayu', [0, .2, .2], [0, 3.6, .1], .05, 5, '#8a6642'); t.tiga('cat', [0.02, 3.5, .1], [0.02, .9, .2], [0.02, 1.1, -2.2], '#f2ead6'); t.tiga('cat', [-.02, 3.5, .1], [-.02, 1.1, -2.2], [-.02, .9, .2], '#f2ead6');
}
export function kapalFeri(t, nama) {      // panjang ±34 m, garis air y=0
  const N = 14, L = 34, s = []; for (let i = 0; i <= N; i++) { const k = i / N; const w = 4.3 * (k < .68 ? 1 - Math.pow(Math.max(0, .1 - k) * 3, 2) : Math.sqrt(Math.max(0, 1 - Math.pow((k - .68) / .33, 2.2)))); s.push([-L / 2 + k * L, Math.max(.05, w), 3 + Math.pow(k, 5) * 1.6]); }
  for (let i = 0; i < N; i++) { const [a, wa, ya] = s[i], [b, wb, yb] = s[i + 1]; for (const e of [1, -1]) { const q = (m, p, c) => { p = p.map(v => [v[0] * e, v[1], v[2]]); e > 0 ? t.segi(m, ...p, c) : t.segi(m, p[1], p[0], p[3], p[2], c); }; q('besi', [[wb * .8, -1.6, b], [wa * .8, -1.6, a], [wa * .92, .5, a], [wb * .92, .5, b]], '#a13a30'); q('besi', [[wb * .92, .5, b], [wa * .92, .5, a], [wa, ya, a], [wb, yb, b]], '#234e74'); q('besi', [[wb * 1.005, yb - .5, b], [wa * 1.005, ya - .5, a], [wa * 1.01, ya - .2, a], [wb * 1.01, yb - .2, b]], '#f2efe6'); q('besi', [[wb, yb, b], [wa, ya, a], [wa * .96, ya + .55, a], [wb * .96, yb + .55, b]], '#f2efe6'); q('besi', [[wa * .94, ya + .55, a], [wb * .94, yb + .55, b], [wb * .94, yb - .1, b], [wa * .94, ya - .1, a]], '#dcd8cc'); } t.segi('papan', [-wa, ya - .1, a], [-wb, yb - .1, b], [wb, yb - .1, b], [wa, ya - .1, a], '#b98f63'); t.segi('papan', [wa, ya - .1, a], [wb, yb - .1, b], [-wb, yb - .1, b], [-wa, ya - .1, a], '#b98f63'); }
  t.segi('besi', [-s[0][1], -1.6, s[0][0]], [-s[0][1], 3.5, s[0][0]], [s[0][1], 3.5, s[0][0]], [s[0][1], -1.6, s[0][0]], '#234e74');
  const dek = (y, w, z0, z1, h) => { t.kotak('besi', 0, y, (z0 + z1) / 2, w, h, z1 - z0, '#f6f3ea'); for (const e of [-1, 1]) for (let z = z0 + 1; z < z1 - .8; z += 1.5) t.kotak('kacaMalam', e * w / 2, y + h * .42, z, .06, h * .36, .95, '#355468'); t.kotak('besi', 0, y + h, (z0 + z1) / 2, w + .9, .14, z1 - z0 + .9, '#dfe3e2'); for (const e of [-1, 1]) for (let z = z0 - .3; z <= z1 + .4; z += 1.4) t.batang('besi', [e * (w / 2 + .4), y + h + .1, z], [e * (w / 2 + .4), y + h + .95, z], .025, 4, '#f6f3ea'); for (const e of [-1, 1]) for (const q of [.55, .95]) t.batang('besi', [e * (w / 2 + .4), y + h + q, z0 - .4], [e * (w / 2 + .4), y + h + q, z1 + .4], .025, 4, '#f6f3ea'); };
  dek(2.9, 6.6, -13, 7.5, 2.4); dek(5.4, 5.8, -11, 6, 2.2); dek(7.7, 4.4, 1, 5.5, 2); t.kotak('kaca', 0, 8.5, 5.5, 4.1, .85, .12, KACA);
  t.putar('besi', 0, 7.7, -6, [[1.15, 0], [1.05, 1.6], [1.05, 2.5], [.95, 3.4]], 14, ['#d9862f', '#d9862f', '#f2efe6', '#27323a'], { sz: 1.5 }); t.batang('besi', [0, 9.7, 3], [0, 13, 2.6], .08, 6, '#f6f3ea'); t.batang('besi', [-1.2, 11.8, 2.8], [1.2, 11.8, 2.8], .04, 4, '#f6f3ea');
  for (const e of [-1, 1]) for (const z of [-8, -4.4, -1]) { t.bola('besi', e * 3.35, 7.9, z, .5, '#e8743b', { sz: 2.4, sy: .7, n: 5 }); }
  if (nama) for (const e of [-1, 1]) t.segi('tanda', e > 0 ? [4.34, 1.35, 2] : [-4.34, 1.35, -6], e > 0 ? [4.34, 1.35, -6] : [-4.34, 1.35, 2], e > 0 ? [4.36, 2.35, -6] : [-4.36, 2.35, 2], e > 0 ? [4.36, 2.35, 2] : [-4.36, 2.35, -6], '#ffffff', { rect: nama.rect });
}
export function kereta(t, loko, c = '#e8e6df', c2 = '#c8483c', L = 14) {
  const w = 2.7, z = L / 2; t.kotak('cat', 0, .55, 0, w - .3, .4, L - .4, HITAM);
  for (const k of [-z + 2, z - 2]) for (const s of [-1, 1]) for (const q of [-.7, .7]) roda(t, s * .72, .45, k + q, .45, .14, '#7a7e84');
  if (loko) { t.kotak('besi', 0, .95, -.6, w, 2.2, L - 1.4, c2); t.kotak('besi', 0, 1.6, -.6, w + .02, .5, L - 1.4, '#f2efe6'); t.kotak('besi', 0, .95, z - .7, w, 1.3, 1.4, c2); t.miring(0, 2.2, z - .72, -.32, 0, 0, t => t.kotak('kaca', 0, 0, 0, w - .2, 1.05, .1, KACA)); t.kotak('besi', 0, 3.1, -.6, w - .3, .3, L - 2, '#5a5e64'); for (const s of [-1, 1]) { t.kotak('lampu', s * .8, 1.3, z + .02, .34, .26, .06, '#fff3cf'); for (let i = 0; i < 5; i++) t.kotak('cat', s * (w / 2 + .01), 2.2, -z + 2 + i * 1.7, .03, .7, 1.1, '#3c4046'); } }
  else { t.kotak('besi', 0, .95, 0, w, 1, L - .3, c); t.kotak('besi', 0, 1.55, 0, w + .02, .3, L - .3, c2); t.kotak('kacaMalam', 0, 1.95, 0, w - .06, .85, L - .4, '#355468'); t.kotak('besi', 0, 2.8, 0, w, .3, L - .3, c); t.putar('besi', 0, 0, 0, [[0, 0]], 4, c); t.kotak('besi', 0, 3.1, 0, w - .5, .22, L - .6, '#b9bcbd'); for (const s of [-1, 1]) { for (let i = 0; i <= 6; i++) t.kotak('besi', s * (w / 2 - .02), 1.95, -z + .4 + i * (L - .8) / 6, .07, .85, .35, c); for (const k of [-z + .9, z - .9]) t.kotak('cat', s * (w / 2 + .015), 1, k, .02, 1.8, .8, c2); } }
}
export function ekskavator(t, c = '#efb02e') {
  for (const s of [-1, 1]) { t.kotak('besi', s * 1.05, .08, 0, .55, .75, 3.6, '#2c2e33'); for (let i = 0; i < 5; i++) roda(t, s * 1.05, .42, -1.3 + i * .65, .3, .6, '#5a5e64'); }
  t.tabung('besi', 0, .75, 0, .8, .3, 12, '#3c4046'); t.kotak('besi', 0, 1.05, -.5, 2.3, 1, 2.6, c); t.kotak('besi', 0, 2.05, -1.2, 2.2, .35, 1.1, gelap(c, .8)); t.kotak('besi', -.6, 1.05, .9, 1, .5, 1, c); t.kotak('kaca', -.6, 1.55, .75, 1, 1.15, 1.2, KACA); t.kotak('besi', -.6, 2.7, .75, 1.1, .1, 1.3, c); t.kotak('besi', 0, 1.05, -1.95, 2.3, 1.1, .5, '#33363b');
  const p = [[.4, 1.6, .8], [.4, 4.1, 2.8], [.4, 3.2, 5], [.4, 1.2, 5.1]]; t.batang('besi', p[0], p[1], .24, 6, c); t.batang('besi', p[1], p[2], .2, 6, c); t.batang('besi', p[2], p[3], .16, 6, c); t.batang('besi', [.4, 1.7, 1.4], [.4, 3.6, 2.6], .09, 6, KROM); t.batang('besi', [.4, 4.35, 2.4], [.4, 3.6, 4.4], .08, 6, KROM);
  t.miring(.4, .75, 5.1, .4, 0, 0, t => { t.kotak('besi', 0, 0, 0, 1, .1, .8, '#5a5e64'); t.kotak('besi', 0, 0, .4, 1, .7, .08, '#5a5e64'); for (const s of [-1, 1]) t.kotak('besi', s * .48, 0, 0, .06, .6, .8, '#5a5e64'); for (let i = 0; i < 4; i++) t.kotak('besi', -.38 + i * .25, -.02, -.48, .08, .08, .22, KROM); });
}
export function kontainer(t, x, y, z, ry, c) { t.di(x, y, z, ry, 1, t => { t.kotak('seng', 0, 0, 0, 2.4, 2.5, 6, c, { uv: 1.3 }); for (const s of [-1, 1]) for (const e of [-1, 1]) t.kotak('besi', s * 1.17, 0, e * 2.97, .12, 2.52, .12, gelap(c, .7)); t.kotak('cat', 0, .1, 3.01, .05, 2.3, .03, gelap(c, .6)); for (const s of [-.35, .35]) t.batang('besi', [s, .2, 3.05], [s, 2.3, 3.05], .02, 4, KROM); }); }
