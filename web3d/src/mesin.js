// Mesin: panggung three.js, petak dunia (hidup/mati menurut jarak), kamera, kualitas otomatis.
import * as THREE from 'three';
import { D, T, MW, MH, clamp, lerp, redam, redamSudut } from './alat.js';
import { buatTekstur, buatBahan, PapanNama, samaMalam } from './tekstur.js';
import { siapkanMedan, bangunMedan, buatLaut, Langit, tinggiTanah } from './medan.js';
import { bentukTanaman, letakTanaman, tanamDiPetak, RumputDekat } from './tanaman.js';
import { bangunSemua } from './bangunan.js';
import { siapkanOrang } from './orang.js';

export const PET = 20;
const KUAL = [{ pr: 1, jauh: 105, rumput: 0 }, { pr: 1.35, jauh: 165, rumput: 500 }, { pr: 2, jauh: 250, rumput: 1000 }];
const jeda = () => new Promise(r => setTimeout(r, 0));

export class Mesin {
  constructor(kanvas, q) {
    const R = this.R = new THREE.WebGLRenderer({ canvas: kanvas, antialias: true, powerPreference: 'high-performance' });
    R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.0; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
    this.S = new THREE.Scene(); this.C = new THREE.PerspectiveCamera(50, 1, .2, 1000);
    this.kam = { yaw: 0, pitch: .42, jarak: 8.5, jr: 8.5, sasaran: new THREE.Vector3(), tahan: 0 }; this.sinema = null; this.jam = 0; this.jamTuju = 0; this.angin = { value: 0 };
    this.q = q; this.petak = new Map(); this.bingkai = 0; this.waktuBingkai = 16; this.otomatis = true; this.sabar = 0;
    this.L = new THREE.Vector3(); addEventListener('resize', () => this.ukur());
  }
  grupDari = (cx, cy) => {
    const k = cx + ',' + cy; let g = this.petak.get(k); if (g || cx < 0 || cy < 0 || cx * PET >= MW || cy * PET >= MH) return g || this.petak.get('0,0');
    g = new THREE.Group(); g.userData = { x0: cx * PET * T, z0: cy * PET * T, x1: (cx + 1) * PET * T, z1: (cy + 1) * PET * T }; g.userData.pulau = this.pulauDi((cx + .5) * PET, (cy + .5) * PET); g.matrixAutoUpdate = false; this.petak.set(k, g); this.S.add(g); return g;
  };
  pulauDi(x, y) {                            // pulau mana (dunia dipadatkan, pulau lain disembunyikan agar terasa jauh)
    let b = null, d = 1e9; for (const k in D.daerah) { const r = D.daerah[k], q = Math.hypot(Math.max(r[0] - x, 0, x - r[0] - r[2]), Math.max(r[1] - y, 0, y - r[1] - r[3])); if (q < d) { d = q; b = k; } } return ['jakarta', 'bandung', 'surabaya'].includes(b) ? 'jawa' : ['balikpapan', 'samarinda'].includes(b) ? 'borneo' : b;
  }
  async bangun(lapor0) {
    this.catat = []; const lapor = (k, s) => { this.catat.push([s, Math.round(performance.now())]); lapor0(k, s); };
    lapor(.05, 'Mengaspal jalan'); await jeda(); const X = this.X = buatTekstur(); siapkanMedan(); this.bahanOrang = siapkanOrang(X);
    this.papan = new PapanNama(130); this.langit = new Langit(this.S, this.q); const B = this.B = buatBahan(X, this.papan.tekstur(), this.angin);
    B.kayu.color.setScalar(1.55); B.genteng.color.setRGB(1.35, 1.45, 1.4); B.bata.color.setScalar(1.35);
    this.ling = new THREE.WebGLCubeRenderTarget(96, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.kamLing = new THREE.CubeCamera(1, 2000, this.ling); this.SL = new THREE.Scene(); this.SL.add(new THREE.Mesh(this.langit.kubah.geometry, this.langit.kubah.material)); this.SL.children[0].frustumCulled = false;
    for (const [k, r] of [['besi', .09], ['kaca', .34], ['kacaMalam', .3], ['kacaJendela', .16], ['kacaSiang', .16], ['tirai', .3], ['airTenang', .35]]) { B[k].envMap = this.ling.texture; B[k].combine = THREE.MixOperation; B[k].reflectivity = r; } this.bertimbul = Object.values(B).concat(this.bahanOrang).filter(m => m.normalMap).map(m => [m, m.normalMap]);
    lapor(.18, 'Menata sawah dan pantai'); await jeda(); this.grupDari(0, 0);
    const grup = []; for (let y = 0; y * PET < MH; y++) for (let x = 0; x * PET < MW; x++) grup.push([x, y, this.grupDari(x, y)]);
    bangunMedan(grup, B, PET); this.S.add(buatLaut(this.langit.U));
    lapor(.45, 'Membangun kampung dan kota'); await jeda(); const H = this.hasil = bangunSemua(this.papan, this.grupDari, B, PET); const at = B.tanda.map; if (at) at.needsUpdate = true;
    this.atap = new Float32Array(MW * MH); for (const [b, h] of H.tinggi) if (h > 1) for (let y = b.y; y < b.y + b.h; y++) for (let x = b.x; x < b.x + b.w; x++) this.atap[y * MW + x] = h;
    lapor(.72, 'Menanam pohon'); await jeda(); const G = this.G = bentukTanaman(); tanamDiPetak(letakTanaman(H.titipan), G, B, PET, this.grupDari);
    this.rumput = new RumputDekat(G, B, 1000, 24); this.S.add(this.rumput.im);
    this.sorot = [0, 1].map(() => { const p = new THREE.PointLight('#ffc27a', 0, 17, 1.6); this.S.add(p); return p; });
    this.setKualitas(this.q); this.ukur(); this.langit.atur(this.jam); samaMalam(B, this.langit.malam); this.pantulkan();
    lapor(.9, 'Memanggil warga'); await jeda();
  }
  pantulkan() { if (this.ling) { this.kamLing.update(this.R, this.SL); this.jamLing = this.jam; } }
  setKualitas(q) {
    for (const [m, n] of this.bertimbul) { const v = q > 0 ? n : null; if (m.normalMap !== v) { m.normalMap = v; m.needsUpdate = true; } }
    this.q = q; const k = KUAL[q], f = this.S.fog; this.R.setPixelRatio(Math.min(devicePixelRatio || 1, k.pr)); f.near = k.jauh * .42; f.far = k.jauh; this.jauh = k.jauh; this.langit.setBayang(q); this.rumput.im.visible = k.rumput > 0; this.rumput.n = k.rumput; this.rumput.px = 1e9;
    this.C.far = 1000; this.ukur(); this.R.shadowMap.needsUpdate = true;
  }
  ukur() { const w = innerWidth, h = innerHeight; this.R.setSize(w, h, false); this.C.aspect = w / h; this.C.fov = w < h ? 64 : 50; this.C.updateProjectionMatrix(); }
  arahKamera() { return this.kam.yaw; }
  halangan(t, x, y, z, jr) {                // jarak kamera terpotong gedung?
    const n = Math.ceil(jr / .5); for (let i = 2; i <= n; i++) { const k = i / n * jr, X = t.x + x * k, Y = t.y + y * k, Z = t.z + z * k, a = Math.floor(X / T), b = Math.floor(Z / T); const h = a >= 0 && b >= 0 && a < MW && b < MH ? this.atap[b * MW + a] : 0; if (Y < h + .2 || Y < tinggiTanah(X, Z) + .25) return Math.max(1.3, k - .6); } return jr;
  }
  perbarui(dt, p) {                          // p = posisi pemain
    this.angin.value += dt; const k = this.kam;
    if (Math.abs(this.jam - this.jamTuju) > .002) { this.jam = redam(this.jam, this.jamTuju, 1.1, dt); if (Math.abs(this.jam - this.jamTuju) <= .002) { this.jam = this.jamTuju = this.jamTuju % 4; } this.langit.atur(this.jam); samaMalam(this.B, this.langit.malam); if (Math.abs(this.jam - this.jamLing) > .12 || this.jam === this.jamTuju) this.pantulkan(); }
    if (this.sinema) { const s = this.sinema; if (s.potong) { this.C.position.copy(s.dari); this.L.copy(s.ke); s.potong = false; } if (s.keras) { this.C.position.copy(s.dari); this.L.copy(s.ke); this.C.lookAt(this.L); } else { s.t = (s.t || 0) + dt; const gx = Math.sin(s.t * .25) * .12; this.C.position.x = redam(this.C.position.x, s.dari.x + gx, 3.2, dt); this.C.position.y = redam(this.C.position.y, s.dari.y, 3.2, dt); this.C.position.z = redam(this.C.position.z, s.dari.z, 3.2, dt); this.L.lerp(s.ke, 1 - Math.exp(-4 * dt)); this.C.lookAt(this.L); } }
    else {
      k.sasaran.x = redam(k.sasaran.x, p.x, 14, dt); k.sasaran.z = redam(k.sasaran.z, p.z, 14, dt); k.sasaran.y = redam(k.sasaran.y, p.y + 1.45, 9, dt); if (Math.hypot(k.sasaran.x - p.x, k.sasaran.z - p.z) > 12) k.sasaran.set(p.x, p.y + 1.45, p.z);
      const c = Math.cos(k.pitch), x = Math.sin(k.yaw) * c, y = Math.sin(k.pitch), z = Math.cos(k.yaw) * c, jr = this.halangan(k.sasaran, x, y, z, k.jarak); k.jr = jr < k.jr ? redam(k.jr, jr, 18, dt) : redam(k.jr, jr, 3, dt);
      this.C.position.set(k.sasaran.x + x * k.jr, k.sasaran.y + y * k.jr, k.sasaran.z + z * k.jr); this.L.copy(k.sasaran); this.C.lookAt(this.L);
    }
    const f = this.sinema ? this.L : p; this.langit.ikut(f, this.C, dt); if (this.q) this.rumput.perbarui(f);
    if (this.bingkai % 12 === 0) this.pilihPetak(f); if (this.bingkai % 20 === 0) this.pilihLampu(f); const m = this.langit.malam; this.sorot.forEach((l, i) => { const isi = i === 1 && this.sinema && m > .2; if (isi) l.position.set(lerp(this.L.x, this.C.position.x, .6) + 1.2, this.L.y + 1.4, lerp(this.L.z, this.C.position.z, .6)); l.intensity = redam(l.intensity, isi ? m * 20 : l.userData.ada ? m * 60 : 0, 5, dt); });
    this.bingkai++; this.R.render(this.S, this.C);
    // kualitas otomatis: turun bila lambat terus-menerus
    this.waktuBingkai = lerp(this.waktuBingkai, dt * 1000, .04); if (this.otomatis && this.bingkai > 180 && !document.hidden) { this.sabar = this.waktuBingkai > 30 ? this.sabar + dt : Math.max(0, this.sabar - dt * 2); if (this.sabar > 3 && this.q > 0) { this.setKualitas(this.q - 1); this.sabar = -3; this.saatTurun && this.saatTurun(this.q); } }
  }
  segarkan() { this.langit.atur(this.jam); samaMalam(this.B, this.langit.malam); this.pantulkan(); this.bingkai -= this.bingkai % 60; }
  pilihPetak(p) { const j = this.jauh, c = p, pl = this.pulauDi(p.x / T, p.z / T); for (const g of this.petak.values()) { const u = g.userData, dx = Math.max(u.x0 - c.x, 0, c.x - u.x1), dz = Math.max(u.z0 - c.z, 0, c.z - u.z1); const dd = dx * dx + dz * dz; g.visible = u.pulau === pl && dd < j * j; if (g.visible && u.pohon) { const b = [0, 14, 26][this.q], jh = !this.q || dd > b * b; if (u.jauhKah !== jh) { u.jauhKah = jh; for (const im of u.pohon) im.geometry = jh ? im.userData.jauh : im.userData.dekat; } } } }
  pilihLampu(p) { const a = this.hasil.lampu; let b = [null, null], d = [900, 900]; for (const l of a) { const q = (l.x - p.x) ** 2 + (l.z - p.z) ** 2; if (q < d[0]) { b[1] = b[0]; d[1] = d[0]; b[0] = l; d[0] = q; } else if (q < d[1]) { b[1] = l; d[1] = q; } } this.sorot.forEach((s, i) => { s.userData.ada = !!b[i]; if (b[i]) s.position.set(b[i].x, b[i].y - .3, b[i].z + .3); }); }
}
