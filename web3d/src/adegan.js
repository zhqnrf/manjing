// Sutradara: kamera percakapan, adegan cerita berlokasi, dan perjalanan (kapal, kereta, bus).
import * as THREE from 'three';
import { D, T, Tukang, acak, clamp } from './alat.js';
import { LAUT, tinggiTanah } from './medan.js';
import { Orang } from './orang.js';
import { titikPintu, bebas } from './hidup.js';
import { segmenJalur, rumahImpian } from './bangunan.js';
import * as K from './kendaraan.js';
import { say, kait, tirai, pemain as diri, peran, musik, efek, tidur, el, lapis, tangkap } from './ui.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const TEMPAT = { rumah: 'rumah', dapur: 'rumah', desa: 'balai', rumah_baru: 'kavling', kedai: 'kedai', kapal: 'terminal_desa', balai: 'balai', gedung: 'mal', kontrakan: 'kos_bdg', kos: 'kos_bdg', kantor: 'kantor_admin', pasar: 'pasar', gudang: 'kantor_gudang', kota: 'alun', masjid: 'masjid', kafe: 'kantor_barista', klinik: 'puskesmas_desa', juragan: 'balaikota' };
const GAYA = { senyum: 'bicara', ketawa: 'senang', sedih: 'sedih', nangis: 'sedih', marah: 'marah', kaget: 'bicara', normal: 'bicara' };
export const cariGedung = id => D.gedung.find(b => b.id === id);
export const lookAku = () => D.looks[diri.g === 'p' ? '_p' : '_l'];

