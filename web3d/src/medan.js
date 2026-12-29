// Medan: tanah, pantai, jalan, laut, langit, cahaya siang-malam.
import * as THREE from 'three';
import { D, T, MW, MH, AIR, TANAH, JALAN, TROTOAR, SETAPAK, SAWAH, DERMAGA, RUMPUT, GANG, jenis, Tukang, warna, lerp, clamp, halus, hashXY } from './alat.js';

export const LAUT = -.62;
const NV = MW + 1;
const H = new Float32Array(NV * (MH + 1));
const dAir = new Uint8Array(MW * MH), dDarat = new Uint8Array(MW * MH), dDatar = new Uint8Array(MW * MH);

function sebar(out, sumber) {
  out.fill(255); const q = [];
  for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) if (sumber(x, y)) { out[y * MW + x] = 0; q.push(x, y); }
  for (let i = 0; i < q.length; i += 2) { const x = q[i], y = q[i + 1], d = out[y * MW + x]; if (d > 60) continue; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]) { const X = x + a, Y = y + b; if (X < 0 || Y < 0 || X >= MW || Y >= MH) continue; if (out[Y * MW + X] === 255) { out[Y * MW + X] = d + 1; q.push(X, Y); } } }
}
const derau = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), u = halus(0, 1, x - xi), v = halus(0, 1, y - yi); return lerp(lerp(hashXY(xi, yi), hashXY(xi + 1, yi), u), lerp(hashXY(xi, yi + 1), hashXY(xi + 1, yi + 1), u), v); };
export const fbm = (x, y) => derau(x, y) * .55 + derau(x * 2.1 + 7, y * 2.1 + 3) * .3 + derau(x * 4.3 + 1, y * 4.3 + 9) * .15;
const diDaerah = (x, y) => { for (const k in D.daerah) { const r = D.daerah[k]; if (x >= r[0] - 1 && x < r[0] + r[2] + 1 && y >= r[1] - 1 && y < r[1] + r[3] + 1) return true; } return false; };

export function siapkanMedan() {
  sebar(dAir, (x, y) => jenis(x, y) === AIR); sebar(dDarat, (x, y) => jenis(x, y) !== AIR);
  sebar(dDatar, (x, y) => { const k = jenis(x, y); return (k !== TANAH && k !== AIR) || (k === TANAH && diDaerah(x, y)); });
  for (let y = 0; y <= MH; y++) for (let x = 0; x <= MW; x++) {
    let bangun = false, a = 255, l = 255, f = 255;
    for (const [i, j] of [[x, y], [x - 1, y], [x, y - 1], [x - 1, y - 1]]) {
      if (i < 0 || j < 0 || i >= MW || j >= MH) { a = 0; continue; }
      const k = jenis(i, j), n = j * MW + i; if (k !== AIR && k !== TANAH && k !== RUMPUT) bangun = true;
      a = Math.min(a, dAir[n]); l = Math.min(l, dDarat[n]); f = Math.min(f, dDatar[n]);
    }
    let h;
    if (bangun) h = 0; else if (l > 0) h = -1.3 - Math.min(l, 6) * .75; else if (a === 0) h = -1.0; else if (a === 1) h = -.14; else h = 0;
    if (h === 0 && !bangun) { const d = Math.min(a, f); h = halus(2, 11, d) * (fbm(x * .11, y * .11) * 11 - 1.5) + halus(1, 4, d) * derau(x * .5, y * .5) * .5; if (h < 0) h = 0; }
    H[y * NV + x] = h;
  }
}
const angkat = [0, 0, 0, .13, .02, -.12, .22, .05, .06];
export function tinggiTanah(wx, wz) {
  const fx = wx / T, fz = wz / T, x = Math.floor(fx), y = Math.floor(fz); if (x < 0 || y < 0 || x >= MW || y >= MH) return -4;
  const u = fx - x, v = fz - y, a = H[y * NV + x], b = H[y * NV + x + 1], c = H[(y + 1) * NV + x], d = H[(y + 1) * NV + x + 1];
  const h = v > u ? a + (c - a) * v + (d - c) * u : a + (b - a) * u + (d - b) * v;
  return h + angkat[jenis(x, y)];
}
export const jarakAir = (x, y) => (x < 0 || y < 0 || x >= MW || y >= MH) ? 0 : dAir[y * MW + x];
export const jarakDatar = (x, y) => (x < 0 || y < 0 || x >= MW || y >= MH) ? 0 : dDatar[y * MW + x];

