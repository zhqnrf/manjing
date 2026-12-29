// Pohon, semak, rumput: geometri sekali buat, digambar berulang (instancing) per petak dunia.
import * as THREE from 'three';
import { Tukang, acak, warna, D, T, MW, MH, AIR, TANAH, RUMPUT, jenis, tertutup, hashXY, clamp } from './alat.js';
import { tinggiTanah, jarakAir, jarakDatar, fbm } from './medan.js';

let RINGAN = false;
const seg01 = x => Math.abs((((x % 2) + 2) % 2) - 1);
function gumpal(t, x, y, z, r, w1, w2, benih, sy = .8, kartu = true) {      // inti gelap + gugus daun di luarnya
  const q = acak(benih), o = t.isi('daun'), a = warna(w1), b = warna(w2), n = RINGAN ? 5 : 6, s = RINGAN ? 7 : 8, id = [], isi = kartu ? (RINGAN ? .92 : .8) : 1, gl = kartu ? (RINGAN ? .84 : .62) : 1;
  for (let i = 0; i <= n; i++) { const th = Math.PI * i / n, R = []; for (let j = 0; j <= s; j++) { const ph = j / s * Math.PI * 2, jj = j % s; const k = (1 + (Math.sin(jj * 2.4 + benih) * Math.cos(i * 1.9 + benih * 2)) * .16) * isi; const nx = Math.sin(th) * Math.cos(ph), ny = Math.cos(th), nz = Math.sin(th) * Math.sin(ph); const v = clamp(ny * .5 + .5, 0, 1) * .85 + (hashXY(i * 7 + benih, jj) - .5) * .3, c = a.map((c0, e) => (c0 + (b[e] - c0) * v) * gl); R.push(t.titik(o, x + nx * r * k, y + ny * r * k * sy, z + nz * r * k, nx, ny * .8 + .2, nz, j / s * 2, i / n * 1.4, c)); } id.push(R); }
  for (let i = 0; i < n; i++) for (let j = 0; j < s; j++) { const A = id[i][j], B = id[i][j + 1], C = id[i + 1][j], E = id[i + 1][j + 1]; if (i) o.i.push(A, B, C); if (i < n - 1) o.i.push(B, E, C); }
  if (!kartu) return; const N = RINGAN ? Math.round(clamp(r * 7, 4, 12)) : Math.round(clamp(r * 24, 10, 40));
  for (let i = 0; i < N; i++) {            // kartu daun: tersebar merata, miring acak, normal mengikuti bola agar cahayanya lembut
    const ny = 1 - 2 * (i + .5) / N, rr = Math.sqrt(1 - ny * ny), ph = i * 2.39996 + benih, nx = Math.cos(ph) * rr, nz = Math.sin(ph) * rr; if (ny < -.82) continue; const k = q.antara(.74, .98), px = x + nx * r * k, py = y + ny * r * k * sy, pz = z + nz * r * k, L = q.antara(.44, .62) * Math.pow(r, .62) * (RINGAN ? 1.35 : 1), rt = q() * 6.28;
    let ux = nz + q.antara(-.5, .5), uy = q.antara(-.35, .35), uz = -nx + q.antara(-.5, .5); let l = Math.hypot(ux, uy, uz) || 1; ux /= l; uy /= l; uz /= l; let vx = ny * uz - nz * uy, vy = nz * ux - nx * uz, vz = nx * uy - ny * ux; l = Math.hypot(vx, vy, vz) || 1; vx /= l; vy /= l; vz /= l; const Cx = Math.cos(rt), Sx = Math.sin(rt), v = clamp(ny * .5 + .5, 0, 1), c = a.map((c0, e) => (c0 + (b[e] - c0) * clamp(v + q.antara(-.18, .22), 0, 1.15)) * q.antara(.92, 1.12));
    const P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([e, f]) => { const g = (e * Cx - f * Sx) * L, h = (e * Sx + f * Cx) * L; return t.titik(o, px + ux * g + vx * h, py + uy * g + vy * h, pz + uz * g + vz * h, nx, ny * .75 + .3, nz, 10 + (e + 1) / 2, (f + 1) / 2, c); }); o.i.push(P[0], P[1], P[2], P[0], P[2], P[3]);
  }
}
const batangD = (t, a, b, r, r2, w) => { const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), L = d.length(); t.tumpuk.push(t.m.clone()); t.m.multiply(new THREE.Matrix4().compose(new THREE.Vector3(...a), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1))); const o = t.isi('daun'), n0 = o.u.length; t.putar('daun', 0, 0, 0, [[r * 1.25, 0], [r, L * .12], [(r + r2) / 2, L * .55], [r2, L]], r > .15 ? 10 : 7, w); for (let i = n0; i < o.u.length; i += 2) { o.u[i] = -10 - o.u[i] * Math.max(1, Math.round(r * 5)); o.u[i + 1] *= .5; } t.m = t.tumpuk.pop(); };
function pelepah(t, m, x, y, z, ry, L, naik, turun, lebar, w1, w2, seg = 5, sirip = false) {   // daun panjang melengkung
  const o = t.isi(m), a = warna(w1), b = warna(w2), c = Math.cos(ry), s = Math.sin(ry); let pr = null; if (sirip) { lebar *= 1.75; seg += 2; } const Ku = k => sirip ? 10 + k * .98 : k * 3;
  for (let i = 0; i <= seg; i++) {
    const k = i / seg, d = L * k * (1 - .18 * k), yy = y + naik * k - turun * k * k, wd = lebar * (sirip ? Math.pow(Math.sin(Math.PI * Math.min(1, k * .9 + .1)), .6) : Math.sin(Math.PI * Math.min(1, k * .92 + .1))) + .02, col = a.map((q, e) => q + (b[e] - q) * k);
    const cx = x + s * d, cz = z + c * d, A = t.titik(o, cx + c * wd, yy - wd * .45, cz - s * wd, c * .3, .9, -s * .3, Ku(k), 0, col), M = t.titik(o, cx, yy, cz, 0, 1, 0, Ku(k), .5, col.map(q => q * 1.12)), B = t.titik(o, cx - c * wd, yy - wd * .45, cz + s * wd, -c * .3, .9, s * .3, Ku(k), 1, col);
    if (pr) { o.i.push(pr[0], A, pr[1], A, M, pr[1], pr[1], M, pr[2], M, B, pr[2]); } pr = [A, M, B];
  }
}
export function bentukTanaman() {
  const G = {}, buat = (nm, m, fn) => { rakit(nm, m, fn); if (m === 'daun') { const d = G[nm]; RINGAN = true; rakit(nm, m, fn); RINGAN = false; d.jauh = G[nm].geo; G[nm] = d; } }, rakit = (nm, m, fn) => { const t = new Tukang(); if (RINGAN) t.halus = .6; fn(t); if (m !== 'padi') { const u = t.b[m].u; for (let i = 0; i < u.length; i += 2) { if (u[i] >= 9.5) u[i] = .502 + (u[i] - 10) * .496; else if (u[i] <= -9.5) { u[i] = .01 + .48 * seg01(u[i]); u[i + 1] = .01 + .48 * seg01(u[i + 1]); } else { u[i] = .01 + .48 * seg01(u[i]); u[i + 1] = .51 + .48 * seg01(u[i + 1]); } } } G[nm] = { geo: t.geo(m), bahan: m }; };
  const K = '#7a5a3e';
  buat('rindang', 'daun', t => { batangD(t, [0, -.4, 0], [.1, 2.2, 0], .24, .16, K); batangD(t, [.1, 1.9, 0], [1, 3.1, .3], .11, .06, K); batangD(t, [.1, 1.9, 0], [-.8, 3, -.4], .11, .06, K); gumpal(t, 0, 4.1, 0, 1.7, '#3f6a2c', '#8fb955', 1); gumpal(t, 1.2, 3.4, .5, 1.15, '#3c652a', '#84ae4e', 2); gumpal(t, -1.1, 3.3, -.4, 1.2, '#38602a', '#7da94b', 3); gumpal(t, .1, 3.2, 1.1, 1, '#365d28', '#88b150', 4); gumpal(t, .2, 5, -.3, 1.05, '#4a7833', '#a3c963', 5); });
  buat('tinggi', 'daun', t => { batangD(t, [0, -.4, 0], [0, 4, 0], .2, .12, '#8a6b4c'); gumpal(t, 0, 4, 0, 1.25, '#3a6430', '#76a449', 6, 1); gumpal(t, .3, 5.4, .1, 1.05, '#437036', '#86b352', 7, 1.05); gumpal(t, -.15, 6.6, 0, .75, '#4f8040', '#a0c764', 8, 1.15); });
  buat('mangga', 'daun', t => { batangD(t, [0, -.4, 0], [0, 1.6, 0], .22, .18, K); gumpal(t, 0, 3, 0, 1.75, '#2f5a2b', '#6f9e42', 9, .82); gumpal(t, .9, 2.6, .7, 1, '#2f5a2b', '#79a848', 10); for (let i = 0; i < 9; i++) { const a = i * 2.4; t.bola('daun', Math.sin(a) * 1.55, 2.3 + (i % 3) * .5, Math.cos(a) * 1.55, .13, '#f0b23e', { n: 3, seg: 5 }); } });
  buat('kelapa', 'pelepah', t => { let p = [0, -.4, 0]; for (let i = 0; i < 6; i++) { const k = (i + 1) / 6, q = [k * k * 1.3, -.4 + k * 7.2, k * .2]; const d = t.b; t.b = { daun: t.isi('pelepah') }; batangD(t, p, q, .2 - i * .015, .19 - i * .015, i % 2 ? '#9a8263' : '#8d7557'); t.b = d; p = q; } for (let i = 0; i < 11; i++) pelepah(t, 'pelepah', p[0], p[1], p[2], i * .571 + (i % 2) * .2, 2.9 + (i % 3) * .3, 1.1 + (i % 2) * .5, 2.6 + (i % 3) * .4, .42, '#5f8f36', '#a6bd55', 5, true); for (let i = 0; i < 5; i++) t.bola('pelepah', p[0] + Math.sin(i * 1.26) * .27, p[1] - .28, p[2] + Math.cos(i * 1.26) * .27, .17, i % 2 ? '#8fae45' : '#c79a3e', { n: 4, seg: 6 }); });
  buat('sawit', 'pelepah', t => { const d = t.b; t.b = { daun: t.isi('pelepah') }; batangD(t, [0, -.4, 0], [0, 2.6, 0], .36, .32, '#6f5a42'); t.b = d; for (let i = 0; i < 7; i++) for (let j = 0; j < 4; j++) t.bola('pelepah', Math.sin(i * .9 + j * .4) * .33, .3 + j * .6, Math.cos(i * .9 + j * .4) * .33, .1, '#57452f', { n: 2, seg: 4 }); for (let i = 0; i < 14; i++) pelepah(t, 'pelepah', 0, 2.6, 0, i * .449, 2.5 + (i % 3) * .25, 1.5 + (i % 2) * .6, 2.3, .38, '#3f6f2d', '#86a848', 4, true); for (let i = 0; i < 4; i++) t.bola('pelepah', Math.sin(i * 1.57) * .4, 2.35, Math.cos(i * 1.57) * .4, .22, '#c8502c', { n: 4, seg: 6 }); });
  buat('pisang', 'pelepah', t => { const d = t.b; t.b = { daun: t.isi('pelepah') }; batangD(t, [0, -.3, 0], [0, 1.7, 0], .14, .1, '#9aa65c'); batangD(t, [.5, -.3, .3], [.55, 1, .3], .09, .06, '#9aa65c'); t.b = d; for (let i = 0; i < 7; i++) pelepah(t, 'pelepah', 0, 1.65, 0, i * .9, 1.5, 1.1, 1.2, .3, '#6f9f3b', '#b4cc62', 4); for (let i = 0; i < 4; i++) pelepah(t, 'pelepah', .55, 1, .3, i * 1.6, .9, .8, .7, .2, '#7fae44', '#bcd36a', 3); });
  buat('semak', 'daun', t => { gumpal(t, 0, .35, 0, .62, '#416b2d', '#8db552', 11, .75); gumpal(t, .5, .28, .2, .42, '#3e672b', '#98be5b', 12, .8); gumpal(t, -.4, .25, .3, .4, '#476f30', '#86ad4c', 13, .8); });
  buat('bunga', 'daun', t => { gumpal(t, 0, .3, 0, .5, '#41702f', '#7fae4a', 14, .7); const q = acak(3); for (let i = 0; i < 12; i++) { const a = q() * 6.28, r = q.antara(.2, .5); t.bola('daun', Math.sin(a) * r, .42 + q() * .22, Math.cos(a) * r, .07, q.pilih(['#f7c948', '#ff8fa3', '#ffffff', '#ff6b4a']), { n: 2, seg: 5 }); } });
  buat('bambu', 'daun', t => { const q = acak(8); for (let i = 0; i < 9; i++) { const x = q.antara(-.6, .6), z = q.antara(-.6, .6), X = x * 2.4, Z = z * 2.4, y = q.antara(4.5, 6.5); batangD(t, [x, -.3, z], [X, y, Z], .06, .03, q.pilih(['#a7b454', '#8fa148', '#c0b862'])); gumpal(t, X, y * .92, Z, q.antara(.5, .8), '#5c8238', '#abc564', 20 + i, .9); } });
  buat('beringin', 'daun', t => { batangD(t, [0, -.4, 0], [0, 3, 0], .75, .55, '#6d5742'); for (let i = 0; i < 9; i++) { const a = i * .7; batangD(t, [Math.sin(a) * 1.1, -.3, Math.cos(a) * 1.1], [Math.sin(a) * .5, 3.4, Math.cos(a) * .5], .09, .06, '#7a634b'); } for (let i = 0; i < 9; i++) { const a = i * .698; gumpal(t, Math.sin(a) * 2.9, 4.6 + (i % 3) * .5, Math.cos(a) * 2.9, 1.9, '#2f5626', '#729c42', 30 + i, .72); } gumpal(t, 0, 6.2, 0, 2.7, '#3b652c', '#86b04c', 40, .75); });
  buat('batu', 'daun', t => { gumpal(t, 0, .15, 0, .6, '#6f6d66', '#b1ada2', 15, .6, false); gumpal(t, .55, .05, .3, .35, '#6f6d66', '#a6a297', 16, .7, false); });
  buat('padi', 'padi', t => { const q = acak(2), o = t.isi('padi'), a = warna('#8aa648'), b = warna('#e2cf78'); for (let i = 0; i < 15; i++) { const x = q.antara(-.16, .16), z = q.antara(-.16, .16), an = q() * 6.28, L = q.antara(.6, .85), k = q.antara(.12, .3), c = Math.cos(an) * .012, s = Math.sin(an) * .012, dx = Math.cos(an + 1) * k, dz = Math.sin(an + 1) * k; const A = t.titik(o, x - c, 0, z - s, 0, 1, 0, 0, 0, a), B = t.titik(o, x + c, 0, z + s, 0, 1, 0, 0, 0, a), C = t.titik(o, x + dx * .5 + c, L * .7, z + dz * .5 + s, 0, 1, 0, 0, 0, b), E = t.titik(o, x + dx * 1.4, L * .92, z + dz * 1.4, 0, 1, 0, 0, 0, b.map(v => v * 1.15)); o.i.push(A, B, C, A, C, E); } });
  buat('rumputan', 'padi', t => { const q = acak(4), o = t.isi('padi'), a = warna('#6d9142'), b = warna('#b9cf73'); for (let i = 0; i < 22; i++) { const x = q.antara(-.48, .48), z = q.antara(-.48, .48), an = q() * 6.28, L = q.antara(.1, .36), c = Math.cos(an) * .022, s = Math.sin(an) * .022, k = q.antara(.03, .14); const A = t.titik(o, x - c, -.03, z - s, 0, 1, 0, 0, 0, a), B = t.titik(o, x + c, -.03, z + s, 0, 1, 0, 0, 0, a), C = t.titik(o, x + s * 5 * k * 10, L, z + c * 5 * k * 10, 0, 1, 0, 0, 0, b); o.i.push(A, B, C); } });
  return G;
}