export class Sutradara {
  constructor(G) { this.G = G; this.duo = null; this.tamu = []; this.aktor = null; kait.bicara = (...a) => this.bicara(...a); kait.selesai = () => this.bubar(); this.rumah = null; }
  // --------------------------------------------------- percakapan di dunia
  bicara(siapa, rasa, isi, op) {
    if (this.aktor) return this.sorot(siapa, rasa); const { m, p, w } = this.G;
    if (op.tamu && !this.tamu.length) op.tamu.forEach((n, i) => { const o = new Orang(D.looks[peran(n)]); const a = p.arah + (i ? .7 : 0); let x = p.p.x + Math.sin(a) * 1.7, z = p.p.z + Math.cos(a) * 1.7; if (!bebas(x, z)) { x = p.p.x + (i ? -1.7 : 1.7); z = p.p.z + .3; } o.position.set(x, tinggiTanah(x, z), z); m.S.add(o); this.tamu.push({ nama: peran(n), o, x, z }); });
    let l = this.tamu.find(t => t.nama === siapa) || w.tetap.find(t => t.o && t.nama === siapa && Math.hypot(t.x - p.p.x, t.z - p.p.z) < 9); const aku = siapa === '{N}';
    if (l && l !== this.duo) { this.duo = l; w.bicara = l; p.kunci = true; p.v = 0; const d = Math.hypot(l.x - p.p.x, l.z - p.p.z); if (d < 1.1 || d > 2.6) { for (const [a, b] of [[-1.6, .35], [1.6, .35], [0, 1.6], [0, -1.6]]) if (bebas(l.x + a, l.z + b)) { p.tempat(l.x + a, l.z + b); break; } } p.arah = Math.atan2(l.x - p.p.x, l.z - p.p.z); l.o.rotation.y = p.arah + Math.PI; }
    if (!this.duo) return; const n = this.duo, A = p.p, B = n.o.position, bicaraN = !!l; if (!l && !aku) return this.diam();
    n.o.gaya = bicaraN ? (GAYA[rasa] || 'bicara') : 'diam'; if (p.o.gaya !== 'motor') p.o.gaya = aku && !isi.startsWith('(') ? (GAYA[rasa] || 'bicara') : 'diam';
    const dx = B.x - A.x, dz = B.z - A.z, L = Math.hypot(dx, dz) || 1; let sx = -dz / L, sz = dx / L; if (sz < -.05 || (Math.abs(sz) <= .05 && sx < 0)) { sx = -sx; sz = -sz; } const k = bicaraN ? -.75 : .75, mx = (A.x + B.x) / 2, mz = (A.z + B.z) / 2, y = Math.max(A.y, B.y), f = bicaraN ? .34 : -.34, jr = 2.75;
    const s = m.sinema || (m.sinema = { potong: true, dari: V(0, 0, 0), ke: V(0, 0, 0) }); s.dari.set(mx + sx * jr + dx / L * k, y + 1.62, mz + sz * jr + dz / L * k); s.ke.set(mx + dx * f, y + 1.02, mz + dz * f);
  }
  diam() { if (this.duo) this.duo.o.gaya = 'diam'; }
  bubar() { const { m, p, w } = this.G; for (const t of this.tamu) m.S.remove(t.o); this.tamu = []; if (this.duo) { this.duo.o && (this.duo.o.gaya = 'diam'); this.duo = null; w.bicara = null; } if (!this.aktor) { m.sinema = null; p.kunci = false; } }
  // --------------------------------------------------- adegan bertempat: [{l,w,t,tokoh,aku}]
  async mainkan(baris, op = {}) {
    const { m, p, w } = this.G, asal = { x: p.p.x, z: p.p.z, a: p.arah, jam: m.jamTuju }; this.bubar(); p.kunci = true; w.sembunyi = true; p.o.visible = false; if (p.kend) p.kend.visible = false; document.body.classList.add('sinema'); document.getElementById('hud').hidden = true;
    let i = 0; while (i < baris.length) {
      const l = baris[i].l, kel = []; while (i < baris.length && baris[i].l === l) kel.push(baris[i++]); await tirai(async () => { this.pasang(l, kel, op); await tidur(180); });
      for (const b of kel) { if (b.tokoh && this.susunan !== b.tokoh.join()) this.susun(b.tokoh); await say([[b.w, b.t]], { tahan: true }); }
    }
    await tirai(async () => { this.bersih(); w.sembunyi = false; document.body.classList.remove('sinema'); m.sinema = null; p.o.visible = p.jenisKend !== 'mobil'; if (p.kend) p.kend.visible = true; p.tempat(asal.x, asal.z, asal.a); p.kunci = false; m.jam = m.jamTuju = asal.jam; m.segarkan(); if (op.usai) op.usai(); document.getElementById('hud').hidden = !!op.tanpaHud; await tidur(150); });
  }
  pasang(l, kel, op) {
    const { m } = this.G; this.bersih(); const b = cariGedung(TEMPAT[l] || 'alun'), q = titikPintu(b); this.arah = q.dalam ? -1 : 1; this.O = V(q.x, tinggiTanah(q.x, q.z), q.dalam ? q.z - 1.5 : l === 'rumah' || l === 'dapur' ? q.z : q.z + .3); if (l === 'rumah_baru') this.pasangRumah(3);
    const j = typeof op.jam === 'function' ? op.jam(l, kel) : op.jam; if (j != null) { m.jam = m.jamTuju = j; m.segarkan(); }
    let t = kel[0].tokoh; if (!t) { t = [...new Set(kel.filter(q => q.w).map(q => q.w))].slice(0, 5); if (kel[0].aku !== false && !t.includes('{N}')) t.push('{N}'); } this.aktor = []; this.susun(t); m.pilihPetak(this.O);
  }
  susun(t) {
    const { m } = this.G; for (const a of this.aktor) m.S.remove(a.o); this.susunan = t.join(); const n = t.length, s = this.arah; this.aktor = t.map((nm, i) => { const o = new Orang(nm === '{N}' ? lookAku() : D.looks[peran(nm)] || D.looks.Warga), x = (i - (n - 1) / 2) * 1.05 * s; o.position.set(this.O.x + x, tinggiTanah(this.O.x + x, this.O.z), this.O.z + Math.abs(x) * .16 * s); o.rotation.y = (s < 0 ? Math.PI : 0) - Math.sign(x) * s * Math.min(.55, Math.abs(x) * .4); m.S.add(o); return { nama: nm === '{N}' ? nm : peran(nm), o, x }; });
    this.dasar = V(this.O.x + .5, this.O.y + 1.55, this.O.z + (3.3 + n * .42) * s); m.sinema = { potong: true, dari: this.dasar.clone(), ke: V(this.O.x, this.O.y + .86, this.O.z) };
  }
  sorot(siapa, rasa) { const s = this.G.m.sinema; let ada = null; for (const a of this.aktor) { const dia = a.nama === siapa; if (dia) ada = a; a.o.gaya = dia ? (GAYA[rasa] || 'bicara') : 'diam'; } if (ada) { s.dari.set(this.dasar.x + ada.x * .55, this.dasar.y, this.dasar.z - .75 * this.arah); s.ke.set(this.O.x + ada.x * .75, this.O.y + .92, this.O.z); } else { s.dari.copy(this.dasar); s.ke.set(this.O.x, this.O.y + .86, this.O.z); } }
  bersih() { if (this.aktor) for (const a of this.aktor) this.G.m.S.remove(a.o); this.aktor = null; if (this.rumahSementara) { this.pasangRumah(this.rumahTetap ?? -1); this.rumahSementara = false; } }
  perbarui(dt) { if (this.aktor) for (const a of this.aktor) a.o.animasi(dt); for (const t of this.tamu) t.o.animasi(dt); }
  pasangRumah(tahap, tetap) { const { m } = this.G; if (this.rumah) { m.S.remove(this.rumah); this.rumah = null; } if (tetap) this.rumahTetap = tahap; else this.rumahSementara = true; if (tahap < 0) return; const b = cariGedung('kavling'), g = rumahImpian(tahap, m.papan).t.jadi(m.B); g.position.set((b.x + b.w / 2) * T, 0, (b.y + b.h) * T); this.rumah = g; m.S.add(g); }
  // --------------------------------------------------- perjalanan antarkota
  async perjalanan(alat, dari, ke, saatGelap) {
    const { m, p, w } = this.G; let g, ruas = null, orang = null, tick; p.kunci = true; const awal = m.jamTuju;
    await tirai(async () => {
      w.sembunyi = true; p.o.visible = false; if (p.kend) p.kend.visible = false; document.body.classList.add('sinema'); document.getElementById('hud').hidden = true; const t = new Tukang(); let x0 = -900, z0 = 300, wk = 0;
      if (alat === 'Kapal') { K.kapalFeri(t, null); efek('kapal'); } else if (alat === 'Kereta') { t.di(0, 0, 12, 0, 1, t => K.kereta(t, true, '', '#c8483c', 12)); for (let i = 0; i < 4; i++) t.di(0, 0, -1 - i * 13.4, 0, 1, t => K.kereta(t, false, '#eceae3', '#c8483c', 13)); } else K.bus(t, '#2d6fa8');
      g = t.jadi(m.B); m.S.add(g); if (alat !== 'Kapal') { z0 = -1500; x0 = 0; ruas = new Jalur(m, alat === 'Kereta'); } else { orang = new Orang(lookAku()); m.S.add(orang); }
      m.sinema = { potong: true, keras: true, dari: V(0, 0, 0), ke: V(0, 0, 0) };
      tick = dt => { wk += dt; const v = alat === 'Kapal' ? 7 : alat === 'Kereta' ? 24 : 17, x = x0 + wk * v, s = m.sinema; if (alat === 'Kapal') { g.position.set(x, LAUT + Math.sin(wk * 1.1) * .16, z0); g.rotation.set(Math.sin(wk * .9) * .012, Math.PI / 2, Math.sin(wk * .7) * .018); const a = 2.2 + wk * .13; s.dari.set(x + Math.cos(a) * 26, 6 + wk * .5, z0 + Math.sin(a) * 26); s.ke.set(x, 3.5, z0); orang.position.set(x + 9.5, -99, z0); } else { ruas.perbarui(x); const zz = z0 + (alat === 'Kereta' ? 0 : 1.6); g.position.set(x, alat === 'Kereta' ? .16 : 0, zz); g.rotation.y = Math.PI / 2; s.dari.set(x + 17 - wk * 2.2, 3.2 + wk * .4, zz + 13); s.ke.set(x - 4, 2, zz); } };
      tick(0); this.G.bingkai.add(tick); await tidur(250);
    });
    m.jamTuju = awal; const tutup = lapis(el('div', { kelas: 'skorAtas' }, el('span', { teks: `${alat} · ${dari} ke ${ke}` })), true); let lewat = false; const lepas = tangkap(() => { lewat = true; }); for (let i = 0; i < 52 && !lewat; i++) await tidur(100); lepas(); tutup();
    await tirai(async () => { this.G.bingkai.delete(tick); m.S.remove(g); if (orang) m.S.remove(orang); if (ruas) ruas.buang(); m.sinema = null; document.body.classList.remove('sinema'); w.sembunyi = false; p.o.visible = p.jenisKend !== 'mobil'; if (p.kend) p.kend.visible = true; p.kunci = false; saatGelap(); document.getElementById('hud').hidden = false; await tidur(250); });
  }
}

// Jalan panjang tanpa ujung (dipakai ojol, bus, kereta). Membentang sepanjang x di z = -1500.
export class Jalur {
  constructor(m, rel) { this.m = m; this.L = 72; this.s = [0, 1, 2, 3].map(i => { const g = segmenJalur(m, i, rel, this.L); g.position.set(0, 0, -1500); m.S.add(g); return g; }); this.perbarui(0); }
  perbarui(x) { const L = this.L, a = Math.floor(x / L) - 1; for (let k = a; k < a + 4; k++) this.s[((k % 4) + 4) % 4].position.x = k * L; }
  buang() { for (const g of this.s) { this.m.S.remove(g); g.traverse(o => { if (o.geometry && !o.isInstancedMesh) o.geometry.dispose(); }); } }
}