const BAHAN = ['rumput', 'rumput', 'aspal', 'trotoar', 'tanah', 'lumpur', 'papan', 'rumput', 'gang'];
const UVK = { rumput: 9, aspal: 9, trotoar: 3, tanah: 9, lumpur: 6, papan: 3, gang: 3 };
const PASIR = warna('#ecd9ab'), HIJAU = [warna('#93a765'), warna('#a8b474'), warna('#80985a'), warna('#b8b47c')], DASAR = warna('#8fb8a4'), BATU = warna('#8d9488'), HUTAN = warna('#748a54'), TAMAN = warna('#9cb56c');
const campur = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
function warnaTanah(x, y, k) {
  const h = H[y * NV + x]; let a = 255, l = 255;
  for (const [i, j] of [[x, y], [x - 1, y], [x, y - 1], [x - 1, y - 1]]) if (i >= 0 && j >= 0 && i < MW && j < MH) { a = Math.min(a, dAir[j * MW + i]); l = Math.min(l, dDarat[j * MW + i]); }
  if (l > 0 || h < -1.05) return campur(PASIR, DASAR, clamp(-h / 3, 0, 1));
  const n = fbm(x * .13, y * .13), m = fbm(x * .4 + 30, y * .4);
  let c = campur(campur(HIJAU[0], HIJAU[1], n * 1.4 - .2), m > .5 ? HIJAU[2] : HIJAU[3], Math.abs(m - .5) * 1.6);
  if (h > 1.5) c = campur(c, HUTAN, clamp((h - 1.5) / 6, 0, .7));
  if (k === RUMPUT) c = campur(c, TAMAN, .75);
  if (a <= 3 && k === TANAH) c = campur(PASIR, c, a <= 1 ? 0 : a === 2 ? .3 : .8);
  return c;
}

