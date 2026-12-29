// Tampilan layar: dialog, menu, hasil, toast, suara, potret wajah.
import * as THREE from 'three';
import { D } from './alat.js';
import { Orang } from './orang.js';

export const $ = id => document.getElementById(id);
export const el = (tag, op = {}, ...anak) => { const e = document.createElement(tag); for (const k in op) k === 'kelas' ? e.className = op[k] : k === 'teks' ? e.textContent = op[k] : k.startsWith('on') ? e.addEventListener(k.slice(2), op[k]) : op[k] === true ? e.setAttribute(k, '') : op[k] !== false && op[k] != null && e.setAttribute(k, op[k]); e.append(...anak.filter(a => a != null)); return e; };
export const rp = n => 'Rp ' + Math.round(n).toString().replace(/\B(?=(\d{3})+$)/g, '.');
export const tidur = ms => new Promise(r => setTimeout(r, ms));

// ---------------------------------------------------------------- teks sesuai tokoh
const KATA = [[/\bRani\b/g, 'Reza'], [/\bLaras\b/g, 'Bagas'], [/\bBayu\b/g, 'Wulan'], [/\bBay\b/g, 'Lan'], [/\bMas\b(?=\s*(?:[,.!?)]|\.\.\.|$))/g, 'Mbak'], [/\bLe\b(?=[,.!?]|$)/g, 'Nduk'], [/\bbro\b/g, 'sis'], [/\bBro\b/g, 'Sis'], [/\bLARAS\b/g, 'BAGAS'], [/\bRANI\b/g, 'REZA'], [/\bRan\b/g, 'Za']];
export const pemain = { nama: 'Yudi', g: 'l' };
export function tx(s) { s = String(s); if (pemain.g === 'p') { for (const [a, b] of D.gantiKalimatP) s = s.split(a).join(b); for (const [a, b] of KATA) s = s.replace(a, b); } return s.replaceAll('{N}', pemain.nama); }
export const peran = n => pemain.g === 'p' ? ({ Rani: 'Reza', Laras: 'Bagas', Bayu: 'Wulan' }[n] || n) : n;

// ---------------------------------------------------------------- suara
let AC = null, induk, lagu = null, namaLagu = '', gMusik; export const volume = { musik: .5, efek: .7 };
export function bangunkanSuara() { if (!AC) { AC = new (window.AudioContext || window.webkitAudioContext)(); induk = AC.createGain(); induk.connect(AC.destination); gMusik = AC.createGain(); gMusik.gain.value = volume.musik * .55; gMusik.connect(AC.destination); if (namaLagu) { const n = namaLagu; namaLagu = ''; musik(n); } } if (AC.state === 'suspended') AC.resume(); }
const simpanLagu = {};
export async function musik(n) { if (n === namaLagu) return; namaLagu = n; if (!AC || !window.MUSIK || !window.MUSIK[n]) return; if (!simpanLagu[n]) { const b = atob(window.MUSIK[n]), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); try { simpanLagu[n] = await AC.decodeAudioData(u.buffer); } catch { return; } } if (namaLagu !== n) return; if (lagu) { const l = lagu; l.g.gain.linearRampToValueAtTime(0, AC.currentTime + .9); l.s.stop(AC.currentTime + 1); } const s = AC.createBufferSource(), g = AC.createGain(); s.buffer = simpanLagu[n]; s.loop = true; g.gain.value = 0; g.gain.linearRampToValueAtTime(1, AC.currentTime + 1.2); s.connect(g); g.connect(gMusik); s.start(); lagu = { s, g }; }
export function setVolume(m, e) { volume.musik = m; volume.efek = e; if (gMusik) gMusik.gain.value = m * .55; }
const nada = (f, t, d, v = .2, jn = 'sine', f2) => { const o = AC.createOscillator(), g = AC.createGain(), w = AC.currentTime + t; o.type = jn; o.frequency.setValueAtTime(f, w); if (f2) o.frequency.exponentialRampToValueAtTime(f2, w + d); g.gain.setValueAtTime(0, w); g.gain.linearRampToValueAtTime(v * volume.efek, w + .008); g.gain.exponentialRampToValueAtTime(.0008, w + d); o.connect(g); g.connect(induk); o.start(w); o.stop(w + d + .02); };
let derauB; const desis = (t, d, v, f, q = 1, jn = 'bandpass') => { if (!derauB) { derauB = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); const a = derauB.getChannelData(0); for (let i = 0; i < a.length; i++) a[i] = Math.random() * 2 - 1; } const s = AC.createBufferSource(), b = AC.createBiquadFilter(), g = AC.createGain(), w = AC.currentTime + t; s.buffer = derauB; s.loop = true; b.type = jn; b.frequency.value = f; b.Q.value = q; g.gain.setValueAtTime(v * volume.efek, w); g.gain.exponentialRampToValueAtTime(.0008, w + d); s.connect(b); b.connect(g); g.connect(induk); s.start(w, Math.random()); s.stop(w + d); };
const EFEK = { pilih: () => nada(520, 0, .07, .1, 'triangle'), ok: () => { nada(520, 0, .08, .14, 'triangle'); nada(780, .06, .12, .14, 'triangle'); }, koin: () => { nada(1180, 0, .09, .13, 'square'); nada(1570, .07, .22, .11, 'square'); }, buruk: () => { nada(220, 0, .2, .2, 'sawtooth', 130); }, menang: () => [523, 659, 784, 1047].forEach((f, i) => nada(f, i * .1, .28, .16, 'triangle')), ketik: () => nada(330 + Math.random() * 70, 0, .025, .035, 'square'), langkah: () => desis(0, .07, .1, 420, .8), pukul: () => { desis(0, .1, .7, 300, .7, 'lowpass'); nada(130, 0, .12, .4, 'sine', 50); }, tangkis: () => { desis(0, .06, .3, 1500, 2); nada(300, 0, .06, .15, 'square'); }, sabet: () => desis(0, .12, .22, 1900, 1.4), klakson: () => { nada(415, 0, .28, .09, 'sawtooth'); nada(523, 0, .28, .08, 'sawtooth'); }, kapal: () => { nada(98, 0, 1.6, .28, 'sawtooth'); nada(123, 0, 1.6, .18, 'sawtooth'); }, dering: () => { for (let i = 0; i < 2; i++) { nada(880, i * .4, .1, .11, 'square'); nada(1100, i * .4 + .12, .1, .11, 'square'); } }, potong: () => { desis(0, .09, .35, 3200, 1.2); } };
export const efek = n => { if (AC && AC.state === 'running' && EFEK[n]) EFEK[n](); };

