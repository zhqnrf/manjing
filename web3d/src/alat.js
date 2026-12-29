// Alat dasar: angka acak tetap, ukuran dunia, dan "Tukang" (perakit geometri gabungan per bahan).
import * as THREE from 'three';
import D from './dunia.json';

export { D };
export const T = 3;                       // 1 petak peta = 3 meter
export const MW = D.mw, MH = D.mh;
export const AIR = 0, TANAH = 1, JALAN = 2, TROTOAR = 3, SETAPAK = 4, SAWAH = 5, DERMAGA = 6, RUMPUT = 7, GANG = 8;

export const jenis = (x, y) => (x < 0 || y < 0 || x >= MW || y >= MH) ? AIR : D.g[y].charCodeAt(x) - 48;
export const tertutup = (x, y) => (x < 0 || y < 0 || x >= MW || y >= MH) ? true : D.block[y][x] === '1';
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
export const halus = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const redam = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export function redamSudut(a, b, k, dt) {
  let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2;
  return a + d * (1 - Math.exp(-k * dt));
}
export function acak(benih) {
  let s = (benih >>> 0) || 1;
  const f = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  f.antara = (a, b) => a + (b - a) * f();
  f.bulat = (a, b) => Math.floor(f.antara(a, b + 1));
  f.pilih = arr => arr[Math.floor(f() * arr.length)];
  return f;
}
export const hashXY = (x, y) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export function hashTeks(s) { let h = 7; for (let i = 0; i < s.length; i++) h = Math.imul(h, 31) + s.charCodeAt(i) | 0; return h >>> 0; }

const _c = new THREE.Color();
const _cache = new Map();
export function warna(c) {                // warna sRGB (hex / [r,g,b]) -> linear
  if (Array.isArray(c)) { _c.setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace); return [_c.r, _c.g, _c.b]; }
  let v = _cache.get(c);
  if (!v) { _c.set(c); v = [_c.r, _c.g, _c.b]; _cache.set(c, v); }
  return v;
}
export function gelap(hex, k) { const c = new THREE.Color(hex); c.multiplyScalar(k); return '#' + c.getHexString(); }

const UV = { dinding: 3, bata: 2, genteng: 1.6, kayu: 2, seng: 2, cat: 1, kaca: 2, kacaMalam: 2, lampu: 1, tanda: 1, fasad: 12, besi: 1, daun: 1 };

class Isi { constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; } }

// simpan normal & warna lebih ringkas (hemat memori tablet); warna > 1 tetap pecahan
function padat(a, J, k) { const n = a.length, b = new J(n); for (let i = 0; i < n; i++) { if (a[i] > 1.0001) return new THREE.Float32BufferAttribute(a, 3); b[i] = Math.round(a[i] * k); } return new THREE.BufferAttribute(b, 3, true); }

