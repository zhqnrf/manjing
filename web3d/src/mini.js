// Permainan kecil: irama kerja, warung, sortir paket, ojol 3D, gelut 3D, tanya jawab.
import * as THREE from 'three';
import { D, T, Tukang, acak, clamp, redam, redamSudut } from './alat.js';
import { tinggiTanah } from './medan.js';
import { Orang, wargaAcak } from './orang.js';
import { titikPintu, bebas } from './hidup.js';
import { Jalur, lookAku } from './adegan.js';
import * as K from './kendaraan.js';
import { el, lapis, tangkap, efek, rp, tidur, tirai, potret, menu, musik, toast, tx, pemain as diri, peran } from './ui.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), r = acak(Date.now() & 0xfffff);
const kepala = (judul, skor) => el('header', {}, el('h2', { teks: judul }), skor);
const jamPasir = () => { const b = el('b'); return [el('div', { kelas: 'waktu' }, b), f => b.style.width = clamp(f, 0, 1) * 100 + '%']; };
function kameraKerja(G, b, turun = 0) { const { m, p } = G; if (b) { const q = titikPintu(b); p.tempat(q.x, q.z, 0); } p.kunci = true; p.v = 0; p.o.gaya = 'kerja'; p.arah = .5; const a = p.p; m.sinema = { potong: false, dari: V(a.x + 2.2, a.y + 1.9 - turun * .3, a.z + 3.5 + turun * 1.6), ke: V(a.x, a.y + .55 - turun, a.z) }; return () => { m.sinema = null; p.kunci = false; p.o.gaya = 'diam'; }; }

// ---------------------------------------------------------------- jarum & zona hijau
export function irama(G, judul, petunjuk, upah, b, op = {}) {
  const lepasKam = kameraKerja(G, b), n = op.n || 14; musik('kerja');
  return new Promise(ok => {
    const R = { perfect: 0, good: 0, miss: 0, money: 0 }, skor = el('span', { kelas: 'skor' }), jarum = el('b', { kelas: 'jarum' }), hj = el('b', { kelas: 'hijau' }), kn = el('b', { kelas: 'kuning' }), kabar = el('p', { kelas: 'kabar', teks: petunjuk }), [wk, setW] = jamPasir(); let ke = 0, x = 0, arah = 1, pusat = .5, lb = .15, tahan = 0;
    const baru = () => { lb = Math.max(.085, .15 - ke * .005); pusat = r.antara(.2, .8); hj.style.cssText = `left:${(pusat - lb / 2) * 100}%;width:${lb * 100}%`; kn.style.cssText = `left:${(pusat - lb * 1.25) * 100}%;width:${lb * 250}%`; skor.textContent = `${ke}/${n}` + (upah ? ' · ' + rp(R.money) : ''); setW(1 - ke / n); }; baru();
    const tekan = () => { if (tahan > 0) return; const d = Math.abs(x - pusat); G.p.o.mainkan('ambil', .35); if (d < lb / 2) { R.perfect++; R.money += upah; kabar.textContent = 'Pas!'; efek('potong'); efek('koin'); } else if (d < lb * 1.25) { R.good++; R.money += upah / 2; kabar.textContent = 'Lumayan'; efek('potong'); } else { R.miss++; kabar.textContent = 'Meleset'; efek('buruk'); } ke++; tahan = .32; };
    const tick = dt => { if (tahan > 0) { tahan -= dt; if (tahan <= 0) { if (ke >= n) return selesai(); baru(); } return; } x += arah * dt * (.72 + ke * .035); if (x > 1) { x = 1; arah = -1; } if (x < 0) { x = 0; arah = 1; } jarum.style.left = x * 100 + '%'; };
    const k = el('section', { kelas: 'main', role: 'group', 'aria-label': judul }, kepala(judul, skor), wk, kabar, el('div', { kelas: 'rel' }, kn, hj, jarum), el('button', { kelas: 'utama', onpointerdown: e => { e.preventDefault(); tekan(); }, teks: op.tombol || 'Tekan pas di hijau (Spasi)' })), tutup = lapis(k, true), lepas = tangkap(e => { if ([' ', 'Enter', 'e', 'E'].includes(e.key) && !e.repeat) tekan(); });
    const selesai = () => { G.bingkai.delete(tick); lepas(); tutup(); lepasKam(); R.money = Math.round(R.money / 500) * 500; ok(R); }; G.bingkai.add(tick);
  });
}