export function bangunMedan(grup, bahan, PET) {
  const nrm = new THREE.Vector3();
  for (const [cx, cy, g] of grup) {
    const t = new Tukang();
    for (let y = cy * PET; y < Math.min(MH, (cy + 1) * PET); y++) for (let x = cx * PET; x < Math.min(MW, (cx + 1) * PET); x++) {
      const k = jenis(x, y); if (k === AIR && dDarat[y * MW + x] > 6) continue;
      const m = BAHAN[k], o = t.isi(m), up = angkat[k], q = UVK[m], id = [];
      const jenisRumput = m === 'rumput';
      for (const [i, j] of [[0, 1], [1, 1], [1, 0], [0, 0]]) {
        const X = x + i, Y = y + j, h = H[Y * NV + X];
        const hx = H[Y * NV + Math.max(0, X - 1)] - H[Y * NV + Math.min(MW, X + 1)], hy = H[Math.max(0, Y - 1) * NV + X] - H[Math.min(MH, Y + 1) * NV + X];
        if (jenisRumput) nrm.set(hx, 2 * T, hy).normalize(); else nrm.set(0, 1, 0);
        let c; if (jenisRumput) c = warnaTanah(X, Y, k); else { const v = .9 + fbm(X * .3, Y * .3) * .22; c = [v, v, v]; if (k === GANG) c = [v * .62, v * .6, v * .6]; if (k === DERMAGA) c = [v * .78, v * .6, v * .44]; }
        id.push(t.titik(o, X * T, h + up, Y * T, nrm.x, nrm.y, nrm.z, X * T / q, -Y * T / q, c));
      }
      const [a, b, c, d] = id; o.i.push(a, b, d, b, c, d);
      // bibir jalan & tepi dermaga
      if (up > .01 || k === JALAN || k === SETAPAK) for (const [i, j, p1, p2] of [[0, 1, [0, 1], [1, 1]], [0, -1, [1, 0], [0, 0]], [1, 0, [1, 1], [1, 0]], [-1, 0, [0, 0], [0, 1]]]) {
        const kk = jenis(x + i, y + j); if (kk === k || (angkat[kk] >= up && kk !== AIR)) continue;
        const dalam = kk === AIR ? 1.6 : up + .1, A = [(x + p1[0]) * T, up, (y + p1[1]) * T], Bq = [(x + p2[0]) * T, up, (y + p2[1]) * T];
        if (k === TROTOAR && kk === JALAN) {     // kanstin belang + bibir atas
          for (let e = 0; e < 3; e++) { const f = e / 3, h = (e + 1) / 3, P = u => [lerp(A[0], Bq[0], u), lerp(A[2], Bq[2], u)], [ax, az] = P(f), [bx, bz] = P(h), w = (Math.round(x * 3 + y * 3) + e) % 2 ? '#e8e5db' : '#34363a', dx = i * .06, dz = j * .06, mx = -i * .2, mz = -j * .2; t.segi('cat', [ax + dx, up - dalam, az + dz], [bx + dx, up - dalam, bz + dz], [bx, up + .035, bz], [ax, up + .035, az], w); t.segi('cat', [ax, up + .035, az], [bx, up + .035, bz], [bx + mx, up + .035, bz + mz], [ax + mx, up + .035, az + mz], w); t.segi('cat', [bx + mx, up, bz + mz], [ax + mx, up, az + mz], [ax + mx, up + .035, az + mz], [bx + mx, up + .035, bz + mz], '#8f8b82'); }
          if (hashXY(x * 3, y * 7) < .16) { const X0 = (x + .5) * T + i * 1.72, Z0 = (y + .5) * T + j * 1.72; t.kotak('cat', X0, .008, Z0, i ? .34 : 1, .014, i ? 1 : .34, '#26282b'); for (let e = 0; e < 7; e++) t.kotak('besi', X0 + (i ? 0 : -.42 + e * .14), .02, Z0 + (i ? -.42 + e * .14 : 0), i ? .32 : .05, .014, i ? .05 : .32, '#6d7277'); }
          continue;
        }
        t.segi(k === DERMAGA ? 'kayu' : 'cat', [A[0], up - dalam, A[2]], [Bq[0], up - dalam, Bq[2]], Bq, A, k === DERMAGA ? '#8a6a48' : kk === AIR ? '#8d9488' : '#cfcac0');
      }
      if (k === DERMAGA && (x + y) % 2 === 0) t.tabung('kayu', (x + .5) * T, -4, (y + .5) * T, .22, 4.2, 6, '#6a4c33');
      if (k === SAWAH) t.segi('airTenang', [x * T, -.04, (y + 1) * T], [(x + 1) * T, -.04, (y + 1) * T], [(x + 1) * T, -.04, y * T], [x * T, -.04, y * T], '#ffffff');
      // marka jalan
      if (k === JALAN) {
        const datar = jenis(x - 1, y) === JALAN && jenis(x + 1, y) === JALAN, tegak = jenis(x, y - 1) === JALAN && jenis(x, y + 1) === JALAN;
        const marka = (x0, z0, w, d, c = '#e9e4d2') => t.segi('cat', [x0, .03, z0 + d], [x0 + w, .03, z0 + d], [x0 + w, .03, z0], [x0, .03, z0], c);
        if (hashXY(x * 11 + 2, y * 5 + 8) < .045) { const X0 = (x + .5) * T, Z0 = (y + .35) * T; t.putar('besi', X0, .012, Z0, [[.46, 0], [.46, .016], [.4, .018], [.39, .01], [0, .012]], 20, '#565a5e'); for (let e = -2; e <= 2; e++) t.kotak('besi', X0 + e * .13, .02, Z0, .05, .01, .6 - Math.abs(e) * .1, '#777c80'); }
        if (datar && jenis(x, y + 1) === JALAN && jenis(x, y - 1) !== JALAN) { marka(x * T + .5, (y + 1) * T - .07, 1.7, .14, '#f1dc8a'); }
        if (datar && jenis(x, y - 1) !== JALAN) marka(x * T, y * T + .16, T, .1);
        if (datar && jenis(x, y + 1) !== JALAN) marka(x * T, (y + 1) * T - .26, T, .1);
        if (!datar && tegak && jenis(x + 1, y) === JALAN && jenis(x - 1, y) !== JALAN && y % 2) marka((x + 1) * T - .07, y * T + .5, .14, 1.7, '#f1dc8a');
      }
    }
    // zebra di depan pintu gedung besar
    for (const b of D.gedung) if (Math.floor(b.door[0] / PET) === cx && Math.floor(b.door[1] / PET) === cy && ['mall', 'stasiun', 'masjid', 'karir', 'klinik'].includes(b.type) && jenis(b.door[0], b.door[1] + 2) === JALAN) {
      for (let i = 0; i < 6; i++) { const z0 = (b.door[1] + 2) * T + .35 + i * .92, x0 = b.door[0] * T; t.segi('cat', [x0, .035, z0 + .5], [x0 + T, .035, z0 + .5], [x0 + T, .035, z0], [x0, .035, z0], '#f4f1e6'); }
    }
    const gr = t.jadi(bahan, { diam: true, bayang: false }); g.add(gr);
  }
}