// ---------------------------------------------------------------- potret wajah dari tokoh 3D
const potretan = new Map(); let studio = null; export const mesinnya = { m: null };
export function potret(nama, lk) {
  const kunci = nama + (lk ? JSON.stringify(lk) : ''); if (potretan.has(kunci)) return potretan.get(kunci); lk = lk || D.looks[nama]; if (!lk || !mesinnya.m) return '';
  const N = 192, R = mesinnya.m.R; if (!studio) { const S = new THREE.Scene(); S.background = new THREE.Color('#9fc4b4'); S.add(new THREE.HemisphereLight('#ffffff', '#b89a78', 2.6)); const d = new THREE.DirectionalLight('#fff2dc', 2.4); d.position.set(1.2, 1.6, 2.4); S.add(d); const C = new THREE.PerspectiveCamera(17, 1, .1, 10); C.position.set(.22, 1.62, 1.5); C.lookAt(0, 1.565, 0); studio = { S, C, rt: new THREE.WebGLRenderTarget(N, N, { samples: 4 }) }; }
  const o = new Orang(lk); o.rotation.y = .16; for (let i = 0; i < 20; i++) o.animasi(.05); studio.S.add(o); const px = new Uint8Array(N * N * 4), bayang = R.shadowMap.enabled; R.setRenderTarget(studio.rt); R.render(studio.S, studio.C); R.readRenderTargetPixels(studio.rt, 0, 0, N, N, px); R.setRenderTarget(null); studio.S.remove(o);
  const c = el('canvas', { width: N, height: N }), g = c.getContext('2d'), im = g.createImageData(N, N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const a = (y * N + x) * 4, b = ((N - 1 - y) * N + x) * 4; for (let i = 0; i < 3; i++) im.data[a + i] = 255 * Math.pow(px[b + i] / 255, 1 / 2.2); im.data[a + 3] = 255; } g.putImageData(im, 0, 0); const u = c.toDataURL('image/jpeg', .88); potretan.set(kunci, u); return u;
}

// ---------------------------------------------------------------- toast, tirai
export function toast(s) { const p = el('p', { teks: tx(s) }); $('toast').append(p); while ($('toast').children.length > 2) $('toast').firstChild.remove(); setTimeout(() => p.remove(), 2600 + s.length * 42); }
export async function tirai(fn) { const t = $('tirai'); t.classList.add('polos'); t.classList.remove('buka'); await tidur(360); await fn(); await tidur(120); t.classList.add('buka'); }

