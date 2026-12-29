// Server kecil untuk main lewat jaringan rumah (tablet buka alamat yang tertulis)
import http from 'http'; import fs from 'fs'; import os from 'os';
const port = +(process.env.PORT || 8123);
http.createServer((q, s) => { const p = q.url.split('?')[0]; if (p !== '/' && p !== '/Manjing3D.html') { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' }); fs.createReadStream(new URL('./dist/Manjing3D.html', import.meta.url)).pipe(s); }).listen(port, () => {
  console.log('Manjing 3D siap:'); console.log('  PC ini : http://localhost:' + port);
  for (const a of Object.values(os.networkInterfaces()).flat()) if (a.family === 'IPv4' && !a.internal) console.log('  Tablet : http://' + a.address + ':' + port);
});