// ---------------------------------------------------------------- warung / kedai / pasar
const DAFTAR = { warung: ['Kopi', 'Es Teh', 'Mie Rebus', 'Gorengan'], kedai: ['Kopi Susu', 'Kue Lumpur', 'Roti Manis', 'Es Cokelat'], sayur: ['Bayam', 'Cabai', 'Bawang', 'Tomat'] };
let wajahTamu = null;
export function warung(G, judul, upah, jenis, b) {
  if (!wajahTamu) wajahTamu = Array.from({ length: 9 }, (_, i) => { const lk = wargaAcak(acak(i * 77 + 5)); return potret('tamu' + i, lk); }); const lepasKam = kameraKerja(G, b, .55); G.p.o.gaya = 'bicara'; musik('kerja'); const M = DAFTAR[jenis], LAMA = 42;
  return new Promise(ok => {
    const R = { served: 0, angry: 0, wrong: 0, money: 0 }, skor = el('span', { kelas: 'skor', teks: rp(0) }), kabar = el('p', { kelas: 'kabar', teks: 'Tekan pesanan pembeli. Yang barnya hampir habis duluan!' }), antre = el('div', { kelas: 'antre' }), [wk, setW] = jamPasir(); let t = LAMA, jeda = .3; const A = [];
    const datang = () => { const i = r.bulat(0, 3), b = el('b'), n = el('div', { kelas: 'tamu' }, el('img', { src: r.pilih(wajahTamu), alt: '' }), el('span', { teks: M[i] }), el('i', {}, b)); antre.append(n); A.push({ i, n, b, s: 1, k: r.antara(8, 11) * (.72 + t / LAMA * .38) }); };
    const beri = i => { if (t <= 0) return; const a = A.filter(q => q.i === i).sort((p, q) => p.s - q.s)[0]; if (!a) { R.wrong++; kabar.textContent = `Tidak ada yang pesan ${M[i]}.`; efek('buruk'); return; } const u = Math.floor((1500 + 1000 * a.s) * upah / 500) * 500; R.money += u; R.served++; skor.textContent = rp(R.money); kabar.textContent = `${M[i]} siap! +${rp(u)}`; efek('koin'); G.p.o.mainkan('ambil', .3); a.n.remove(); A.splice(A.indexOf(a), 1); };
    const tick = dt => { t -= dt; setW(t / LAMA); if (t <= 0) return selesai(); jeda -= dt; if (jeda <= 0 && A.length < 5) { datang(); jeda = r.antara(.9, 1.9) * (.55 + t / LAMA * .6); } for (const a of [...A]) { a.s -= dt / a.k; a.b.style.width = clamp(a.s, 0, 1) * 100 + '%'; a.b.style.background = a.s < .35 ? '#c23b24' : a.s < .65 ? '#e0a030' : ''; if (a.s <= 0) { R.angry++; kabar.textContent = 'Pembeli pergi kesal.'; efek('buruk'); a.n.remove(); A.splice(A.indexOf(a), 1); } } };
    const k = el('section', { kelas: 'main', role: 'group', 'aria-label': judul }, kepala(judul, skor), wk, kabar, antre, el('div', { kelas: 'tombol' }, ...M.map((s, i) => el('button', { onpointerdown: e => { e.preventDefault(); beri(i); } }, el('kbd', { teks: i + 1 }), s)))), tutup = lapis(k, true), lepas = tangkap(e => { if (/^[1-4]$/.test(e.key) && !e.repeat) beri(+e.key - 1); });
    const selesai = () => { G.bingkai.delete(tick); lepas(); tutup(); lepasKam(); ok(R); }; G.bingkai.add(tick);
  });
}

