// Renders a PDF with the same engine code the page uses, in Node.
// Usage: npm install && node tests/engine.test.mjs [file.pdf]
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { createCanvas } from '@napi-rs/canvas';
import * as pdfjs from 'pdfjs-dist/legacy/build/pdf.mjs';

const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const src = html.split('/*ENGINE*/')[1].split('/*END*/')[0];
const Engine = new Function(src + '; return Engine;')();
const env = {
  maxPx: 16000000, maxDim: 16384, // the phone-safe budget
  canvas: (w, h) => createCanvas(w, h),
  encode: async (c, type, q) => { const buf = await c.encode(type === 'image/png' ? 'png' : 'jpeg', Math.round(q * 100)); return { size: buf.length, buf }; },
  free: () => {}
};
const file = process.argv[2] || new URL('../samples/synthetic-plan-set.pdf', import.meta.url).pathname;
const doc = await pdfjs.getDocument({ data: new Uint8Array(fs.readFileSync(file)), isEvalSupported: false }).promise;
const cap = 8 * 1048576, files = [];
for (let n = 1; n <= doc.numPages; n++) {
  const page = await doc.getPage(n);
  const v = page.getViewport({ scale: 1 });
  for (const reg of Engine.regions(4, v.width, v.height)) {
    const c = await Engine.renderRegion(env, page, reg.r, 6000);
    const e = await Engine.encode(env, c, 'image/jpeg', 0.85, cap);
    assert.ok(e.blob.size <= cap, 'image is under the cap');
    assert.ok(e.w * e.h <= env.maxPx, 'image fits the pixel budget');
    const name = Engine.outName('sample', n, doc.numPages, reg.tag, 'jpg');
    files.push({ name, size: e.blob.size, crc: Engine.crc32(e.blob.buf), data: e.blob.buf });
    console.log(name, `${e.w}x${e.h}`, (e.blob.size / 1048576).toFixed(2) + ' MB');
  }
}
fs.mkdirSync('out', { recursive: true });
fs.writeFileSync('out/sample-images.zip', Buffer.concat(Engine.zipParts(files).map(p => Buffer.from(p))));
console.log('ok:', files.length, 'images, zip in out/sample-images.zip');
