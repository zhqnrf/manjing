// Semua tekstur dilukis dengan kanvas (tanpa berkas gambar) + bahan bersama.
import * as THREE from 'three';
import { acak, clamp } from './alat.js';

function kanvas(w, h, fn) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); fn(g, w, h); return c; }
function tex(c, op = {}) {
  const t = new THREE.CanvasTexture(c); t.colorSpace = op.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace;
  if (op.ulang !== false) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = op.aniso ?? 4; t.generateMipmaps = true; return t;
}
function bintik(g, w, h, n, warna, a, r = acak(5), s = [1, 3]) {
  for (let i = 0; i < n; i++) { g.fillStyle = r.pilih(warna); g.globalAlpha = r.antara(a[0], a[1]); const q = r.antara(s[0], s[1]); const x = r() * w, y = r() * h; g.fillRect(x, y, q, q); if (x + q > w) g.fillRect(x - w, y, q, q); if (y + q > h) g.fillRect(x, y - h, q, q); }
  g.globalAlpha = 1;
}
function noda(g, w, h, n, warna, a, rr, r = acak(9)) {        // noda lembut yang menyambung di tepi
  for (let i = 0; i < n; i++) {
    const x = r() * w, y = r() * h, R = r.antara(rr[0], rr[1]), c = r.pilih(warna);
    for (const ox of [-w, 0, w]) for (const oy of [-h, 0, h]) {
      if (x + ox + R < 0 || x + ox - R > w || y + oy + R < 0 || y + oy - R > h) continue;
      const gr = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, R); gr.addColorStop(0, `rgba(${c},${a})`); gr.addColorStop(1, `rgba(${c},0)`);
      g.fillStyle = gr; g.fillRect(x + ox - R, y + oy - R, R * 2, R * 2);
    }
  }
}

