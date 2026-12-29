// Yang bergerak: pemain, pemilik gedung, pejalan kaki, lalu lintas, burung.
import * as THREE from 'three';
import { D, T, MW, MH, AIR, JALAN, TROTOAR, SETAPAK, DERMAGA, Tukang, jenis, tertutup, acak, clamp, redam, redamSudut } from './alat.js';
import { tinggiTanah } from './medan.js';
import { Orang, wargaAcak } from './orang.js';
import * as K from './kendaraan.js';

const R = .34, r = acak(Date.now() & 0xffff);
export const bebas = (x, z, j = R) => { for (const [a, b] of [[-j, -j], [j, -j], [-j, j], [j, j]]) if (tertutup(Math.floor((x + a) / T), Math.floor((z + b) / T))) return false; return true; };

// titik berdiri di depan pintu gedung (meter)
export function titikPintu(b) { const dalam = ['kapal', 'pelabuhan', 'nelayan'].includes(b.type), x = (b.door[0] + .5) * T; for (const z of dalam ? [(b.door[1] + .3) * T, (b.door[1] - .5) * T] : [(b.y + b.h) * T + .95, (b.y + b.h) * T + 1.6, (b.door[1] + .5) * T]) if (bebas(x, z)) return { x, z, dalam }; return { x, z: (b.y + b.h) * T + .95, dalam, buntu: true }; }
export class Pemain {
  constructor(m, lk) { this.m = m; this.o = new Orang(lk); this.p = new THREE.Vector3(); this.arah = 0; this.v = 0; this.kunci = false; this.kend = null; m.S.add(this.o); this.jejak = 0; }
  ganti(lk) { this.m.S.remove(this.o); this.o = new Orang(lk); this.m.S.add(this.o); this.tempat(this.p.x, this.p.z, this.arah); }
  tempat(x, z, arah = this.arah) { this.p.set(x, tinggiTanah(x, z), z); this.arah = arah; this.o.position.copy(this.p); this.o.rotation.y = arah; const k = this.m.kam; k.sasaran.set(x, this.p.y + 1.45, z); }
  naik(jn) { if (this.kend) { this.m.S.remove(this.kend); this.kend = null; } this.jenisKend = jn; if (jn) { const t = new Tukang(); if (jn === 'motor') K.motor(t, '#c8483c'); else K.mobil(t, '#2f6fae', 'mpv'); this.kend = t.jadi(this.m.B); this.m.S.add(this.kend); } this.o.visible = jn !== 'mobil'; }
  gerak(dt, ix, iz, lari) {                 // ix,iz: arah masukan relatif kamera
    const n = Math.hypot(ix, iz), kd = this.jenisKend; let tuju = 0;
    if (!this.kunci && n > .12) { const y = this.m.kam.yaw, a = Math.atan2(ix, iz) + y; tuju = Math.min(1, n) * (kd === 'mobil' ? 15 : kd === 'motor' ? 12 : lari ? 6.6 : 3.4); this.arah = redamSudut(this.arah, a, kd ? 4.5 : 12, dt); }
    this.v = redam(this.v, tuju, kd ? 2.6 : 11, dt); if (this.v < .03) this.v = 0;
    if (this.v) { const dx = Math.sin(this.arah) * this.v * dt, dz = Math.cos(this.arah) * this.v * dt, j = kd ? .7 : R; const ax = this.p.x + dx, az = this.p.z + dz; let ok = 0; if (bebas(ax, this.p.z, j)) { this.p.x = ax; ok++; } if (bebas(this.p.x, az, j)) { this.p.z = az; ok++; } if (!ok) this.v *= .4; }
    this.p.y = redam(this.p.y, tinggiTanah(this.p.x, this.p.z), 16, dt); const o = this.o; o.position.copy(this.p); o.rotation.y = this.arah; o.v = this.v;
    if (kd) { this.kend.position.copy(this.p); this.kend.rotation.y = this.arah; if (kd === 'motor') { o.position.y = this.p.y - .12; o.gaya = 'motor'; } } else if (!this.kunci) o.gaya = this.v > .25 ? 'jalan' : 'diam';
    o.animasi(dt); if (this.v && !kd) { this.jejak += this.v * dt; if (this.jejak > (lari ? 1.5 : .85)) { this.jejak = 0; return true; } } return false;
  }
}

