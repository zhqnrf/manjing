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

// peta normal dari terang-gelap gambar (menyambung di tepi)
function timbul(t, kuat = 2, aniso = 4) {
  const c = t.image, w = c.width, h = c.height, d = c.getContext('2d').getImageData(0, 0, w, h).data, L = new Float32Array(w * h), o = document.createElement('canvas'); o.width = w; o.height = h;
  for (let i = 0; i < w * h; i++) L[i] = (d[i * 4] * .35 + d[i * 4 + 1] * .5 + d[i * 4 + 2] * .15) / 255;
  const g = o.getContext('2d'), I = g.createImageData(w, h), q = I.data;
  for (let y = 0; y < h; y++) { const a = ((y + h - 1) % h) * w, b = ((y + 1) % h) * w, e = y * w; for (let x = 0; x < w; x++) { const l = (x + w - 1) % w, r = (x + 1) % w; const nx = (L[e + l] - L[e + r]) * kuat, ny = (L[b + x] - L[a + x]) * kuat, k = 127.5 / Math.sqrt(nx * nx + ny * ny + 1), i = (e + x) * 4; q[i] = nx * k + 127.5; q[i + 1] = ny * k + 127.5; q[i + 2] = k + 127.5; q[i + 3] = 255; } }
  g.putImageData(I, 0, 0); return tex(o, { linear: true, aniso });
}