// letak semua tanaman; hasil: [{j,x,z,s,ry}] (posisi meter)
export function letakTanaman(tambahan) {
  const r = acak(77), L = [], taruh = (j, x, z, s = 1) => L.push({ j, x, z, s: s * r.antara(.82, 1.2), ry: r() * 6.28, c: r.antara(.84, 1.12) });
  const pohon = () => { const v = r(); return v < .42 ? 'rindang' : v < .68 ? 'tinggi' : v < .84 ? 'mangga' : 'bambu'; };
  for (const [k, x, y] of D.deco) { if (k === 'tree') taruh(jarakDatar(x, y) < 3 && jarakAir(x, y) > 4 ? pohon() : r() < .5 ? 'tinggi' : pohon(), (x + .5) * T, (y + 1.5) * T); if (k === 'palm') taruh('sawit', (x + .5) * T, (y + 1.5) * T); if (k === 'flower') taruh('bunga', (x + .5) * T, (y + .5) * T); }
  const jalanDekat = (x, y) => jarakDatar(x, y) < 1;
  for (let y = 1; y < MH - 1; y++) for (let x = 1; x < MW - 1; x++) {
    if (jenis(x, y) !== TANAH) continue; const a = jarakAir(x, y), v = hashXY(x * 3 + 1, y * 5 + 2), px = (x + .5) * T + (v - .5) * 1.6, pz = (y + .5) * T + (hashXY(y, x) - .5) * 1.6;
    const bebas = !tertutup(x, y);
    if (a === 2 && v < .13) taruh('kelapa', px, pz); else if (a === 3 && v < .05) taruh('kelapa', px, pz);
    else if (a <= 1 && v < .02) taruh('batu', px, pz, .8);
    else if (!jalanDekat(x, y) && a > 3) { const h = fbm(x * .16 + 50, y * .16); if (h > .56 && v < .3) taruh(v < .1 ? pohon() : v < .2 ? 'semak' : 'tinggi', px, pz); else if (v > .985) taruh('batu', px, pz); else if (v > .95) taruh('semak', px, pz); else if (v > .938) taruh('pisang', px, pz); }
    else if (bebas && jalanDekat(x, y) && a > 2 && v > .965) taruh(v > .985 ? 'bunga' : 'semak', px, pz, .7);
  }
  for (const q of tambahan) L.push({ ry: r() * 6.28, c: r.antara(.9, 1.1), s: 1, ...q });
  return L;
}
export function tanamDiPetak(L, G, bahan, PET, grupDari, instBahan) {
  const kotak = new Map(); for (const p of L) { const cx = Math.floor(p.x / T / PET), cy = Math.floor(p.z / T / PET), k = cx + ',' + cy + ',' + p.j; (kotak.get(k) || kotak.set(k, []).get(k)).push(p); }
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color();
  for (const [k, arr] of kotak) { const [cx, cy, j] = k.split(','), g = grupDari(+cx, +cy); if (!g) continue; const G0 = G[j], im = new THREE.InstancedMesh(G0.geo, bahan[G0.bahan], arr.length);
    arr.forEach((p, i) => { m.compose(new THREE.Vector3(p.x, p.y ?? tinggiTanah(p.x, p.z), p.z), q.setFromAxisAngle(up, p.ry), new THREE.Vector3(p.s, p.s, p.s)); im.setMatrixAt(i, m); im.setColorAt(i, c.setRGB(p.c, p.c, p.c * .96)); });
    im.castShadow = j !== 'padi' && j !== 'rumputan'; im.receiveShadow = true; im.computeBoundingSphere(); im.userData.jenis = j; if (G0.jauh) { im.userData.dekat = G0.geo; im.userData.jauh = G0.jauh; (g.userData.pohon ||= []).push(im); } g.add(im); }
}
// rumput rimbun yang mengikuti pemain
export class RumputDekat {
  constructor(G, bahan, n = 900, R = 24) { this.n = n; this.R = R; this.im = new THREE.InstancedMesh(G.rumputan.geo, bahan.padi, n); this.im.frustumCulled = false; this.im.receiveShadow = true; this.px = 1e9; this.pz = 1e9; }
  perbarui(p) {
    if (!this.im.visible || Math.hypot(p.x - this.px, p.z - this.pz) < 4) return; this.px = p.x; this.pz = p.z; const m = new THREE.Matrix4(), g = 1.05, R = this.R; let i = 0;
    const x0 = Math.floor((p.x - R) / g), z0 = Math.floor((p.z - R) / g), n = Math.ceil(R * 2 / g);
    for (let a = 0; a <= n && i < this.n; a++) for (let b = 0; b <= n && i < this.n; b++) { const X = x0 + a, Z = z0 + b, h = hashXY(X, Z); if (h > .5) continue; const x = (X + hashXY(Z, X)) * g, z = (Z + h * 2) * g, d = Math.hypot(x - p.x, z - p.z); if (d > R) continue; const tx = Math.floor(x / T), tz = Math.floor(z / T), k = jenis(tx, tz); if ((k !== TANAH && k !== RUMPUT) || jarakAir(tx, tz) < 3) continue; const s = (.7 + h * 1.3) * clamp((R - d) / 6, .05, 1); m.makeRotationY(h * 40).scale(new THREE.Vector3(s, s, s)).setPosition(x, tinggiTanah(x, z), z); this.im.setMatrixAt(i++, m); }
    this.im.count = i; this.im.instanceMatrix.needsUpdate = true;
  }
}