// ---------------------------------------------------------------- sortir paket
export function sortir(G, judul, upah, b) {
  const lepasKam = kameraKerja(G, b, .55), KOTA = ['JAKARTA', 'BANDUNG', 'SURABAYA'], LAMA = 42; musik('kerja');
  return new Promise(ok => {
    const R = { perfect: 0, miss: 0, money: 0 }, skor = el('span', { kelas: 'skor', teks: '0 paket' }), kabar = el('p', { kelas: 'kabar', teks: 'Baca tujuan paket paling kanan, lalu pilih truknya.' }), ban = el('div', { kelas: 'paket' }), [wk, setW] = jamPasir(); let t = LAMA, jeda = 0; const A = [];
    const pilih = i => { const a = A[0]; if (!a) return; if (a.i === i) { R.perfect++; R.money += Math.floor(1000 * upah / 100) * 100; kabar.textContent = 'Benar!'; efek('ok'); } else { R.miss++; kabar.textContent = `Salah truk, itu ke ${KOTA[a.i]}.`; efek('buruk'); } a.n.remove(); A.shift(); skor.textContent = `${R.perfect} paket` + (upah ? ' · ' + rp(R.money) : ''); };
    const tick = dt => { t -= dt; setW(t / LAMA); if (t <= 0) return selesai(); jeda -= dt; const w = ban.clientWidth || 600; if (jeda <= 0 && (!A.length || A[A.length - 1].x > 140)) { const i = r.bulat(0, 2), n = el('div', { teks: KOTA[i] }); ban.append(n); A.push({ i, n, x: -130 }); jeda = r.antara(.5, 1); } const v = 150 + (LAMA - t) * 4.2; A.forEach((a, k) => { const batas = k ? A[k - 1].x - 138 : 1e9; a.x = Math.min(a.x + v * dt, batas); a.n.style.transform = `translateX(${a.x}px)`; }); if (A[0] && A[0].x > w) { R.miss++; kabar.textContent = 'Paket jatuh dari ban!'; efek('buruk'); A[0].n.remove(); A.shift(); } };
    const k = el('section', { kelas: 'main', role: 'group', 'aria-label': judul }, kepala(judul, skor), wk, kabar, ban, el('div', { kelas: 'tombol', style: 'grid-template-columns:repeat(3,1fr)' }, ...KOTA.map((s, i) => el('button', { onpointerdown: e => { e.preventDefault(); pilih(i); } }, el('kbd', { teks: i + 1 }), s)))), tutup = lapis(k, true), lepas = tangkap(e => { if (/^[1-3]$/.test(e.key) && !e.repeat) pilih(+e.key - 1); });
    const selesai = () => { G.bingkai.delete(tick); lepas(); tutup(); lepasKam(); ok(R); }; G.bingkai.add(tick);
  });
}