export function buatTekstur() {
  const X = {};
  X.rumput = tex(kanvas(512, 512, (g, w, h) => {
    g.fillStyle = '#e4e6d8'; g.fillRect(0, 0, w, h); noda(g, w, h, 60, ['190,205,150', '235,235,205', '175,190,140'], .35, [30, 90]);
    const r = acak(3);
    for (let i = 0; i < 9000; i++) { const x = r() * w, y = r() * h, l = r.antara(3, 9), k = r.antara(-3, 3); g.strokeStyle = r.pilih(['#f7f8e6', '#b9c49c', '#cfd8b2', '#a3b185', '#ffffff']); g.globalAlpha = r.antara(.25, .7); g.lineWidth = r.antara(.7, 1.6); g.beginPath(); g.moveTo(x, y); g.lineTo(x + k, y - l); g.stroke(); }
    g.globalAlpha = 1;
  }));
  X.aspal = tex(kanvas(1024, 1024, (g, w, h) => {
    g.fillStyle = '#5b5e63'; g.fillRect(0, 0, w, h); noda(g, w, h, 60, ['72,74,79', '104,106,110', '64,66,70'], .32, [60, 220]);
    bintik(g, w, h, 60000, ['#85878b', '#424448', '#6a6c71', '#9b9c9f', '#35373a'], [.25, .75], acak(5), [1, 3]);
    const r = acak(8); g.lineCap = 'round';
    for (let i = 0; i < 4; i++) { const x = r.antara(80, 760), y = r.antara(80, 760), W = r.antara(90, 210), H = r.antara(70, 150); g.globalAlpha = .4; g.fillStyle = '#404247'; g.fillRect(x, y, W, H); g.globalAlpha = .7; g.strokeStyle = '#2b2d30'; g.lineWidth = 3; g.strokeRect(x, y, W, H); }
    for (let i = 0; i < 9; i++) { let x = r() * w, y = r() * h, a = r() * 6.28; g.strokeStyle = '#26282b'; g.globalAlpha = .75; for (let k = 0; k < 26; k++) { const X2 = x + Math.cos(a) * r.antara(6, 16), Y2 = y + Math.sin(a) * r.antara(6, 16); g.lineWidth = r.antara(1, 2.6); g.beginPath(); g.moveTo(x, y); g.lineTo(X2, Y2); g.stroke(); if (r() < .16) { g.beginPath(); g.moveTo(X2, Y2); g.lineTo(X2 + r.antara(-26, 26), Y2 + r.antara(-26, 26)); g.stroke(); } x = X2; y = Y2; a += r.antara(-.6, .6); } }
    g.globalAlpha = 1; noda(g, w, h, 5, ['30,30,34'], .4, [16, 44]);
  }));
  X.trotoar = tex(kanvas(512, 512, (g, w, h) => {
    g.fillStyle = '#7f796f'; g.fillRect(0, 0, w, h); const r = acak(4), n = 8, s = w / n, W3 = [[196, 188, 176], [184, 174, 160], [202, 196, 186], [178, 150, 130]];
    for (let y = 0; y < n * 2; y++) for (let x = -1; x < n; x++) { const c = r.pilih(W3), v = r.bulat(-9, 9), X0 = x * s + (y % 2) * s / 2 + 2, Y0 = y * s / 2 + 2; g.fillStyle = `rgb(${c[0] + v},${c[1] + v},${c[2] + v})`; g.beginPath(); g.roundRect(X0, Y0, s - 4, s / 2 - 4, 4); g.fill(); g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(X0 + 3, Y0 + 1, s - 10, 2); g.fillStyle = 'rgba(0,0,0,.16)'; g.fillRect(X0 + 3, Y0 + s / 2 - 7, s - 10, 2); if (X0 + s > w) { g.fillStyle = `rgb(${c[0]},${c[1]},${c[2]})`; } }
    bintik(g, w, h, 9000, ['#8f897e', '#d8d2c6', '#6f6a60'], [.12, .42]); noda(g, w, h, 12, ['70,64,54'], .16, [20, 80]); noda(g, w, h, 6, ['84,104,60'], .16, [10, 40]);
  }));
  X.tanah = tex(kanvas(512, 512, (g, w, h) => {
    g.fillStyle = '#b08a5e'; g.fillRect(0, 0, w, h); noda(g, w, h, 70, ['150,112,72', '200,164,116', '136,100,64'], .38, [20, 90]);
    bintik(g, w, h, 16000, ['#8a6742', '#cba675', '#7a5a3a', '#c0a884'], [.2, .55], acak(6), [1, 2.4]);
    const r = acak(12); for (let i = 0; i < 260; i++) { const x = r() * w, y = r() * h, a = r.antara(1.2, 3.6), b = a * r.antara(.6, .9), q = r() * 3; g.fillStyle = 'rgba(70,48,28,.55)'; g.beginPath(); g.ellipse(x + 1, y + 1.4, a, b, q, 0, 7); g.fill(); g.fillStyle = r.pilih(['#a89a86', '#bfb29d', '#94866f', '#c9b999']); g.beginPath(); g.ellipse(x, y, a, b, q, 0, 7); g.fill(); }
  }));
  X.lumpur = tex(kanvas(256, 256, (g, w, h) => { g.fillStyle = '#7b6344'; g.fillRect(0, 0, w, h); noda(g, w, h, 40, ['92,74,50', '130,108,74', '104,120,104'], .5, [14, 60]); bintik(g, w, h, 1500, ['#5c4930', '#9a7f58'], [.2, .5]); }));
  X.papan = tex(kanvas(256, 256, (g, w, h) => {
    const r = acak(7), n = 8, s = h / n;
    for (let i = 0; i < n; i++) { const v = r.bulat(-16, 16); g.fillStyle = `rgb(${205 + v},${198 + v},${188 + v})`; g.fillRect(0, i * s, w, s); g.fillStyle = 'rgba(40,28,18,.65)'; g.fillRect(0, i * s, w, 2); g.strokeStyle = 'rgba(90,68,46,.28)'; g.lineWidth = 1; for (let k = 0; k < 7; k++) { const y = i * s + r.antara(4, s - 2); g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * .3, y + r.antara(-3, 3), w * .6, y + r.antara(-3, 3), w, y); g.stroke(); } const j = r() * w; g.fillStyle = 'rgba(40,28,18,.5)'; g.fillRect(j, i * s, 2, s); }
  }));
  X.dinding = tex(kanvas(512, 512, (g, w, h) => {
    g.fillStyle = '#f0eee9'; g.fillRect(0, 0, w, h); noda(g, w, h, 40, ['255,255,255', '226,221,212'], .28, [40, 150]); const r = acak(17); g.lineCap = 'round';
    for (let i = 0; i < 520; i++) { const x = r() * w, y = r() * h, a = r() * 6.28, L = r.antara(14, 60), b = r.antara(-14, 14); g.strokeStyle = r() < .5 ? '#ffffff' : '#dcd7cd'; g.globalAlpha = r.antara(.12, .38); g.lineWidth = r.antara(1.5, 6); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * L / 2 + b, y + Math.sin(a) * L / 2 - b, x + Math.cos(a) * L, y + Math.sin(a) * L); g.stroke(); }
    g.globalAlpha = 1; bintik(g, w, h, 14000, ['#d9d4ca', '#ffffff', '#cbc5b9'], [.12, .4], acak(6), [1, 2]);
    for (let i = 0; i < 3; i++) { let x = r() * w, y = r() * h; g.strokeStyle = '#a59f93'; g.globalAlpha = .45; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 14; k++) { x += r.antara(-9, 9); y += r.antara(4, 13); g.lineTo(x, y); } g.stroke(); } g.globalAlpha = 1;
  }));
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
  const helaiDaun = (g, x, y, a, L, b, c, c2) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = c; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(L * .45, -b, L, 0); g.quadraticCurveTo(L * .45, b, 0, 0); g.fill(); g.strokeStyle = c2; g.lineWidth = Math.max(1, b * .16); g.beginPath(); g.moveTo(L * .05, 0); g.lineTo(L * .92, 0); g.stroke(); g.restore(); };
  const alasDaun = (g, r) => { g.save(); g.beginPath(); g.rect(0, 0, 256, 256); g.clip(); g.fillStyle = '#79836a'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 620; i++) helaiDaun(g, r() * 256, r() * 256, r() * 6.28, r.antara(18, 34), r.antara(6, 11), r.pilih(['#c3cbb2', '#dfe6cf', '#a5af90', '#eef3e0', '#939d7e']), 'rgba(80,92,64,.5)'); g.restore(); g.save(); g.beginPath(); g.rect(0, 256, 256, 256); g.clip(); g.fillStyle = '#cfc7bc'; g.fillRect(0, 256, 256, 256); for (let i = 0; i < 260; i++) { const x = r() * 256, y = 256 + r() * 256; g.strokeStyle = r.pilih(['#7d7468', '#f2ece2', '#9b9184', '#5f574c']); g.globalAlpha = r.antara(.3, .8); g.lineWidth = r.antara(1, 4.5); g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + r.antara(-7, 7), y + 14, x + r.antara(-7, 7), y + 32, x + r.antara(-5, 5), y + r.antara(36, 70)); g.stroke(); } g.globalAlpha = 1; g.restore(); };
  X.daun = tex(kanvas(512, 512, (g, w, h) => {
    const r = acak(14); g.fillStyle = 'rgba(150,164,126,.02)'; g.fillRect(0, 0, w, h); alasDaun(g, r); g.save(); g.beginPath(); g.rect(258, 0, 254, 512); g.clip(); g.translate(384, 256); g.scale(.5, 1);
    for (let k = 0; k < 9; k++) { const a = k * .7 + r() * .3, R = r.antara(120, 185); g.strokeStyle = '#7e7a5c'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * R, Math.sin(a) * R); g.stroke(); }
    for (let i = 0; i < 150; i++) { const a = r() * 6.28, q = Math.sqrt(r()) * 188, x = Math.cos(a) * q, y = Math.sin(a) * q; helaiDaun(g, x, y, a + r.antara(-1, 1), r.antara(42, 64), r.antara(13, 19), r.pilih(['#c6cfb2', '#e2ead0', '#a9b592', '#f4f8e6', '#98a481']), 'rgba(92,104,72,.65)'); } g.restore();
  }), { aniso: 2 });
  X.pelepah = tex(kanvas(512, 512, (g, w, h) => {      // kanan: pelepah kelapa, anak daun menyirip
    const r = acak(24); g.fillStyle = 'rgba(150,164,110,.02)'; g.fillRect(0, 0, w, h); alasDaun(g, r); g.save(); g.beginPath(); g.rect(258, 0, 254, 512); g.clip(); g.lineCap = 'round';
    for (let i = 0; i < 30; i++) for (const s of [-1, 1]) { const x = 252 + i * 8.8; g.strokeStyle = r.pilih(['#dbe4bd', '#b9c598', '#f0f5d6', '#a4b083']); g.lineWidth = r.antara(4.6, 6.2); g.beginPath(); g.moveTo(x, 256); g.quadraticCurveTo(x + 10, 256 + s * 120, x + 26 + r() * 8, 256 + s * r.antara(200, 246)); g.stroke(); } g.fillStyle = '#e9e2b4'; g.fillRect(258, 249, 254, 14); g.restore();
  }), { aniso: 2 });
  // kaca jendela rumah: 4 ragam (gorden dibuka, gorden tipis, kerai, setengah tertutup) dan versi lampu menyala
  const kaca4 = malam => kanvas(1024, 256, (g, w, h) => { const r = acak(51); for (let i = 0; i < 4; i++) { g.save(); g.beginPath(); g.rect(i * 256, 0, 256, 256); g.clip(); g.translate(i * 256, 0); let gr = g.createLinearGradient(0, 0, 0, 256); if (malam) { gr.addColorStop(0, '#ffd890'); gr.addColorStop(.6, '#f2b45e'); gr.addColorStop(1, '#a8702f'); } else { gr.addColorStop(0, '#5d7f90'); gr.addColorStop(.45, '#2c444f'); gr.addColorStop(1, '#182830'); } g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    g.fillStyle = malam ? 'rgba(120,70,24,.55)' : 'rgba(10,18,22,.5)'; g.fillRect(150, 150, 70, 106); g.fillRect(40, 176, 78, 80); g.beginPath(); g.arc(185, 138, 26, 0, 7); g.fill();
    const kain = (x0, x1, c1, c2, c3) => { const n = Math.round((x1 - x0) / 13); for (let k = 0; k < n; k++) { const a = x0 + (x1 - x0) * k / n, b = (x1 - x0) / n + 1, q = g.createLinearGradient(a, 0, a + b, 0); q.addColorStop(0, c1); q.addColorStop(.5, c2); q.addColorStop(1, c3); g.fillStyle = q; g.fillRect(a, 0, b, 256); } }; const W = malam ? [['#d99a4a', '#ffdf9c', '#c07f35'], ['#e0a860', '#ffeab8', '#cf9348']] : [['#9b8a72', '#e8dcc4', '#857560'], ['#b3aea2', '#f4f0e6', '#a19b8d']];
    if (i === 0) { kain(0, 62, ...W[0]); kain(194, 256, ...W[0]); } if (i === 1) { g.globalAlpha = .82; kain(0, 256, ...W[1]); g.globalAlpha = 1; } if (i === 2) for (let y = 0; y < 170; y += 14) { g.fillStyle = malam ? '#ffdca0' : '#d9d4c6'; g.fillRect(0, y, 256, 10); g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(0, y + 10, 256, 4); } if (i === 3) { kain(0, 128, ...W[0]); g.fillStyle = malam ? '#ffe2a6' : '#d8cbb0'; g.fillRect(0, 0, 256, 26); }
    if (!malam) { g.fillStyle = 'rgba(210,236,248,.17)'; for (const [a, b] of [[30, 58], [104, 22]]) { g.beginPath(); g.moveTo(a + 90, 0); g.lineTo(a + b + 90, 0); g.lineTo(a + b - 30, 256); g.lineTo(a - 30, 256); g.fill(); } } g.restore(); } });
  X.jendela = tex(kaca4(false)); X.jendelaMalam = tex(kaca4(true));
  // bayangan sentuh: pinggir (gradien) dan bulat
  X.teduh = tex(kanvas(8, 64, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(.35, 'rgba(0,0,0,.42)'); gr.addColorStop(.7, 'rgba(0,0,0,.12)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }), { ulang: false });
  // kain tokoh: 4x2 sel: polos, batik, belang, seragam / kemeja, jaket, kaos, putih
  X.kain = tex(kanvas(1024, 1024, (g, w, h) => {
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); const S = 256, sel = (i, j, fn) => { g.save(); g.beginPath(); g.rect(i * S, j * S, S, S); g.clip(); g.translate(i * S, j * S); fn(); g.restore(); };
    const lipatan = (n, a, b, gl, tg) => { const r = acak(n); g.lineCap = 'round'; for (let i = 0; i < a; i++) { const x = r() * S, y = r() * S, L = r.antara(30, 110), d = (tg ? Math.PI / 2 : r() * 6.28) + r.antara(-.3, .3); for (const [o, c] of [[0, `rgba(0,0,0,${b})`], [4, `rgba(255,255,255,${gl})`]]) { g.strokeStyle = c; g.lineWidth = r.antara(3, 8); g.beginPath(); g.moveTo(x + o, y); g.quadraticCurveTo(x + o + Math.cos(d) * L / 2 + 10, y + Math.sin(d) * L / 2, x + o + Math.cos(d) * L, y + Math.sin(d) * L); g.stroke(); } } }, tenun = (a) => { g.globalAlpha = a; for (let i = 0; i < S; i += 3) { g.fillStyle = i % 2 ? '#fff' : '#9a9a9a'; g.fillRect(i, 0, 1, S); g.fillRect(0, i, S, 1); } g.globalAlpha = 1; };
    sel(1, 0, () => { g.fillStyle = '#f0d9ac'; g.fillRect(0, 0, S, S); for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const cx = x * 32 + (y % 2) * 16, cy = y * 32 + 16; g.strokeStyle = '#7a4a22'; g.lineWidth = 3; g.beginPath(); g.ellipse(cx, cy, 11, 6, .78, 0, 7); g.stroke(); g.beginPath(); g.ellipse(cx, cy, 11, 6, -.78, 0, 7); g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(cx, cy, 3, 0, 7); g.fill(); g.fillStyle = '#5b3416'; g.beginPath(); g.arc(cx + 16, cy + 15, 3, 0, 7); g.fill(); } });
    sel(2, 0, () => { for (let y = 0; y < 10; y++) { g.fillStyle = y % 2 ? '#ffffff' : '#4a4a52'; g.fillRect(0, y * 25.6, S, 26); } });
    sel(3, 0, () => { g.fillStyle = '#fff'; g.fillRect(0, 0, S, S); lipatan(34, 18, .05, .3, false); g.fillStyle = '#c9c9c9'; g.fillRect(126, 0, 5, S); for (const x of [66, 150]) { g.fillStyle = '#d8d8d8'; g.fillRect(x, 70, 40, 44); g.fillStyle = '#a5a5a5'; g.fillRect(x, 70, 40, 9); } g.fillStyle = '#ffd25a'; g.fillRect(150, 56, 40, 9); g.fillStyle = '#444'; for (let i = 0; i < 6; i++) g.fillRect(126, 24 + i * 40, 5, 5); g.fillStyle = '#3a3a3a'; g.fillRect(0, 236, S, 20); });
    sel(0, 1, () => { lipatan(33, 20, .05, .3, false); g.fillStyle = '#d6d6d6'; g.fillRect(124, 0, 9, S); g.fillStyle = '#8b8b8b'; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(128, 26 + i * 40, 4, 0, 7); g.fill(); } g.fillStyle = '#e4e4e4'; g.fillRect(150, 66, 42, 46); g.fillStyle = '#c4c4c4'; g.fillRect(150, 66, 42, 6); g.fillStyle = '#3c3c42'; g.fillRect(0, 238, S, 18); });
    sel(1, 1, () => { lipatan(35, 18, .07, .3, false); g.fillStyle = '#e8e8e8'; g.fillRect(112, 0, 32, S); g.fillStyle = '#555'; g.fillRect(126, 0, 4, S); g.fillStyle = '#c2c2c2'; g.fillRect(0, 226, S, 30); g.strokeStyle = '#bdbdbd'; g.lineWidth = 5; g.beginPath(); g.moveTo(60, 150); g.lineTo(84, 200); g.moveTo(196, 150); g.lineTo(172, 200); g.stroke(); });
    sel(3, 1, () => { g.fillStyle = '#f1f1f1'; g.fillRect(0, 0, S, S); lipatan(3, 16, .055, .3, true); });
    sel(0, 2, () => { g.fillStyle = '#b9b9b9'; g.fillRect(0, 0, S, S); const r = acak(6); for (let i = 0; i < 520; i++) { const x = r() * S, b = r.antara(-16, 16); g.strokeStyle = r.pilih(['#ffffff', '#5a5a5a', '#e6e6e6', '#7c7c7c', '#3c3c3c']); g.globalAlpha = r.antara(.25, .75); g.lineWidth = r.antara(1, 3); g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + b, S * .3, x - b, S * .7, x + b * .5, S); g.stroke(); } g.globalAlpha = 1; });
    sel(1, 2, () => { g.fillStyle = '#e6e6e6'; g.fillRect(0, 0, S, S); lipatan(8, 14, .07, .22, false); g.globalAlpha = .16; g.strokeStyle = '#404040'; g.lineWidth = 1; for (let i = -S; i < S; i += 4) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + S, S); g.stroke(); } g.globalAlpha = .8; for (const x of [64, 192]) { g.fillStyle = '#8d8d8d'; g.fillRect(x - 1, 0, 3, S); g.setLineDash([5, 4]); g.strokeStyle = '#ffffff'; g.beginPath(); g.moveTo(x + 5, 0); g.lineTo(x + 5, S); g.stroke(); g.setLineDash([]); } g.globalAlpha = 1; });
    sel(2, 2, () => { g.fillStyle = '#f2f2f2'; g.fillRect(0, 0, S, S); lipatan(12, 12, .05, .2, true); g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(0, 240, S, 3); });
    sel(3, 2, () => { g.fillStyle = '#f4f4f4'; g.fillRect(0, 0, S, S); lipatan(21, 22, .06, .3, false); });
    sel(2, 1, () => { lipatan(36, 18, .05, .3, false); g.fillStyle = '#ececec'; g.fillRect(0, 230, S, 6); g.fillStyle = '#ffd166'; g.beginPath(); g.arc(128, 92, 26, 0, 7); g.fill(); g.fillStyle = '#e76f51'; g.fillRect(102, 92, 52, 10); g.fillStyle = '#3d5a80'; g.fillRect(108, 106, 40, 6); });
  }), { aniso: 4 });
  for (const [k, q] of [['aspal', 3.2], ['trotoar', 3], ['tanah', 2.4], ['papan', 2.6], ['dinding', 4.5], ['bata', 2.6], ['genteng', 2.2], ['seng', 2], ['daun', 2], ['kain', 2.2], ['lumpur', 2]]) X[k + 'N'] = timbul(X[k], q);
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
  const L = (o) => new THREE.MeshLambertMaterial({ vertexColors: true, ...o }), N = (k, n = 1, o) => L({ map: X[k], normalMap: X[k + 'N'], normalScale: new THREE.Vector2(n, n), ...o }), daunan = k => ({ map: X[k], alphaTest: .42, side: THREE.DoubleSide });
  const goyang = (m, kuat) => {
    m.onBeforeCompile = s => { s.uniforms.uW = angin; s.vertexShader = 'uniform float uW;\n' + s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed=vec3(position);\n#ifdef USE_INSTANCING\nvec3 gw=vec3(instanceMatrix[3]);\n#else\nvec3 gw=position;\n#endif\nfloat gk=max(0.,position.y-.6)*${kuat.toFixed(3)};transformed.x+=sin(uW*1.5+gw.x*.35+gw.z*.2+position.y*.5)*gk;transformed.z+=cos(uW*1.2+gw.z*.3+position.x*.6)*gk*.7;`); if (m.side === THREE.DoubleSide) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0')); };
    m.customProgramCacheKey = () => 'g' + kuat + m.side; return m;
  };
  const B = {
    cat: L({}), dinding: N('dinding', .8), bata: N('bata'), genteng: N('genteng', 1.2), kayu: N('papan', .9), seng: N('seng'),
    besi: new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 80, specular: 0x8a8a8a }),
    kacaJendela: new THREE.MeshPhongMaterial({ vertexColors: true, map: X.jendela, emissiveMap: X.jendelaMalam, emissive: 0xffffff, emissiveIntensity: 0, shininess: 120, specular: 0x9fb8c4 }), kacaSiang: new THREE.MeshPhongMaterial({ vertexColors: true, map: X.jendela, shininess: 120, specular: 0x9fb8c4 }),
    teduh: new THREE.MeshBasicMaterial({ map: X.teduh, transparent: true, depthWrite: false, opacity: .5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), noda: new THREE.MeshBasicMaterial({ color: 0, map: X.bulat, transparent: true, depthWrite: false, opacity: .62, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
    kaca: new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 120, specular: 0x9fb8c4 }),
    kacaMalam: new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 120, specular: 0x9fb8c4, emissive: 0xffc46b, emissiveIntensity: 0 }),
    fasad: L({ map: X.fasad, emissiveMap: X.fasadMalam, emissive: 0xffffff, emissiveIntensity: 0 }),
    tirai: new THREE.MeshPhongMaterial({ vertexColors: true, map: X.tirai, emissiveMap: X.tiraiMalam, emissive: 0xffffff, emissiveIntensity: 0, shininess: 90, specular: 0x88a4b4 }),
    lampu: new THREE.MeshBasicMaterial({ vertexColors: true }),
    cahaya: new THREE.MeshBasicMaterial({ vertexColors: true, map: X.bulat, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0 }),
    tanda: L({ map: atlas, emissiveMap: atlas, emissive: 0xffffff, emissiveIntensity: .12 }),
    daun: goyang(L(daunan('daun')), .022), pelepah: goyang(L(daunan('pelepah')), .03), padi: goyang(L({ side: THREE.DoubleSide }), .12),
    rumput: L({ map: X.rumput }), aspal: N('aspal', .9), trotoar: N('trotoar', .9), tanah: N('tanah', 1), lumpur: N('lumpur'), papan: N('papan'), gang: N('trotoar', .9),
    airTenang: new THREE.MeshPhongMaterial({ color: 0x5f9db0, shininess: 160, specular: 0xffffff, transparent: true, opacity: .82 }),
  };
  return B;
}
export const samaMalam = (B, m) => {      // m 0..1 : seberapa malam
  B.kacaMalam.emissiveIntensity = m * .95; B.kacaJendela.emissiveIntensity = m * 1.05; B.fasad.emissiveIntensity = m * .95; B.tirai.emissiveIntensity = m * .9; B.cahaya.opacity = m * .5; B.tanda.emissiveIntensity = .1 + m * .75;
  B.lampu.color.setScalar(clamp(.75 + m * .9, 0, 1.7));
};
