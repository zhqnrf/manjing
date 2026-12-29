// Rakit web3d/src + three.js + musik menjadi satu berkas: web3d/dist/Manjing3D.html (bisa dibuka tanpa internet)
import fs from 'fs'; import { build } from 'esbuild';
const r = await build({ entryPoints: ['src/main.js'], bundle: true, minify: !process.argv.includes('--dev'), format: 'iife', target: ['es2020'], write: false, loader: { '.json': 'json' }, charset: 'utf8', legalComments: 'none' });
const js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const huruf = 'node_modules/@fontsource-variable/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2';
const b64 = f => fs.readFileSync(f).toString('base64');
const musik = Object.fromEntries(fs.readdirSync('audio').map(f => [f.replace('musik_', '').replace('.mp3', ''), b64('audio/' + f)]));
let html = fs.readFileSync('src/index.html', 'utf8');
const ganti = (a, b) => { html = html.replace(a, () => b); };
ganti('/*CSS*/', fs.readFileSync('src/gaya.css', 'utf8').replace('HURUF', 'data:font/woff2;base64,' + b64(huruf)));
ganti('/*IKON*/', 'data:image/png;base64,' + b64('../assets/icon.png'));
ganti('/*MUSIK*/', 'window.MUSIK=' + JSON.stringify(musik)); ganti('/*JS*/', js);
fs.mkdirSync('dist', { recursive: true }); fs.writeFileSync('dist/Manjing3D.html', html);
console.log('dist/Manjing3D.html', (html.length / 1048576).toFixed(2), 'MB; js', (js.length / 1024 | 0), 'KB');