// ---------------------------------------------------------------- ojol 3D: tiga jalur
export async function ojol(G, upah) {
  const { m, p, w } = G, LAMA = 48, nilai = Math.floor(3000 * upah / 500) * 500; let jl, g, o; const R = { orders: 0, hits: 0, money: 0 }, benda = [], Z0 = -1500; let x = 0, jalur = 1, z = Z0, v = 13, t = LAMA, jeda = 1.2, kebal = 0, miring = 0; const S = m.S; musik('gelut');
  const cetak = { paket: () => { const t = new Tukang(); t.kotak('cat', 0, .75, 0, .8, .65, .8, '#2f9d5a'); t.kotak('cat', 0, .75, 0, .16, .67, .82, '#f7efdc'); t.kotak('cat', 0, .75, 0, .82, .67, .16, '#f7efdc'); t.segi('cahaya', [-1.3, .06, 1.3], [1.3, .06, 1.3], [1.3, .06, -1.3], [-1.3, .06, -1.3], '#ffe59a', { pas: [1, 1] }); return t; }, lubang: () => { const t = new Tukang(); t.putar('cat', 0, .02, 0, [[1.05, 0], [.85, .05], [.8, .012], [0, .012]], 12, ['#8f8a80', '#5b574f', '#17181a', '#0c0d0e']); for (const s of [-1, 1]) t.putar('cat', -1.1, 0, s * .8, [[.19, 0], [.05, .6], [0, .62]], 8, '#e8743b'); return t; }, mobil: () => { const t = new Tukang(); K.mobil(t, r.pilih(['#c8483c', '#e9e6dc', '#2f6fae', '#e3b23c', '#8f979c']), r.pilih(['mpv', 'sedan', 'taksi', 'angkot'])); return t; } };
  const kolam = { paket: [], lubang: [], mobil: [] }; const ambil = k => { const a = kolam[k].find(q => !q.pakai) || (() => { const q = { g: cetak[k]().jadi(m.B), k }; kolam[k].push(q); S.add(q.g); return q; })(); a.pakai = true; a.kena = false; a.g.visible = true; return a; };
  const geser = d => { const n = clamp(jalur + d, 0, 2); if (n !== jalur) { jalur = n; efek('sabet'); } };
  await tirai(async () => { w.sembunyi = true; p.kunci = true; p.o.visible = false; if (p.kend) p.kend.visible = false; document.getElementById('hud').hidden = true; jl = new Jalur(m, false); const t = new Tukang(); K.motor(t, '#1f9d55'); g = t.jadi(m.B); o = new Orang({ ...lookAku(), skirt: false, hat: 'helm', hatc: [31, 157, 85], top: 'jaket', shirt: [31, 157, 85] }); o.gaya = 'motor'; o.position.y = -.12; g.add(o); g.rotation.y = Math.PI / 2; g.position.set(0, 0, Z0); S.add(g); m.sinema = { potong: true, keras: true, dari: V(-7, 3.4, Z0), ke: V(8, 1, Z0) }; await tidur(300); });
  const sO = el('span', { teks: 'Orderan 0' }), sH = el('span', { teks: 'Tabrakan 0' }), sR = el('span', { teks: rp(0) }), sT = el('span', { teks: LAMA + ' dtk' }), kotak = el('div', { kelas: 'skorAtas' }, sT, sO, sH, sR), wadah = el('div', { style: 'display:contents' }, kotak, el('div', { kelas: 'bawahMain' }, el('button', { kelas: 'biru', teks: 'Kiri', onpointerdown: () => geser(-1) }), el('button', { kelas: 'biru', teks: 'Kanan', onpointerdown: () => geser(1) }))), tutup = lapis(wadah, true);
  const lepas = tangkap(e => { if (e.repeat) return; if (['a', 'A', 'ArrowLeft', 'w', 'W', 'ArrowUp'].includes(e.key)) geser(-1); if (['d', 'D', 'ArrowRight', 's', 'S', 'ArrowDown'].includes(e.key)) geser(1); });
  await new Promise(ok => {
    const tick = dt => {
      t -= dt; if (t <= 0) { G.bingkai.delete(tick); return ok(); } v = redam(v, 13 + (LAMA - t) * .2, 1.5, dt); if (kebal > 0) kebal -= dt; x += v * dt; const zt = Z0 + (jalur - 1) * 3.2, zl = z; z = redam(z, zt, 9, dt); miring = redam(miring, clamp((z - zl) / Math.max(dt, .001) * .035, -.4, .4), 9, dt); jl.perbarui(x); g.position.set(x, 0, z); g.rotation.set(0, Math.PI / 2 - miring * .5, miring, 'YXZ'); g.visible = kebal <= 0 || Math.floor(kebal * 12) % 2 === 0; o.animasi(dt);
      m.sinema.dari.set(x - 6.6, 3.3, Z0 + (z - Z0) * .62); m.sinema.ke.set(x + 9, .9, Z0 + (z - Z0) * .5);
      jeda -= dt; if (jeda <= 0) { jeda = r.antara(.55, .95) * 13 / v + .12; const u = r(), k = u < .54 ? 'paket' : u < .76 ? 'lubang' : 'mobil', b = ambil(k), j = r.bulat(0, 2); b.j = j; b.x = x + 72; b.v = k === 'mobil' ? 5 : 0; b.g.position.set(b.x, 0, Z0 + (j - 1) * 3.2); b.g.rotation.y = Math.PI / 2; benda.push(b); if (k !== 'paket' && r() < .4) { const c = ambil('paket'); c.j = (j + 1) % 3; c.x = x + 72; c.v = 0; c.g.position.set(c.x, 0, Z0 + (c.j - 1) * 3.2); benda.push(c); } }
      for (let i = benda.length - 1; i >= 0; i--) { const b = benda[i]; b.x += b.v * dt; b.g.position.x = b.x; if (b.k === 'paket') { b.g.rotation.y += dt * 2; b.g.position.y = Math.abs(Math.sin(t * 3 + b.x)) * .2; } const dx = b.x - x, dz = Math.abs(b.g.position.z - z), pj = b.k === 'mobil' ? 3 : 1.4; if (!b.kena && Math.abs(dx) < pj && dz < 1.35) { if (b.k === 'paket') { b.kena = true; R.orders++; R.money += nilai; efek('koin'); b.x = -1e6; } else if (kebal <= 0) { b.kena = true; R.hits++; R.money -= 4000; kebal = 1.4; v *= .45; efek('pukul'); if (b.k === 'mobil') efek('klakson'); } } if (dx < -12) { b.pakai = false; b.g.visible = false; benda.splice(i, 1); } }
      sO.textContent = 'Orderan ' + R.orders; sH.textContent = 'Tabrakan ' + R.hits; sR.textContent = rp(Math.max(0, R.money)); sT.textContent = Math.ceil(t) + ' dtk';
    }; G.bingkai.add(tick);
  });
  lepas(); tutup(); await tirai(async () => { jl.buang(); S.remove(g); for (const k in kolam) for (const b of kolam[k]) S.remove(b.g); m.sinema = null; w.sembunyi = false; p.kunci = false; p.o.visible = p.jenisKend !== 'mobil'; if (p.kend) p.kend.visible = true; document.getElementById('hud').hidden = false; await tidur(120); }); R.money = Math.max(0, R.money); return R;
}