// ---------------------------------------------------------------- tombol yang ditangkap lapisan
const tumpukan = []; export const sibuk = () => tumpukan.length > 0;
addEventListener('keydown', e => { const a = tumpukan[tumpukan.length - 1]; if (a && a(e) !== false) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);
export const tangkap = fn => { tumpukan.push(fn); return () => { const i = tumpukan.indexOf(fn); if (i >= 0) tumpukan.splice(i, 1); }; };
export function lapis(isi, tembus) { const L = $('lapis'); if (!tembus) $('toast').replaceChildren(); L.replaceChildren(isi); L.className = tembus ? 'tembus' : ''; L.hidden = false; L.scrollTop = 0; return () => { if (L.firstChild === isi) { L.hidden = true; L.replaceChildren(); } }; }

// ---------------------------------------------------------------- dialog
export const kait = { bicara: null, selesai: null };     // dipasang adegan.js: arahkan kamera & gerak tokoh
const lookPemain = () => D.looks[pemain.g === 'p' ? '_p' : '_l'];
export async function say(baris, op = {}) {
  if (!baris.length) return; const d = $('dialog'); d.hidden = false; let lewati = false;
  for (const [siapa0, isi0] of baris) {
    let isi = tx(isi0), rasa = 'normal'; const m = isi.match(/^\[(\w+)\]/); if (m) { rasa = m[1]; isi = isi.slice(m[0].length); } const aku = siapa0 === '{N}', siapa = aku ? pemain.nama : tx(siapa0);
    d.classList.toggle('kisah', !siapa0); $('nama').textContent = siapa; const w = aku ? potret('_aku', lookPemain()) : siapa0 ? potret(peran(siapa0)) : ''; w ? $('wajah').src = w : $('wajah').removeAttribute('src'); kait.bicara && kait.bicara(aku ? '{N}' : peran(siapa0), rasa, isi, op);
    if (lewati) continue;
    await new Promise(ok => {
      const K = $('kata'); let i = 0, t = 0, jalan = true; K.textContent = ''; const ketik = setInterval(() => { i = Math.min(isi.length, i + 2); K.textContent = isi.slice(0, i); if (++t % 3 === 0) efek('ketik'); if (i >= isi.length) { clearInterval(ketik); jalan = false; } }, 26);
      const lepas = tangkap(e => { if (['Enter', ' ', 'e', 'E'].includes(e.key)) { if (!e.repeat) maju(); } else if (e.key === 'Escape') lompat(); });
      const beres = () => { clearInterval(ketik); lepas(); d.onclick = null; ok(); }; const maju = () => { if (jalan) { i = isi.length; K.textContent = isi; clearInterval(ketik); jalan = false; } else { efek('pilih'); beres(); } }; const lompat = () => { lewati = true; beres(); };
      d.onclick = e => e.target.id === 'lewati' ? lompat() : maju();
    });
  }
  d.hidden = true; if (!op.tahan && kait.selesai) kait.selesai();
}

// ---------------------------------------------------------------- menu & hasil
export function menu(judul, opsi, info = [], op = {}) {
  opsi = opsi.filter(Boolean); return new Promise(ok => {
    const daftar = el('div', { kelas: 'pilih' }), tomb = []; let kena = -1; const pilih = v => { lepas(); tutup(); efek(v == null ? 'pilih' : 'ok'); ok(v); };
    opsi.forEach(([t, v, bisa = true], i) => { const b = el('button', { disabled: !bisa, onclick: () => pilih(v) }, el('kbd', { teks: i + 1 }), el('span', { teks: tx(t) })); daftar.append(b); tomb.push(b); });
    if (!op.wajib) { const b = el('button', { kelas: 'batal', onclick: () => pilih(null) }, el('kbd', { teks: 'Esc' }), el('span', { teks: op.batal || 'Batal' })); daftar.append(b); tomb.push(b); }
    const k = el('section', { kelas: 'kartu', role: 'dialog', 'aria-modal': 'true', 'aria-label': tx(judul) }, el('h2', { teks: tx(judul) }), el('div', { kelas: 'info' }, ...info.filter(Boolean).map(s => el('p', { teks: tx(s) }))), daftar), tutup = lapis(k);
    const geser = a => { for (let n = 0; n < tomb.length; n++) { kena = (kena + a + tomb.length) % tomb.length; if (!tomb[kena].disabled) break; } tomb.forEach((b, i) => b.classList.toggle('kena', i === kena)); tomb[kena].focus({ preventScroll: true }); tomb[kena].scrollIntoView({ block: 'nearest' }); efek('pilih'); };
    const lepas = tangkap(e => { if (e.key === 'Escape') { if (!op.wajib) pilih(null); } else if (e.key === 'ArrowDown' || e.key === 's') geser(1); else if (e.key === 'ArrowUp' || e.key === 'w') geser(-1); else if (e.key === 'Tab') geser(e.shiftKey ? -1 : 1); else if (/^[1-9]$/.test(e.key)) { const b = tomb[+e.key - 1]; if (b && !b.disabled && +e.key <= opsi.length) b.click(); } else if (e.key === 'Enter' || e.key === ' ') { if (kena >= 0 && !e.repeat) tomb[kena].click(); } });
  });
}
export function hasil(judul, baris, bagus = true) {
  efek(bagus ? 'menang' : 'buruk'); return new Promise(ok => { const b = el('button', { kelas: 'utama', teks: 'Lanjut', onclick: () => { lepas(); tutup(); ok(); } }); const k = el('section', { kelas: 'kartu hasil' + (bagus ? '' : ' buruk'), role: 'dialog', 'aria-modal': 'true' }, el('h2', { teks: tx(judul) }), el('ul', {}, ...baris.filter(Boolean).map(s => el('li', { teks: tx(s) }))), b), tutup = lapis(k), mulai = performance.now(); const lepas = tangkap(e => { if (['Enter', ' ', 'Escape', 'e', 'E'].includes(e.key) && performance.now() - mulai > 350 && !e.repeat) b.click(); }); });
}
