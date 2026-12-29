// Ubah assets/musik_*.wav menjadi mp3 kecil di web3d/audio (sekali jalan; berkas yang sudah ada dilewati)
import fs from 'fs'; import * as lj from '@breezystack/lamejs';
const Mp3 = lj.Mp3Encoder ?? lj.default.Mp3Encoder;
fs.mkdirSync('audio', { recursive: true });
for (const f of fs.readdirSync('../assets').filter(f => f.startsWith('musik_') && f.endsWith('.wav'))) {
  const out = 'audio/' + f.replace('.wav', '.mp3'); if (fs.existsSync(out)) continue;
  const b = fs.readFileSync('../assets/' + f), ch = b.readUInt16LE(22), sr = b.readUInt32LE(24), bit = b.readUInt16LE(34);
  let p = 12; while (b.toString('ascii', p, p + 4) !== 'data') p += 8 + b.readUInt32LE(p + 4);
  const n = Math.floor(Math.min(b.readUInt32LE(p + 4), b.length - p - 8) / (ch * bit / 8)), m = new Int16Array(n);
  for (let i = 0; i < n; i++) { let s = 0; for (let c = 0; c < ch; c++) s += b.readInt16LE(p + 8 + (i * ch + c) * 2); m[i] = s / ch; }
  const e = new Mp3(1, sr, 56), o = [];
  for (let i = 0; i < n; i += 1152) o.push(Buffer.from(e.encodeBuffer(m.subarray(i, i + 1152))));
  o.push(Buffer.from(e.flush())); fs.writeFileSync(out, Buffer.concat(o));
  console.log(out, sr, ch, bit, (n / sr).toFixed(0) + 's', (fs.statSync(out).size / 1024 | 0) + 'KB');
}