// ---------------------------------------------------------------- gelut 3D
export async function gelut(G, idLawan, namaLook, level = 1) {
  const { m, p, w } = G, S = m.S, F = D.petarung[idLawan], AKU = D.petarung.raka, lk = D.looks[peran(namaLook)] || D.looks[namaLook]; musik('gelut'); let O = V(p.p.x, p.p.y, p.p.z), A, B;
  for (const d of [0, 1.5, 3, 4.5]) if (bebas(O.x - 2.6, O.z + d) && bebas(O.x + 2.6, O.z + d)) { O.z += d; break; } const asal = { x: p.p.x, z: p.p.z, a: p.arah };
  await tirai(async () => { w.sembunyi = true; p.kunci = true; p.o.visible = false; if (p.kend) p.kend.visible = false; document.getElementById('hud').hidden = true; A = { o: new Orang(lookAku()), x: -1.5, hp: AKU.hp, maks: AKU.hp, cd: 0, tangkis: false, f: AKU, d: 1, goyah: 0, l: 0 }; B = { o: new Orang(lk), x: 1.5, hp: F.hp, maks: F.hp, cd: 1.2, tangkis: false, f: F, d: -1, goyah: 0, l: 0 }; for (const q of [A, B]) { S.add(q.o); q.o.gaya = 'siaga'; } m.sinema = { potong: true, dari: V(O.x, O.y + 1.6, O.z + 5), ke: V(O.x, O.y + 1.05, O.z) }; await tidur(250); });
  const tombol = {}, bar = q => { const b = el('b'); q.bar = b; return b; }, kiri = el('div', { kelas: 'nyawa' }, diri.nama, el('i', {}, bar(A))), kanan = el('div', { kelas: 'nyawa lawan' }, tx(F.name), el('i', {}, bar(B))); const tahan = (k, teks, kelas) => el('button', { kelas, teks, onpointerdown: e => { e.preventDefault(); e.target.setPointerCapture && e.target.setPointerCapture(e.pointerId); tombol[k] = true; if (k === 'j' || k === 'k') serang(A, k === 'k'); }, onpointerup: () => tombol[k] = false, onpointercancel: () => tombol[k] = false });
  const wadah = el('div', { style: 'display:contents' }, el('div', { kelas: 'atasMain', style: 'margin-top:16px' }, el('div', { kelas: 'dua' }, kiri, kanan)), el('div', { kelas: 'bawahMain' }, tahan('a', 'Mundur', 'biru'), tahan('d', 'Maju', 'biru'), tahan('s', 'Tangkis', 'biru'), tahan('j', 'Pukul'), tahan('k', 'Tendang'))), tutup = lapis(wadah, true); let usai = 0, menang = false, gilir = 0;
  const serang = (q, tendang) => { if (q.cd > 0 || q.goyah > 0 || usai || q.tangkis) return; q.cd = (tendang ? .8 : .42) / Math.sqrt(q.f.speed); q.o.mainkan(tendang ? 'tendang' : (gilir++ & 1) ? 'pukul2' : 'pukul', tendang ? .5 : .32); efek('sabet'); q.pukulan = { t: tendang ? .24 : .13, tendang }; };
  const kena = (q, l) => { const s = q.pukulan, jr = Math.abs(q.x - l.x); q.pukulan = null; if (jr > (s.tendang ? 1.55 : 1.25)) return; let d = (s.tendang ? q.f.kick : q.f.punch) * r.antara(.85, 1.15); if (l.tangkis) { d *= .18; efek('tangkis'); } else { efek('pukul'); l.goyah = s.tendang ? .34 : .2; l.o.mainkan('kena', .3); } l.hp = Math.max(0, l.hp - d); l.x = clamp(l.x + q.d * (s.tendang ? .34 : .14) * (l.tangkis ? .5 : 1), -3, 3); if (l.hp <= 0) { usai = 2.2; l.o.gaya = 'jatuh'; menang = l === B; q.o.gaya = 'senang'; efek('pukul'); } };
  const peta = { a: 'a', A: 'a', ArrowLeft: 'a', d: 'd', D: 'd', ArrowRight: 'd', s: 's', S: 's', l: 's', L: 's', ArrowDown: 's' }, naik = e => { const k = peta[e.key]; if (k) tombol[k] = false; }; addEventListener('keyup', naik); const lepas = tangkap(e => { const k = peta[e.key]; if (k) tombol[k] = true; else if (!e.repeat && (e.key === 'j' || e.key === 'J' || e.key === ' ')) serang(A); else if (!e.repeat && (e.key === 'k' || e.key === 'K')) serang(A, true); });
  toast('J pukul, K tendang, S tangkis, A/D mundur-maju. Tangkis dulu, baru balas!'); let pikir = .8, rencana = 'maju';
  await new Promise(ok => {
    const tick = dt => {
      if (usai) { usai -= dt; if (usai <= 0) { G.bingkai.delete(tick); return ok(); } } const jr = Math.abs(A.x - B.x);
      if (!usai) {
        for (const q of [A, B]) { q.cd -= dt; q.goyah -= dt; if (q.pukulan && (q.pukulan.t -= dt) <= 0) kena(q, q === A ? B : A); } if (!usai) {
          A.tangkis = !!tombol.s && A.goyah <= 0; if (A.goyah <= 0 && !A.tangkis) A.l = (tombol.d ? 1 : 0) - (tombol.a ? .8 : 0); else A.l = 0;
          pikir -= dt; if (pikir <= 0) { pikir = r.antara(.24, .62) / F.speed / (1 + level * .1); const u = r(); rencana = A.pukulan && u < .16 + level * .12 ? 'tangkis' : jr > 1.35 ? (u < .82 ? 'maju' : 'diam') : u < .42 + level * .06 ? 'pukul' : u < .56 + level * .08 ? 'tendang' : u < .74 ? 'mundur' : u < .86 ? 'tangkis' : 'diam'; if (rencana === 'pukul') serang(B); if (rencana === 'tendang') serang(B, true); } B.tangkis = rencana === 'tangkis' && B.goyah <= 0; B.l = B.goyah > 0 ? 0 : rencana === 'maju' ? -1 : rencana === 'mundur' ? .8 : 0;
          A.x = clamp(A.x + A.l * 2.5 * dt, -3, B.x - .72); B.x = clamp(B.x + B.l * 2.1 * F.speed * dt, A.x + .72, 3);
        }
      }
      for (const q of [A, B]) { if (!usai) q.o.gaya = q.tangkis ? 'tangkis' : Math.abs(q.l) > .1 && q.cd <= 0 ? 'jalan' : 'siaga'; q.o.v = 1.8; const X = O.x + q.x; q.o.position.set(X, tinggiTanah(X, O.z), O.z); q.o.rotation.y = q.d * Math.PI / 2 - q.d * .18; q.o.animasi(dt); q.bar.style.width = q.hp / q.maks * 100 + '%'; }
      const s = m.sinema, tg = O.x + (A.x + B.x) / 2; s.dari.set(tg + .4, O.y + 1.55, O.z + 3.7 + jr * .5); s.ke.set(tg, O.y + 1.0, O.z);
    }; G.bingkai.add(tick);
  });
  removeEventListener('keyup', naik); lepas(); tutup(); await tirai(async () => { S.remove(A.o); S.remove(B.o); m.sinema = null; w.sembunyi = false; p.kunci = false; p.o.visible = p.jenisKend !== 'mobil'; if (p.kend) p.kend.visible = true; p.tempat(asal.x, asal.z, asal.a); document.getElementById('hud').hidden = false; await tidur(120); }); return menang;
}