export class Tukang {
  constructor() { this.halus = 1; this.b = {}; this.m = new THREE.Matrix4(); this.tumpuk = []; this.v = new THREE.Vector3(); this.nm = new THREE.Vector3(); }
  isi(m) { return this.b[m] || (this.b[m] = new Isi()); }
  di(x, y, z, ry = 0, s = 1, fn) {
    this.tumpuk.push(this.m.clone());
    const t = new THREE.Matrix4().makeRotationY(ry); if (s !== 1) t.scale(new THREE.Vector3(s, s, s)); t.setPosition(x, y, z);
    this.m.multiply(t);
    if (fn) { fn(this); this.m = this.tumpuk.pop(); }
    return this;
  }
  miring(x, y, z, rx, ry, rz, fn) {
    this.tumpuk.push(this.m.clone());
    this.m.multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(x, y, z));
    fn(this); this.m = this.tumpuk.pop(); return this;
  }
  titik(o, x, y, z, nx, ny, nz, u, v, c) {
    this.v.set(x, y, z).applyMatrix4(this.m); this.nm.set(nx, ny, nz).transformDirection(this.m);
    o.p.push(this.v.x, this.v.y, this.v.z); o.n.push(this.nm.x, this.nm.y, this.nm.z); o.u.push(u, v); o.c.push(c[0], c[1], c[2]);
    return o.p.length / 3 - 1;
  }
  // segi empat a,b,c,d berlawanan arah jarum jam dilihat dari luar; uv dalam meter / ukuran bahan
  segi(m, a, b, c, d, w, op = {}) {
    const o = this.isi(m), k = op.uv || UV[m] || 1, col = warna(w), low = op.bawah ? col.map(x => x * op.bawah) : col;
    const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [d[0] - a[0], d[1] - a[1], d[2] - a[2]];
    let nx = e1[1] * e2[2] - e1[2] * e2[1], ny = e1[2] * e2[0] - e1[0] * e2[2], nz = e1[0] * e2[1] - e1[1] * e2[0];
    const L = Math.hypot(nx, ny, nz) || 1; nx /= L; ny /= L; nz /= L;
    const lu = Math.hypot(...e1), lv = Math.hypot(...e2);
    const R = op.rect;                    // [u0,v0,u1,v1] untuk atlas
    const uv = R ? [[R[0], R[1]], [R[2], R[1]], [R[2], R[3]], [R[0], R[3]]]
      : op.pas ? [[0, 0], [op.pas[0], 0], [op.pas[0], op.pas[1]], [0, op.pas[1]]]
        : m === 'kayu' && lv > lu * 1.6 ? [[0, 0], [0, lu / k], [lv / k, lu / k], [lv / k, 0]] : [[0, 0], [lu / k, 0], [lu / k, lv / k], [0, lv / k]];
    const s = [a, b, c, d].map((p, i) => this.titik(o, p[0], p[1], p[2], nx, ny, nz, uv[i][0], uv[i][1], i < 2 ? low : col));
    o.i.push(s[0], s[1], s[2], s[0], s[2], s[3]);
    if (op.dua) this.segi(m, b, a, d, c, w, { ...op, dua: false });
  }
  tiga(m, a, b, c, w, k) {
    const o = this.isi(m), q = k || UV[m] || 1, col = warna(w);
    const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    let nx = e1[1] * e2[2] - e1[2] * e2[1], ny = e1[2] * e2[0] - e1[0] * e2[2], nz = e1[0] * e2[1] - e1[1] * e2[0];
    const L = Math.hypot(nx, ny, nz) || 1, lu = Math.hypot(...e1); nx /= L; ny /= L; nz /= L;
    const pu = (e2[0] * e1[0] + e2[1] * e1[1] + e2[2] * e1[2]) / (lu || 1), pv = L / (lu || 1);
    o.i.push(this.titik(o, ...a, nx, ny, nz, 0, 0, col), this.titik(o, ...b, nx, ny, nz, lu / q, 0, col), this.titik(o, ...c, nx, ny, nz, pu / q, pv / q, col));
  }
  // kotak: pusat x,z; dasar y
  kotak(m, x, y, z, w, h, d, c, op = {}) {
    const x0 = x - w / 2, x1 = x + w / 2, z0 = z - d / 2, z1 = z + d / 2, y1 = y + h, lewat = op.lewat || '';
    const s = { uv: op.uv, bawah: op.bawah };
    if (!lewat.includes('d')) this.segi(m, [x0, y, z1], [x1, y, z1], [x1, y1, z1], [x0, y1, z1], c, s);
    if (!lewat.includes('b')) this.segi(m, [x1, y, z0], [x0, y, z0], [x0, y1, z0], [x1, y1, z0], c, s);
    if (!lewat.includes('k')) this.segi(m, [x0, y, z0], [x0, y, z1], [x0, y1, z1], [x0, y1, z0], c, s);
    if (!lewat.includes('n')) this.segi(m, [x1, y, z1], [x1, y, z0], [x1, y1, z0], [x1, y1, z1], c, s);
    if (!lewat.includes('a')) this.segi(m, [x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], c, { uv: op.uv });
    if (op.alas) this.segi(m, [x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1], c, { uv: op.uv });
  }
  // badan putar: daftar [jari-jari, tinggi]
  putar(m, x, y, z, prof, seg, c, op = {}) { if (this.halus < 1 && seg > 6) seg = Math.max(6, Math.round(seg * this.halus));
    const o = this.isi(m), n = prof.length, sx = op.sx || 1, sz = op.sz || 1;
    const cs = Array.isArray(c) && typeof c[0] === 'string' ? c.map(warna) : null, c1 = cs ? null : warna(c);
    const awal = [];
    for (let i = 0; i < n; i++) {
      const a = prof[Math.max(0, i - 1)], b = prof[Math.min(n - 1, i + 1)];
      const dr = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dr, dy) || 1; const r = [];
      for (let j = 0; j <= seg; j++) {
        const t = j / seg * Math.PI * 2 + (op.geser || 0), cx = Math.sin(t), cz = Math.cos(t);
        r.push(this.titik(o, x + cx * prof[i][0] * sx, y + prof[i][1], z + cz * prof[i][0] * sz, cx * dy / L, -dr / L, cz * dy / L, j / seg * (op.ulang || 1), prof[i][1] / (UV[m] || 1), cs ? cs[i] : c1));
      }
      awal.push(r);
    }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < seg; j++) {
      const a = awal[i][j], b = awal[i][j + 1], d = awal[i + 1][j], e = awal[i + 1][j + 1];
      if (prof[i][0] > 1e-5) o.i.push(a, b, d); if (prof[i + 1][0] > 1e-5) o.i.push(b, e, d);
    }
  }
  // permukaan licin dari jaring titik P[baris][kolom]=[x,y,z,warna?]; normal dihaluskan
  kisi(m, P, c, op = {}) {
    const o = this.isi(m), C = warna(c), n = P.length, k = P[0].length, q = UV[m] || 1, id = [], tutup = op.tutup, B = op.balik ? -1 : 1;
    for (let i = 0; i < n; i++) { const R = []; for (let j = 0; j < k; j++) {
      const jl = j ? j - 1 : tutup ? k - 2 : 0, jr = j < k - 1 ? j + 1 : tutup ? 1 : j; let a = P[i][jl], b = P[i][jr]; const d = P[Math.max(0, i - 1)][j], e = P[Math.min(n - 1, i + 1)][j];
      let ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2]; if (ux * ux + uy * uy + uz * uz < 1e-9) { const I = i ? i - 1 : 1; a = P[I][jl]; b = P[I][jr]; ux = b[0] - a[0]; uy = b[1] - a[1]; uz = b[2] - a[2]; } const vx = e[0] - d[0], vy = e[1] - d[1], vz = e[2] - d[2];
      let nx = (uy * vz - uz * vy) * B, ny = (uz * vx - ux * vz) * B, nz = (ux * vy - uy * vx) * B; const L = Math.hypot(nx, ny, nz) || 1, p = P[i][j];
      R.push(this.titik(o, p[0], p[1], p[2], nx / L, ny / L, nz / L, op.uv ? op.uv[0] * j / (k - 1) : p[2] / q, op.uv ? op.uv[1] * i / (n - 1) : p[1] / q, p[3] ? warna(p[3]) : C)); } id.push(R); }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < k - 1; j++) { const a = id[i][j], b = id[i][j + 1], d = id[i + 1][j], e = id[i + 1][j + 1]; B > 0 ? o.i.push(a, b, d, b, e, d) : o.i.push(a, d, b, b, d, e); }
  }
  // badan lonjong sepanjang z: ruas [z, y, setengah lebar, setengah tinggi, pangkat?]
  lonjong(m, R, c, seg = 14) { if (this.halus < 1) seg = Math.max(6, Math.round(seg * this.halus));
    this.kisi(m, R.map(([z, y, a, b, e = 2]) => Array.from({ length: seg + 1 }, (_, j) => { const t = j / seg * Math.PI * 2, S = Math.sin(t), K = Math.cos(t), q = 1 / Math.pow(Math.pow(Math.abs(S), e) + Math.pow(Math.abs(K), e), 1 / e); return [S * a * q, y + K * b * q, z]; })), c, { tutup: true, balik: R[0][0] < R[R.length - 1][0] });
  }
  // bayangan lembut di kaki bangunan, w x d berpusat x,z
  teduhKaki(x, y, z, w, d, e = 1.3) {
    const a = x - w / 2, b = x + w / 2, f = z - d / 2, g = z + d / 2, p = { pas: [1, 1] }, S = (A, B, C, D) => this.segi('teduh', A, B, C, D, '#ffffff', { rect: [0, 1, 1, 0] });
    S([b, y, g], [a, y, g], [a - e, y, g + e], [b + e, y, g + e]); S([a, y, f], [b, y, f], [b + e, y, f - e], [a - e, y, f - e]); S([a, y, g], [a, y, f], [a - e, y, f - e], [a - e, y, g + e]); S([b, y, f], [b, y, g], [b + e, y, g + e], [b + e, y, f - e]);
  }
  tabung(m, x, y, z, r, h, seg, c, op = {}) {
    const r2 = op.r2 ?? r;
    this.putar(m, x, y, z, [[r, 0], [r2, h]], seg, c, op);
    if (!op.buka) { this.putar(m, x, y + h, z, [[r2, 0], [0, 0.0001]], seg, c, op); }
  }
  batang(m, a, b, r, seg, c) {              // tabung dari titik a ke b
    const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), L = d.length();
    this.tumpuk.push(this.m.clone());
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
    this.m.multiply(new THREE.Matrix4().compose(new THREE.Vector3(...a), q, new THREE.Vector3(1, 1, 1)));
    this.tabung(m, 0, 0, 0, r, L, seg, c); this.m = this.tumpuk.pop();
  }
  bola(m, x, y, z, r, c, op = {}) {
    const n = op.n || 6, s = op.seg || 10, sy = op.sy || 1, p = [];
    const dari = op.dari ?? 0, ke = op.ke ?? 1;
    for (let i = 0; i <= n; i++) { const t = Math.PI * (dari + (ke - dari) * i / n); p.push([Math.sin(t) * r, -Math.cos(t) * r * sy]); }
    this.putar(m, x, y, z, p, s, c, op);
  }
  // atap pelana (bubungan sepanjang x), pusat x,z, dasar y, lebar w, dalam d, tinggi h, cucuran e
  pelana(m, x, y, z, w, d, h, e, c, cDinding, mDinding = 'dinding') {
    const x0 = x - w / 2 - e, x1 = x + w / 2 + e, k = h / (d / 2), z0 = z - d / 2 - e, z1 = z + d / 2 + e, yb = y - e * k, yt = y + h, tb = .12;
    this.segi(m, [x0, yb, z1], [x1, yb, z1], [x1, yt, z], [x0, yt, z], c);
    this.segi(m, [x1, yb, z0], [x0, yb, z0], [x0, yt, z], [x1, yt, z], c);
    const bw = '#6b4a35';
    this.segi('kayu', [x1, yb, z1], [x0, yb, z1], [x0, yt, z], [x1, yt, z], bw); this.segi('kayu', [x0, yb, z0], [x1, yb, z0], [x1, yt, z], [x0, yt, z], bw);
    this.kotak('kayu', x, yb - tb, z1, x1 - x0, tb + .05, .06, '#8a5f42'); this.kotak('kayu', x, yb - tb, z0, x1 - x0, tb + .05, .06, '#8a5f42');
    this.kotak(m, x, yt - .06, z, x1 - x0 + .1, .16, .3, gelap(c, .8));
    if (cDinding) {
      this.tiga(mDinding, [x + w / 2, y, z + d / 2], [x + w / 2, y, z - d / 2], [x + w / 2, y + h, z], cDinding);
      this.tiga(mDinding, [x - w / 2, y, z - d / 2], [x - w / 2, y, z + d / 2], [x - w / 2, y + h, z], cDinding);
    }
    for (const s of [x0, x1]) { this.batang('kayu', [s, yb, z1], [s, yt, z], .06, 4, '#8a5f42'); this.batang('kayu', [s, yb, z0], [s, yt, z], .06, 4, '#8a5f42'); }
  }
  // atap limasan: bubungan sepanjang rb di tengah
  limas(m, x, y, z, w, d, h, e, c, rb = null) {
    const W = w / 2 + e, Dp = d / 2 + e, r = (rb ?? Math.max(0, w - d)) / 2, yt = y + h;
    this.segi(m, [x - W, y, z + Dp], [x + W, y, z + Dp], [x + r, yt, z], [x - r, yt, z], c);
    this.segi(m, [x + W, y, z - Dp], [x - W, y, z - Dp], [x - r, yt, z], [x + r, yt, z], c);
    this.tiga(m, [x + W, y, z + Dp], [x + W, y, z - Dp], [x + r, yt, z], c); this.tiga(m, [x - W, y, z - Dp], [x - W, y, z + Dp], [x - r, yt, z], c);
    this.segi('kayu', [x - W, y, z - Dp], [x + W, y, z - Dp], [x + W, y, z + Dp], [x - W, y, z + Dp], '#a88a68');
    const g = gelap(c, .78);
    if (r > 0) this.kotak(m, x, yt - .08, z, r * 2 + .2, .18, .28, g);
    for (const [a, b] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) this.batang(m, [x + a * W, y + .03, z + b * Dp], [x + a * r, yt + .03, z], .09, 4, g);
    this.kotak('kayu', x, y - .16, z + Dp, W * 2, .18, .05, '#8a5f42'); this.kotak('kayu', x, y - .16, z - Dp, W * 2, .18, .05, '#8a5f42');
    this.kotak('kayu', x + W, y - .16, z, .05, .18, Dp * 2, '#8a5f42'); this.kotak('kayu', x - W, y - .16, z, .05, .18, Dp * 2, '#8a5f42');
  }
  geo(m) {
    const o = this.b[m]; if (!o || !o.i.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(o.p, 3)); g.setAttribute('normal', padat(o.n, Int8Array, 127));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(o.u, 2)); g.setAttribute('color', padat(o.c, Uint16Array, 65535));
    g.setIndex(o.i); return g;
  }
  // semua bahan jadi satu Group
  jadi(bahan, op = {}) {
    const g = new THREE.Group();
    for (const m in this.b) {
      const ge = this.geo(m); if (!ge) continue;
      const me = new THREE.Mesh(ge, bahan[m]); if (!bahan[m]) throw new Error('bahan ' + m);
      me.castShadow = op.bayang !== false && !['lampu', 'cahaya', 'tanda', 'teduh', 'noda'].includes(m); me.receiveShadow = !['lampu', 'cahaya', 'teduh', 'noda'].includes(m);
      me.matrixAutoUpdate = !op.diam; g.add(me);
    }
    return g;
  }
}