// ------------------------------------------------------------------ laut
export function buatLaut(U) {
  const px = new Uint8Array(MW * MH * 4);
  for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) { const n = y * MW + x, i = ((MH - 1 - y) * MW + x) * 4; const d = dDarat[n]; px[i] = Math.min(255, d * 14); px[i + 3] = 255; }
  const tx = new THREE.DataTexture(px, MW, MH); tx.magFilter = tx.minFilter = THREE.LinearFilter; tx.needsUpdate = true;
  const mat = new THREE.ShaderMaterial({
    transparent: true, uniforms: { ...U, peta: { value: tx } },
    vertexShader: `varying vec3 vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `precision highp float; varying vec3 vP; uniform sampler2D peta; uniform float t; uniform vec3 matahari,warnaSurya,langitAtas,cakrawala,kabut; uniform float kabutDekat,kabutJauh,terang;
    float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    float ombak(vec2 p){return n(p*.35+vec2(t*.35,t*.2))*.6+n(p*.9-vec2(t*.5,-t*.3))*.3+n(p*2.3+vec2(t*.7,t*.6))*.12;}
    void main(){ vec2 p=vP.xz; vec2 uv=vec2(p.x/${(MW * T).toFixed(1)},1.-p.y/${(MH * T).toFixed(1)}); float jr=length(cameraPosition-vP);
      float d=(uv.x<0.||uv.y<0.||uv.x>1.||uv.y>1.)?1.:texture2D(peta,uv).r*255./14./18.;
      float e=.25; float o=ombak(p); float k=clamp(1.-jr/220.,0.05,1.); vec3 N=normalize(vec3((o-ombak(p+vec2(e,0)))*1.5*k,1.,(o-ombak(p+vec2(0,e)))*1.5*k)); vec3 V=normalize(cameraPosition-vP);
      float fr=pow(1.-max(dot(N,V),0.),4.)*.75+.05; vec3 dangkal=vec3(.10,.50,.50),dalam=vec3(.012,.13,.24); vec3 c=mix(dangkal,dalam,smoothstep(.04,.6,d))*terang; vec3 R=reflect(-V,N); vec3 lg=mix(cakrawala,langitAtas,clamp(R.y*1.6,0.,1.)); c=mix(c,lg,fr);
      float s=pow(max(dot(N,normalize(V+matahari)),0.),220.); c+=warnaSurya*s*1.6;
      float tepi=1.-smoothstep(.0,.085,d+(o-.5)*.05+sin(t*.8+p.x*.05)*.012); float buih=tepi*smoothstep(.35,.62,n(p*1.3+t*.3)+tepi*.3); c=mix(c,vec3(.95)*terang,buih*.75); c+=smoothstep(.72,.8,o)*.06*terang*k;
      float a=mix(.72,1.,smoothstep(.02,.22,d)); a=max(a,buih); float f=smoothstep(kabutDekat,kabutJauh,jr); gl_FragColor=vec4(mix(c,kabut,f),max(a,f));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(5000, 4000).rotateX(-Math.PI / 2), mat); m.position.set(MW * T / 2, LAUT, MH * T / 2); m.renderOrder = 2; return m;
}

// ------------------------------------------------------------------ langit & waktu
const K = [
  { jam: 0, atas: '#5fa6dc', cak: '#ffe3bd', surya: '#ffd6a0', kuat: 3.7, langit: '#cfe3f6', bumi: '#c2b8a4', hemi: 2.05, tinggi: 36, arah: 38, malam: 0, awan: 1 },
  { jam: 1, atas: '#2f86d6', cak: '#cfe9f6', surya: '#fff0d6', kuat: 3.9, langit: '#cfe5fb', bumi: '#c0b9a6', hemi: 2.15, tinggi: 58, arah: 20, malam: 0, awan: 1 },
  { jam: 2, atas: '#4a78b4', cak: '#ffb67c', surya: '#ffa257', kuat: 3.6, langit: '#dccbd8', bumi: '#b89c86', hemi: 1.85, tinggi: 20, arah: -58, malam: .3, awan: .95 },
  { jam: 3, atas: '#0a1533', cak: '#26406b', surya: '#9dbcff', kuat: 1.1, langit: '#7f9ad2', bumi: '#5a5f7a', hemi: 1.75, tinggi: 48, arah: -30, malam: 1, awan: .22 },
];
export class Langit {
  constructor(scene, tinggiKualitas) {
    this.U = { t: { value: 0 }, matahari: { value: new THREE.Vector3(0, 1, 0) }, warnaSurya: { value: new THREE.Color() }, langitAtas: { value: new THREE.Color() }, cakrawala: { value: new THREE.Color() }, kabut: { value: new THREE.Color() }, kabutDekat: { value: 60 }, kabutJauh: { value: 300 }, terang: { value: 1 }, malam: { value: 0 }, awan: { value: 1 } };
    this.surya = new THREE.DirectionalLight(0xffffff, 3); this.hemi = new THREE.HemisphereLight(0xffffff, 0x888866, 1.2); scene.add(this.surya, this.surya.target, this.hemi);
    const s = this.surya.shadow; this.surya.castShadow = true; s.camera.near = 1; s.camera.far = 260; s.bias = -.0006; s.normalBias = .05; this.setBayang(tinggiKualitas);
    scene.fog = new THREE.Fog(0xffffff, 60, 300); this.scene = scene;
    this.kubah = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 20), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: this.U,
      vertexShader: `varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`,
      fragmentShader: `precision highp float; varying vec3 vD; uniform float t,malam,awan; uniform vec3 matahari,warnaSurya,langitAtas,cakrawala;
      float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float fb(vec2 p){return n(p)*.5+n(p*2.03+3.)*.27+n(p*4.1+7.)*.15+n(p*8.3)*.08;}
      void main(){ vec3 d=normalize(vD); float y=max(d.y,0.); vec3 c=mix(cakrawala,langitAtas,pow(clamp(y*1.7,0.,1.),.62)); float m=max(dot(d,matahari),0.);
        c+=warnaSurya*(pow(m,350.)*mix(3.,.9,malam)+pow(m,14.)*.22*(1.-malam)+pow(m,60.)*.12); c+=warnaSurya*smoothstep(.9994,.9997,m)*2.;
        if(malam>.05&&d.y>0.){ vec2 q=vec2(atan(d.x,d.z)*70.,d.y*110.); float s=h(floor(q)); vec2 f=fract(q)-.5; c+=step(.985,s)*smoothstep(.22,0.,length(f))*(.6+.4*sin(t*2.+s*900.))*malam*1.1; }
        if(d.y>.02){ vec2 q=d.xz/(d.y+.12)*1.15+t*.006; float a=fb(q); float k=smoothstep(.50,.78,a)*smoothstep(.02,.22,d.y); float b=fb(q+matahari.xz*.12); vec3 w=mix(vec3(1.),cakrawala,.35)+warnaSurya*.12; w*=mix(1.06,.72,smoothstep(.45,.85,b)); c=mix(c,mix(w,langitAtas*1.9,1.-awan),k*.86); }
        float az=atan(d.x,d.z); vec2 lk=normalize(d.xz+1e-5); float g=.018+.05*n(lk*3.2+9.)+.028*n(lk*9.+4.)+.085*pow(max(0.,1.-abs(az-2.75)*4.4),1.25)+.07*pow(max(0.,1.-abs(az+2.5)*5.),1.2)+.06*pow(max(0.,1.-abs(az-1.2)*5.5),1.2);
        c=mix(c,mix(cakrawala,langitAtas*.75,.38),smoothstep(g+.004,g-.004,d.y)*.8*step(-.05,d.y)); if(d.y<0.)c=mix(c,cakrawala,.6);
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
    })); this.kubah.frustumCulled = false; this.kubah.renderOrder = -10; scene.add(this.kubah);
    this.jam = 0; this.w1 = new THREE.Color(); this.w2 = new THREE.Color(); this.arah = new THREE.Vector3();
  }
  setBayang(q) { const s = this.surya.shadow; const n = [0, 1024, 2048][q]; this.surya.castShadow = q > 0; const r = q === 2 ? 46 : 30; this.jangkau = r; s.camera.left = -r; s.camera.right = r; s.camera.top = r; s.camera.bottom = -r; s.camera.updateProjectionMatrix(); if (n && s.mapSize.x !== n) { s.mapSize.set(n, n); if (s.map) { s.map.dispose(); s.map = null; } } }
  atur(jam) {                              // jam 0..4 (pagi,siang,sore,malam, kembali pagi)
    const i = Math.floor(jam) % 4, a = K[i], b = K[(i + 1) % 4], f = halus(.35, 1, jam - Math.floor(jam)), U = this.U, c = (k, o) => o.copy(this.w1.set(a[k])).lerp(this.w2.set(b[k]), f), n = k => lerp(a[k], b[k], f);
    c('atas', U.langitAtas.value); c('cak', U.cakrawala.value); c('surya', U.warnaSurya.value); this.surya.color.copy(U.warnaSurya.value); this.surya.intensity = n('kuat'); c('langit', this.hemi.color); c('bumi', this.hemi.groundColor); this.hemi.intensity = n('hemi');
    const t = n('tinggi') * Math.PI / 180, z = n('arah') * Math.PI / 180; this.arah.set(Math.sin(z) * Math.cos(t), Math.sin(t), Math.cos(z) * Math.cos(t)).normalize(); U.matahari.value.copy(this.arah);
    this.malam = n('malam'); U.malam.value = this.malam; U.awan.value = n('awan'); U.terang.value = lerp(1, .22, this.malam);
    U.kabut.value.copy(U.cakrawala.value).lerp(U.langitAtas.value, .18); this.scene.fog.color.copy(U.kabut.value);
  }
  ikut(p, kam, dt) {
    this.U.t.value += dt; this.kubah.position.copy(kam.position); this.U.kabutDekat.value = this.scene.fog.near; this.U.kabutJauh.value = this.scene.fog.far;
    const s = this.jangkau * 2 / (this.surya.shadow.mapSize.x || 1024) * 4, x = Math.round(p.x / s) * s, z = Math.round(p.z / s) * s, y = Math.round(p.y); this.surya.target.position.set(x, y, z); this.surya.position.copy(this.arah).multiplyScalar(110).add(this.surya.target.position); this.surya.target.updateMatrixWorld();
  }
}