export function buatTekstur() {
  const X = {};
  X.rumput = tex(kanvas(512, 512, (g, w, h) => {
    g.fillStyle = '#e4e6d8'; g.fillRect(0, 0, w, h); noda(g, w, h, 60, ['190,205,150', '235,235,205', '175,190,140'], .35, [30, 90]);
    const r = acak(3);
    for (let i = 0; i < 9000; i++) { const x = r() * w, y = r() * h, l = r.antara(3, 9), k = r.antara(-3, 3); g.strokeStyle = r.pilih(['#f7f8e6', '#b9c49c', '#cfd8b2', '#a3b185', '#ffffff']); g.globalAlpha = r.antara(.25, .7); g.lineWidth = r.antara(.7, 1.6); g.beginPath(); g.moveTo(x, y); g.lineTo(x + k, y - l); g.stroke(); }
    g.globalAlpha = 1;
  }));
  X.aspal = tex(kanvas(512, 512, (g, w, h) => {
    g.fillStyle = '#5d6066'; g.fillRect(0, 0, w, h); noda(g, w, h, 40, ['70,72,78', '110,112,116', '60,62,66'], .4, [30, 110]);
    bintik(g, w, h, 16000, ['#8b8d92', '#3f4146', '#6c6e74', '#a4a5a8'], [.2, .6]);
    const r = acak(8); g.strokeStyle = '#35373b'; g.lineWidth = 1.5; g.globalAlpha = .6;
    for (let i = 0; i < 5; i++) { let x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 12; k++) { x += r.antara(-14, 14); y += r.antara(4, 16); g.lineTo(x, y); } g.stroke(); }
    g.globalAlpha = .35; g.fillStyle = '#45474c'; g.fillRect(60, 300, 110, 70); g.globalAlpha = 1;
  }));
  X.trotoar = tex(kanvas(256, 256, (g, w, h) => {
    g.fillStyle = '#b9b3a8'; g.fillRect(0, 0, w, h); const r = acak(4), n = 4, s = w / n;
    for (let y = 0; y < n * 2; y++) for (let x = -1; x < n; x++) { const v = r.bulat(-12, 12); g.fillStyle = `rgb(${190 + v},${182 + v},${170 + v})`; g.fillRect(x * s + (y % 2) * s / 2 + 1.5, y * s / 2 + 1.5, s - 3, s / 2 - 3); }
    bintik(g, w, h, 2600, ['#8f897e', '#d8d2c6'], [.15, .5]);
  }));
  X.tanah = tex(kanvas(512, 512, (g, w, h) => {
    g.fillStyle = '#b08a5e'; g.fillRect(0, 0, w, h); noda(g, w, h, 70, ['150,112,72', '200,164,116', '136,100,64'], .38, [20, 90]);
    bintik(g, w, h, 5000, ['#8a6742', '#d3ad7c', '#7a5a3a', '#c7b08e'], [.2, .6], acak(6), [1, 4]);
    const r = acak(12); for (let i = 0; i < 90; i++) { g.fillStyle = r.pilih(['#9b8f7e', '#b9ac98', '#857a6a']); g.beginPath(); g.ellipse(r() * w, r() * h, r.antara(2, 6), r.antara(2, 4), r() * 3, 0, 7); g.fill(); }
  }));
  X.lumpur = tex(kanvas(256, 256, (g, w, h) => { g.fillStyle = '#7b6344'; g.fillRect(0, 0, w, h); noda(g, w, h, 40, ['92,74,50', '130,108,74', '104,120,104'], .5, [14, 60]); bintik(g, w, h, 1500, ['#5c4930', '#9a7f58'], [.2, .5]); }));
  X.papan = tex(kanvas(256, 256, (g, w, h) => {
    const r = acak(7), n = 8, s = h / n;
    for (let i = 0; i < n; i++) { const v = r.bulat(-16, 16); g.fillStyle = `rgb(${205 + v},${198 + v},${188 + v})`; g.fillRect(0, i * s, w, s); g.fillStyle = 'rgba(40,28,18,.65)'; g.fillRect(0, i * s, w, 2); g.strokeStyle = 'rgba(90,68,46,.28)'; g.lineWidth = 1; for (let k = 0; k < 7; k++) { const y = i * s + r.antara(4, s - 2); g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * .3, y + r.antara(-3, 3), w * .6, y + r.antara(-3, 3), w, y); g.stroke(); } const j = r() * w; g.fillStyle = 'rgba(40,28,18,.5)'; g.fillRect(j, i * s, 2, s); }
  }));
  X.dinding = tex(kanvas(256, 256, (g, w, h) => { g.fillStyle = '#f1efea'; g.fillRect(0, 0, w, h); noda(g, w, h, 34, ['214,208,198', '255,255,255', '222,216,204'], .34, [18, 70]); bintik(g, w, h, 2600, ['#d9d4ca', '#ffffff', '#cfc9bd'], [.15, .5]); }));
  X.bata = tex(kanvas(256, 256, (g, w, h) => {
    g.fillStyle = '#d9d2c6'; g.fillRect(0, 0, w, h); const r = acak(2), ny = 10, nx = 4, sx = w / nx, sy = h / ny;
    for (let y = 0; y < ny; y++) for (let x = -1; x < nx; x++) { const v = r.bulat(-22, 18); g.fillStyle = `rgb(${212 + v},${200 + v},${190 + v})`; g.fillRect(x * sx + (y % 2) * sx / 2 + 1.5, y * sy + 1.5, sx - 3, sy - 3); }
    bintik(g, w, h, 1800, ['#a89c8c', '#efe8dc'], [.15, .45]);
  }));
  X.genteng = tex(kanvas(256, 256, (g, w, h) => {
    const r = acak(11), nx = 8, ny = 6, sx = w / nx, sy = h / ny; g.fillStyle = '#8d8680'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
      const v = r.bulat(-24, 14), gx = g.createLinearGradient(x * sx, 0, (x + 1) * sx, 0), b = 222 + v;
      gx.addColorStop(0, `rgb(${b - 70},${b - 74},${b - 78})`); gx.addColorStop(.35, `rgb(${b + 18},${b + 14},${b + 10})`); gx.addColorStop(.75, `rgb(${b - 22},${b - 26},${b - 30})`); gx.addColorStop(1, `rgb(${b - 88},${b - 92},${b - 96})`);
      g.fillStyle = gx; g.fillRect(x * sx, y * sy, sx, sy); const gy = g.createLinearGradient(0, y * sy, 0, (y + 1) * sy); gy.addColorStop(0, 'rgba(0,0,0,.42)'); gy.addColorStop(.22, 'rgba(0,0,0,0)'); gy.addColorStop(.9, 'rgba(255,255,255,.12)'); gy.addColorStop(1, 'rgba(0,0,0,.35)'); g.fillStyle = gy; g.fillRect(x * sx, y * sy, sx, sy);
    }
    noda(g, w, h, 10, ['90,96,70'], .22, [12, 40]);
  }));
  X.seng = tex(kanvas(256, 256, (g, w, h) => { for (let x = 0; x < w; x++) { const v = 205 + Math.sin(x / w * Math.PI * 2 * 12) * 38; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, 0, 1, h); } noda(g, w, h, 14, ['150,104,70'], .22, [10, 44]); g.fillStyle = 'rgba(60,60,60,.3)'; g.fillRect(0, 126, w, 2); }));
  // muka gedung tinggi: 4 kolom x 4 lantai per ulangan; peta malam = jendela menyala
  const jend = (malam) => kanvas(512, 512, (g, w, h) => {
    g.fillStyle = malam ? '#000' : '#e9e7e2'; g.fillRect(0, 0, w, h); const r = acak(21), n = 4, s = w / n;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const px = x * s + 14, py = y * s + 26, pw = s - 28, ph = s - 52, nyala = r() < .5, hangat = r();
      if (malam) { if (nyala) { g.fillStyle = hangat < .7 ? '#ffce7a' : '#cfe6ff'; g.globalAlpha = r.antara(.55, 1); g.fillRect(px + 3, py + 3, pw - 6, ph - 6); g.globalAlpha = 1; } continue; }
      g.fillStyle = '#b7b3ab'; g.fillRect(px - 4, py - 4, pw + 8, ph + 8); const gr = g.createLinearGradient(px, py, px + pw * .4, py + ph); gr.addColorStop(0, '#9cc3d8'); gr.addColorStop(.5, '#4f7890'); gr.addColorStop(1, '#2f5064'); g.fillStyle = gr; g.fillRect(px, py, pw, ph);
      g.fillStyle = 'rgba(255,255,255,.16)'; g.beginPath(); g.moveTo(px + pw * .2, py); g.lineTo(px + pw * .5, py); g.lineTo(px + pw * .2, py + ph); g.lineTo(px, py + ph); g.fill();
      g.fillStyle = '#d5d2ca'; g.fillRect(px + pw / 2 - 2, py, 4, ph); g.fillStyle = '#cfcbc2'; g.fillRect(px - 8, py + ph + 4, pw + 16, 7); g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(px - 8, py + ph + 11, pw + 16, 4);
    }
  });
  X.fasad = tex(jend(false)); X.fasadMalam = tex(jend(true));
  const tirai = malam => kanvas(256, 256, (g, w, h) => {
    const r = acak(31); g.fillStyle = malam ? '#000' : '#27404f'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { if (malam) { if (r() < .45) { g.fillStyle = r() < .6 ? '#ffdf9e' : '#d6ecff'; g.globalAlpha = r.antara(.4, .95); g.fillRect(x * 64 + 3, y * 64 + 3, 58, 50); g.globalAlpha = 1; } } else { const gr = g.createLinearGradient(0, y * 64, 0, y * 64 + 64), v = r.bulat(-14, 14); gr.addColorStop(0, `rgb(${150 + v},${196 + v},${214 + v})`); gr.addColorStop(1, `rgb(${74 + v},${122 + v},${148 + v})`); g.fillStyle = gr; g.fillRect(x * 64 + 2, y * 64 + 2, 60, 52); } }
  });
  X.tirai = tex(tirai(false)); X.tiraiMalam = tex(tirai(true));
  X.daun = tex(kanvas(128, 128, (g, w, h) => { g.fillStyle = '#c9cfc0'; g.fillRect(0, 0, w, h); const r = acak(14); for (let i = 0; i < 700; i++) { g.fillStyle = r.pilih(['#ffffff', '#aab49a', '#8f9b7e', '#e6ecd9']); g.globalAlpha = r.antara(.3, .8); g.beginPath(); g.ellipse(r() * w, r() * h, r.antara(2, 7), r.antara(1.5, 3), r() * 3, 0, 7); g.fill(); } g.globalAlpha = 1; }));
  // kain tokoh: 4x2 sel: polos, batik, belang, seragam / kemeja, jaket, kaos, putih
  X.kain = tex(kanvas(1024, 512, (g, w, h) => {
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); const S = 256, sel = (i, j, fn) => { g.save(); g.beginPath(); g.rect(i * S, j * S, S, S); g.clip(); g.translate(i * S, j * S); fn(); g.restore(); };
    sel(1, 0, () => { g.fillStyle = '#f0d9ac'; g.fillRect(0, 0, S, S); for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const cx = x * 32 + (y % 2) * 16, cy = y * 32 + 16; g.strokeStyle = '#7a4a22'; g.lineWidth = 3; g.beginPath(); g.ellipse(cx, cy, 11, 6, .78, 0, 7); g.stroke(); g.beginPath(); g.ellipse(cx, cy, 11, 6, -.78, 0, 7); g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(cx, cy, 3, 0, 7); g.fill(); g.fillStyle = '#5b3416'; g.beginPath(); g.arc(cx + 16, cy + 15, 3, 0, 7); g.fill(); } });
    sel(2, 0, () => { for (let y = 0; y < 10; y++) { g.fillStyle = y % 2 ? '#ffffff' : '#4a4a52'; g.fillRect(0, y * 25.6, S, 26); } });
    sel(3, 0, () => { g.fillStyle = '#fff'; g.fillRect(0, 0, S, S); g.fillStyle = '#c9c9c9'; g.fillRect(126, 0, 5, S); for (const x of [66, 150]) { g.fillStyle = '#d8d8d8'; g.fillRect(x, 70, 40, 44); g.fillStyle = '#a5a5a5'; g.fillRect(x, 70, 40, 9); } g.fillStyle = '#ffd25a'; g.fillRect(150, 56, 40, 9); g.fillStyle = '#444'; for (let i = 0; i < 6; i++) g.fillRect(126, 24 + i * 40, 5, 5); g.fillStyle = '#3a3a3a'; g.fillRect(0, 236, S, 20); });
    sel(0, 1, () => { g.fillStyle = '#d6d6d6'; g.fillRect(124, 0, 9, S); g.fillStyle = '#8b8b8b'; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(128, 26 + i * 40, 4, 0, 7); g.fill(); } g.fillStyle = '#e4e4e4'; g.fillRect(150, 66, 42, 46); g.fillStyle = '#c4c4c4'; g.fillRect(150, 66, 42, 6); g.fillStyle = '#3c3c42'; g.fillRect(0, 238, S, 18); });
    sel(1, 1, () => { g.fillStyle = '#e8e8e8'; g.fillRect(112, 0, 32, S); g.fillStyle = '#555'; g.fillRect(126, 0, 4, S); g.fillStyle = '#c2c2c2'; g.fillRect(0, 226, S, 30); g.strokeStyle = '#bdbdbd'; g.lineWidth = 5; g.beginPath(); g.moveTo(60, 150); g.lineTo(84, 200); g.moveTo(196, 150); g.lineTo(172, 200); g.stroke(); });
    sel(2, 1, () => { g.fillStyle = '#ececec'; g.fillRect(0, 230, S, 6); g.fillStyle = '#ffd166'; g.beginPath(); g.arc(128, 92, 26, 0, 7); g.fill(); g.fillStyle = '#e76f51'; g.fillRect(102, 92, 52, 10); g.fillStyle = '#3d5a80'; g.fillRect(108, 106, 40, 6); });
  }), { aniso: 2 });
  X.bulat = tex(kanvas(128, 128, (g, w) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.35, 'rgba(255,255,255,.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, w); }), { ulang: false });
  return X;
}

// ------------------------------------------------------------------ papan nama (atlas)
export class PapanNama {
  constructor(n) { this.w = 2048; this.k = 4; this.sh = 64; this.sw = this.w / this.k; this.h = Math.min(2048, Math.ceil((n + 8) / this.k) * this.sh); this.c = document.createElement('canvas'); this.c.width = this.w; this.c.height = this.h; this.g = this.c.getContext('2d'); this.g.fillStyle = '#444'; this.g.fillRect(0, 0, this.w, this.h); this.i = 0; this.ada = new Map(); }
  buat(teks, latar, tulis, gaya = 'polos') {
    const kunci = teks + latar + tulis; if (this.ada.has(kunci)) return this.ada.get(kunci);
    const i = this.i++, x = (i % this.k) * this.sw, y = Math.floor(i / this.k) * this.sh, g = this.g, W = this.sw, H = this.sh;
    g.save(); g.beginPath(); g.rect(x, y, W, H); g.clip(); g.fillStyle = latar; g.fillRect(x, y, W, H);
    if (gaya === 'bingkai') { g.strokeStyle = tulis; g.lineWidth = 3; g.strokeRect(x + 5, y + 5, W - 10, H - 10); }
    if (gaya === 'garis') { g.fillStyle = tulis; g.globalAlpha = .9; g.fillRect(x, y + H - 9, W, 4); g.fillRect(x, y + 5, W, 4); g.globalAlpha = 1; }
    let s = 40; const huruf = s => `800 ${s}px "Bricolage", "Trebuchet MS", sans-serif`; g.font = huruf(s); while (g.measureText(teks).width > W - 36 && s > 14) g.font = huruf(--s);
    g.fillStyle = tulis; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(teks, x + W / 2, y + H / 2 + 2); g.restore();
    const r = { rect: [(x + 1) / this.w, 1 - (y + H - 1) / this.h, (x + W - 1) / this.w, 1 - (y + 1) / this.h], rasio: Math.min(8, Math.max(2.6, (g.measureText(teks), W / H))) };
    this.ada.set(kunci, r); return r;
  }
  tekstur() { return tex(this.c, { ulang: false }); }
}

export function buatBahan(X, atlas, angin) {
  const L = (o) => new THREE.MeshLambertMaterial({ vertexColors: true, ...o });
  const goyang = (m, kuat) => {
    m.onBeforeCompile = s => { s.uniforms.uW = angin; s.vertexShader = 'uniform float uW;\n' + s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed=vec3(position);\n#ifdef USE_INSTANCING\nvec3 gw=vec3(instanceMatrix[3]);\n#else\nvec3 gw=position;\n#endif\nfloat gk=max(0.,position.y-.6)*${kuat.toFixed(3)};transformed.x+=sin(uW*1.5+gw.x*.35+gw.z*.2+position.y*.5)*gk;transformed.z+=cos(uW*1.2+gw.z*.3+position.x*.6)*gk*.7;`); if (m.side === THREE.DoubleSide) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0')); };
    m.customProgramCacheKey = () => 'g' + kuat + m.side; return m;
  };
  const B = {
    cat: L({}), dinding: L({ map: X.dinding }), bata: L({ map: X.bata }), genteng: L({ map: X.genteng }), kayu: L({ map: X.papan }), seng: L({ map: X.seng }),
    besi: new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 70, specular: 0x777777 }),
    kaca: new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 120, specular: 0x9fb8c4 }),
    kacaMalam: new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 120, specular: 0x9fb8c4, emissive: 0xffc46b, emissiveIntensity: 0 }),
    fasad: L({ map: X.fasad, emissiveMap: X.fasadMalam, emissive: 0xffffff, emissiveIntensity: 0 }),
    tirai: new THREE.MeshPhongMaterial({ vertexColors: true, map: X.tirai, emissiveMap: X.tiraiMalam, emissive: 0xffffff, emissiveIntensity: 0, shininess: 90, specular: 0x88a4b4 }),
    lampu: new THREE.MeshBasicMaterial({ vertexColors: true }),
    cahaya: new THREE.MeshBasicMaterial({ vertexColors: true, map: X.bulat, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0 }),
    tanda: L({ map: atlas, emissiveMap: atlas, emissive: 0xffffff, emissiveIntensity: .12 }),
    daun: goyang(L({ map: X.daun }), .022), pelepah: goyang(L({ map: X.daun, side: THREE.DoubleSide }), .03), padi: goyang(L({ side: THREE.DoubleSide }), .12),
    rumput: L({ map: X.rumput }), aspal: L({ map: X.aspal }), trotoar: L({ map: X.trotoar }), tanah: L({ map: X.tanah }), lumpur: L({ map: X.lumpur }), papan: L({ map: X.papan }), gang: L({ map: X.trotoar }),
    airTenang: new THREE.MeshPhongMaterial({ color: 0x5f9db0, shininess: 160, specular: 0xffffff, transparent: true, opacity: .82 }),
  };
  return B;
}
export const samaMalam = (B, m) => {      // m 0..1 : seberapa malam
  B.kacaMalam.emissiveIntensity = m * .95; B.fasad.emissiveIntensity = m * .95; B.tirai.emissiveIntensity = m * .9; B.cahaya.opacity = m * .5; B.tanda.emissiveIntensity = .1 + m * .75;
  B.lampu.color.setScalar(clamp(.75 + m * .9, 0, 1.7));
};
