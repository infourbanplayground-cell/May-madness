// node ops/openroad/render.mjs <scenes.json> <name> <out.png> [scale] [spp]
import { chromium } from 'playwright'; import fs from 'node:fs'; import path from 'node:path';
const D = path.dirname(new URL(import.meta.url).pathname); const [f, name, out, sc = '1', spp = '3'] = process.argv.slice(2);
const S = JSON.parse(fs.readFileSync(f))[name];
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); await p.setContent('<canvas id=g></canvas>'); p.on('pageerror', e => { console.error(String(e)); process.exit(1); });
const url = await p.evaluate(async ({ S, src, sc, spp }) => {
  const W = Math.round(S.w * sc), H = Math.round(S.h * sc), TH = Math.max(16, Math.round(48 * 1)), cv = document.getElementById('g'); cv.width = W; cv.height = TH;
  const g = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }); if (!g) throw new Error('no webgl2');
  const sh = (t, s) => { const x = g.createShader(t); g.shaderSource(x, s); g.compileShader(x); if (!g.getShaderParameter(x, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(x)); return x; };
  const P = g.createProgram(); g.attachShader(P, sh(g.VERTEX_SHADER, '#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0,1);}')); g.attachShader(P, sh(g.FRAGMENT_SHADER, src)); g.linkProgram(P); if (!g.getProgramParameter(P, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(P)); g.useProgram(P);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(P, 0, 'a'); g.vertexAttribPointer(g.getAttribLocation(P, 'a'), 2, g.FLOAT, false, 0, 0);
  const u = n => g.getUniformLocation(P, n), nv = v => { const l = Math.hypot(...v); return v.map(x => x / l); };
  g.uniform3fv(u('uRo'), S.ro); g.uniform3fv(u('uTa'), S.ta); g.uniform3fv(u('uUp'), S.up || [0, 1, 0]); g.uniform1f(u('uFov'), S.fov * Math.PI / 180); g.uniform1f(u('uCurve'), S.curve ?? 0); g.uniform1f(u('uHalf'), S.half ?? 4.2); g.uniform1f(u('uDune'), S.dune ?? 1); g.uniform1f(u('uHaze'), S.haze ?? .003); g.uniform1f(u('uSeed'), S.seed ?? 0); g.uniform3fv(u('uSun'), nv(S.sun)); g.uniform1i(u('uLanes'), S.lanes ?? 1);
  g.uniform1i(u('uN'), S.cars.length); g.uniform4fv(u('uCar'), S.cars.flatMap(c => [c[0], c[1], (c[2] || 0), c[4] || 0]).concat(Array(48).fill(0)).slice(0, 48)); g.uniform3fv(u('uCol'), S.cars.flatMap(c => c[3]).concat(Array(36).fill(0)).slice(0, 36));
  const tx = g.createTexture(); g.bindTexture(g.TEXTURE_2D, tx); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true);
  if (S.paint) { const i = new Image(); i.src = S.paint.src; await i.decode(); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, i); g.uniform4fv(u('uPaintBox'), S.paint.box); } else { g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, 1, 1, 0, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4)); g.uniform4f(u('uPaintBox'), 0, 0, 0, 0); }
  for (const [a, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, a, v);
  const o = document.createElement('canvas'); o.width = W; o.height = H; const c = o.getContext('2d'); const J = [[.17, -.33], [-.33, .0], [.33, .33], [0, 0]]; g.uniform2f(u('uRes'), W, H); const px = new Uint8Array(W * TH * 4), ac = new Float32Array(W * TH * 4);
  for (let y = 0; y < H; y += TH) { ac.fill(0); for (let k = 0; k < spp; k++) { g.uniform2f(u('uOff'), 0, y); g.uniform2f(u('uJit'), ...(spp > 1 ? J[k] : [0, 0])); g.drawArrays(g.TRIANGLES, 0, 3); g.readPixels(0, 0, W, TH, g.RGBA, g.UNSIGNED_BYTE, px); for (let i = 0; i < px.length; i++) ac[i] += px[i]; }
    const im = c.createImageData(W, TH); for (let r = 0; r < TH; r++) for (let i = 0; i < W * 4; i++) im.data[(TH - 1 - r) * W * 4 + i] = ac[r * W * 4 + i] / spp; c.putImageData(im, 0, H - y - TH); await new Promise(r => setTimeout(r)); }
  return o.toDataURL('image/png'); }, { S, src: fs.readFileSync(D + '/scene.frag', 'utf8'), sc: +sc, spp: +spp });
fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64')); await b.close();