const LOOKBOS = { ujang: 'Kang Ujang', codet: 'Bang Codet', bogel: 'Cak Bogel' };
const TUAN = { sawah: 'Pak Darmo', balai: 'Pak Kades', masjid: 'Ustadz Hasan', pasar: 'Ibu', kedai: 'Laras', karir: 'HRD', kantor: 'HRD', klinik: 'Dokter Rina', nelayan: 'Nelayan', pelabuhan: 'Mandor Herman', tambang: 'Mandor Herman', sawit: 'Pak Sarip', kapal: 'Petugas', stasiun: 'Petugas', terminal: 'Petugas', kantorpos: 'Petugas', kursus: 'Pak RT', rumah: 'Ibu', mall: 'Sari' };
export class Warga {
  constructor(m) { this.m = m; this.tetap = []; this.jalan = []; this.mobil = []; this.dekat = null; this.bicara = null; for (const b of D.gedung) { const nama = b.boss ? LOOKBOS[b.boss] : b.owner && D.looks[b.owner] ? b.owner : TUAN[b.type] || null; if (!nama || !D.looks[nama]) continue; const q = titikPintu(b); let nx = q.x + 1.9; if (!bebas(nx, q.z)) nx = q.x - 1.9; this.tetap.push({ b, nama, x: nx, z: q.z - (q.dalam ? .4 : .55), o: null }); } }
  siapkan(q) {
    this.nOrang = [7, 12, 18][q]; this.nMobil = [5, 8, 12][q]; while (this.jalan.length > this.nOrang) { const w = this.jalan.pop(); this.m.S.remove(w.o); } while (this.mobil.length > this.nMobil) this.m.S.remove(this.mobil.pop().g);
    while (this.jalan.length < this.nOrang) { const o = new Orang(wargaAcak(r), r.antara(.93, 1.04)); o.visible = false; this.m.S.add(o); this.jalan.push({ o, x: -999, z: -999, a: 0, v: r.antara(1.1, 1.7), henti: 0 }); }
    while (this.mobil.length < this.nMobil) { const t = new Tukang(), i = this.mobil.length, c = r.pilih(['#c8483c', '#e9e6dc', '#2f6fae', '#22252a', '#8f979c', '#e3b23c', '#2f8f6b']); let L = 2.2, pj = null; if (i % 3 === 1) { K.motor(t, c); L = 1; pj = new Orang({ ...wargaAcak(r), skirt: false, hat: 'helm', hatc: r.pilih([[31, 157, 85], [200, 60, 50], [40, 40, 46]]) }); } else K.mobil(t, i % 5 === 2 ? '#2f8fb0' : c, i % 5 === 2 ? 'angkot' : i % 5 === 4 ? 'taksi' : r.pilih(['mpv', 'sedan'])); const g = t.jadi(this.m.B); if (pj) { pj.gaya = 'motor'; pj.position.y = -.12; g.add(pj); for (let k = 0; k < 40; k++) pj.animasi(.05); } g.visible = false; this.m.S.add(g); this.mobil.push({ g, L, v: 0, vm: r.antara(7, 11), s: null, x: -999, z: 0, d: 1 }); }
  }
  cari(p, min, max, cocok) { for (let i = 0; i < 24; i++) { const a = r() * 6.283, d = r.antara(min, max), x = Math.floor((p.x + Math.sin(a) * d) / T), y = Math.floor((p.z + Math.cos(a) * d) / T); if (cocok(x, y)) return [x, y]; } return null; }
  perbarui(dt, p, slot, kendaraanPemain) {
    this.dekat = null; let dk = 4.2; if (this.sembunyi) { for (const w of this.tetap) if (w.o) w.o.visible = false; } else if (this.tadiSembunyi) for (const w of this.tetap) if (w.o) w.o.visible = true; this.tadiSembunyi = this.sembunyi; if (this.sembunyi && p.z < -900) return;
    for (const w of this.tetap) {
      const d = Math.hypot(w.x - p.x, w.z - p.z), ada = d < 62 && (!w.b.boss || slot === 3); if (ada && !w.o) { w.o = new Orang(D.looks[w.nama]); w.o.position.set(w.x, tinggiTanah(w.x, w.z), w.z); w.o.visible = !this.sembunyi; this.m.S.add(w.o); } if (!ada) { if (w.o) { this.m.S.remove(w.o); w.o = null; } continue; }
      if (this.bicara !== w) { w.o.rotation.y = redamSudut(w.o.rotation.y, d < 7 ? Math.atan2(p.x - w.x, p.z - w.z) : 0, 4, dt); if (d < 5 && !w.sapa) { w.sapa = 1; w.o.mainkan('lambai', 1.2); } if (d > 14) w.sapa = 0; } w.o.rinci(d); if (d < 40) w.o.animasi(dt); if (d < dk) { dk = d; this.dekat = w; }
    }
    const banyak = slot === 3 ? this.nOrang * .45 : this.nOrang, jalanK = k => k === TROTOAR || k === SETAPAK || k === DERMAGA;
    this.jalan.forEach((w, i) => {
      const d = Math.hypot(w.x - p.x, w.z - p.z); if (i >= banyak) { w.o.visible = false; w.x = -999; return; }
      if (d > 62) { const c = this.cari(p, w.awal ? 34 : 8, 56, (x, y) => jalanK(jenis(x, y)) && !tertutup(x, y)); w.awal = 1; if (!c) { w.o.visible = false; return; } w.x = (c[0] + .5) * T; w.z = (c[1] + r.antara(.3, .7)) * T; w.a = r() < .5 ? Math.PI / 2 : -Math.PI / 2; w.o.visible = true; }
      if (w.henti > 0) { w.henti -= dt; w.o.gaya = 'diam'; } else {
        const v = w.v, X = w.x + Math.sin(w.a) * v * dt, Z = w.z + Math.cos(w.a) * v * dt, tx = Math.floor((X + Math.sin(w.a) * .8) / T), tz = Math.floor((Z + Math.cos(w.a) * .8) / T);
        if (tertutup(tx, tz) || !jalanK(jenis(tx, tz))) { w.a += r.pilih([Math.PI, Math.PI / 2, -Math.PI / 2]); w.henti = r.antara(.2, 1.4); } else if (Math.hypot(X - p.x, Z - p.z) < .8) w.henti = .8; else { w.x = X; w.z = Z; } if (r() < dt * .03) w.henti = r.antara(1, 4); w.o.gaya = 'jalan'; w.o.v = v;
      }
      w.o.position.set(w.x, tinggiTanah(w.x, w.z), w.z); w.o.visible = !((this.sembunyi && d < 6.5) || (this.bicara && d < 4.5)); w.o.rotation.y = redamSudut(w.o.rotation.y, w.a, 7, dt); w.o.rinci(d); if (d < 45) w.o.animasi(dt);
    });
    for (const c of this.mobil) {
      const d = Math.hypot(c.x - p.x, c.z - p.z); if (!c.s || d > 105) { const pil = D.jalan.filter(s => Math.abs(s[2] * T - p.z) < 75 && p.x > s[1] * T - 80 && p.x < (s[1] + s[3]) * T + 80); if (!pil.length) { c.g.visible = false; c.s = null; continue; } c.s = r.pilih(pil); const a = c.s[1] * T + 6, b = (c.s[1] + c.s[3]) * T - 6; c.d = r() < .5 ? 1 : -1; c.x = clamp(p.x + r.pilih([-1, 1]) * r.antara(35, 95), a, b); c.z = this.lajur(c); if (Math.abs(c.x - p.x) < 25 || !this.lega(c, c.x)) { c.s = null; c.g.visible = false; continue; } c.v = c.vm * .6; c.g.visible = true; c.g.rotation.y = c.d * Math.PI / 2; }
      const s = c.s, ujung = c.d > 0 ? (s[1] + s[3]) * T - 5 : s[1] * T + 5; let aman = c.vm; const depan = (ujung - c.x) * c.d; if (depan < 12) aman = Math.max(2.4, depan * .7);
      const cek = (x, z, m) => { const a = (x - c.x) * c.d; if (a > 0 && a < 11 && Math.abs(z - c.z) < m) aman = Math.min(aman, Math.max(0, (a - c.L - 1.6) * 1.3)); }; cek(p.x, p.z, 1.5); for (const o of this.mobil) if (o !== c && o.s && o.d === c.d) cek(o.x, o.z, 1);
      if (jenis(Math.floor((c.x + c.d * 4) / T), Math.floor(c.z / T)) === AIR) aman = 0, c.d *= -1; c.v = redam(c.v, aman, aman < c.v ? 5 : 1.2, dt); c.x += c.v * c.d * dt; if (depan < .6) c.d *= -1; c.z = redam(c.z, this.lajur(c), 2.2, dt); c.klakson = aman < .5 && Math.hypot(c.x - p.x, c.z - p.z) < 6;
      c.g.position.set(c.x, 0, c.z); c.g.rotation.y = redamSudut(c.g.rotation.y, c.d * Math.PI / 2, 3, dt);
    }
  }
  lega(c, x) { return !this.mobil.some(o => o !== c && o.s === c.s && o.d === c.d && Math.abs(o.x - x) < 8); }
  lajur(c) { return c.s[2] * T + (c.d > 0 ? 2.85 : 4.95) - (c.L < 2 ? .35 : 0) * 1; }
}