// ---------------------------------------------------------------- tanya jawab
const acakUrut = a => a.map(v => [r(), v]).sort((p, q) => p[0] - q[0]).map(v => v[1]);
export async function wawancara(G, c) { let nilai = 0; const S = acakUrut(D.soal).slice(0, 3); for (let i = 0; i < 3; i++) { const q = S[i], v = await menu(q.q, acakUrut(q.o.map((t, k) => [t, k])), [`Wawancara ${c.pos}, pertanyaan ${i + 1} dari 3. Butuh ${c.need} jawaban bagus.`], { wajib: true }); if (v === q.a) { nilai++; efek('ok'); toast('HRD mengangguk dan mencatat.'); } else { efek('buruk'); toast('HRD mengangkat alis...'); } await tidur(250); } return nilai; }
const KURSUS = [['Rumus Excel untuk menjumlahkan sel A1 sampai A10?', ['=SUM(A1:A10)', '=TOTAL(A1-A10)', '=PLUS(A1,A10)']], ['Pelanggan marah karena pesanan telat. Langkah pertama?', ['Dengarkan, minta maaf, lalu cari solusi', 'Balas marah supaya adil', 'Pura-pura sinyal hilang']], ['"Please find the attached file" artinya?', ['Silakan lihat berkas terlampir', 'Tolong cari berkas yang hilang', 'Jangan buka berkasnya']], ['Pintasan untuk menyalin teks?', ['Ctrl + C', 'Ctrl + V', 'Ctrl + Z']], ['Surat resmi sebaiknya diakhiri dengan?', ['Hormat saya, lalu nama', 'Dadah', 'Emoji jempol']], ['Uang kas awal 100 ribu, masuk 50 ribu, keluar 30 ribu. Sisanya?', ['120 ribu', '180 ribu', '80 ribu']], ['Kata sandi yang paling aman?', ['Gabungan huruf, angka, dan simbol yang panjang', 'Tanggal lahir', '123456']], ['Rapat jam 9. Kapan sebaiknya hadir?', ['08.50', '09.15', 'Setelah ditelepon']], ['CV yang baik isinya?', ['Jujur, ringkas, dan sesuai lowongan', 'Sepuluh halaman cerita hidup', 'Foto liburan']], ['Komputer tidak bisa internet. Cek apa dulu?', ['Kabel atau Wi-Fi', 'Warna casing', 'Merek kursi']], ['Tugas banyak dan mendesak. Yang benar?', ['Urutkan prioritas, kerjakan satu per satu', 'Kerjakan yang paling gampang saja', 'Tunggu besok']], ['Harga barang 200 ribu diskon 25%. Jadinya?', ['150 ribu', '175 ribu', '125 ribu']], ['"I am looking forward to your reply" artinya?', ['Saya menunggu balasan Anda', 'Saya melihat ke depan rumah Anda', 'Jangan balas pesan saya']], ['Teman kerja salah hitung di laporan. Sikapmu?', ['Beri tahu baik-baik dan bantu perbaiki', 'Sebar di grup kantor', 'Diam saja']]];
export async function kursus(G, nama) { let b = 0; const S = acakUrut(KURSUS).slice(0, 5); for (let i = 0; i < 5; i++) { const v = await menu(S[i][0], acakUrut(S[i][1].map((t, k) => [t, k])), [`Kelas ${nama}, soal ${i + 1} dari 5.`], { wajib: true }); if (v === 0) { b++; toast('Benar!'); } else { efek('buruk'); toast('Kurang tepat. Jawabannya: ' + S[i][1][0]); } } return b; }
