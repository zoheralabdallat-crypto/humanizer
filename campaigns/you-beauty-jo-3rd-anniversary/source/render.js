// Renders engine.html frame by frame and pipes the frames into ffmpeg.
// Usage:
//   node render.js video <mode> <guide 0|1> <out.mp4> [start] [end]
//   node render.js still <mode> <guide 0|1> <out.png> <time> [safe 0|1]
//   node render.js overlay <textId> <out.png> [reel|story]
//   node render.js alpha <reel|story> <out.mov> <start> <end>   graphics-only layer with alpha
//   node render.js asset <medallion|reply> <out.png>
//   node render.js alpha4 <out.mov> <bpm> <off> <dur>      4-year reel graphics layer (engine4.html)
//   node render.js still4 <out.png> <time> <bpm> <off>      one preview frame of engine4.html on a dark backdrop
//   node render.js alpha5 <out.mov> <dur> [story]          4-year script video graphics layer (engine5.html); story = 15 s Story cut
//   node render.js still5 <out.png> <time,time,...>          preview frames of engine5.html on a dark backdrop
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

const FPS = 30;
const ENGINE = 'file://' + path.join(__dirname, 'engine.html');
const ENGINE4 = 'file://' + path.join(__dirname, 'engine4.html');
const ENGINE5 = 'file://' + path.join(__dirname, 'engine5.html');

async function open(query, engine) {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto((engine || ENGINE) + '?' + query);
  await page.evaluate(() => window.ready);
  return { browser, page };
}

async function video(mode, guide, out, start, end) {
  const { browser, page } = await open(`mode=${mode}&guide=${guide}`);
  const dur = await page.evaluate(() => window.CFG_DUR);
  const t0 = start ?? 0, t1 = end ?? dur;
  const frames = Math.round((t1 - t0) * FPS);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart',
    '-r', String(FPS), out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const stage = await page.$('#stage');
  for (let f = 0; f < frames; f++) {
    const t = t0 + f / FPS;
    await page.evaluate(t => window.renderAt(t), t);
    const buf = await stage.screenshot({ type: 'jpeg', quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`${out}: ${f}/${frames}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
}

async function still(mode, guide, out, t, safe) {
  const { browser, page } = await open(`mode=${mode}&guide=${guide}&safe=${safe || 0}`);
  await page.evaluate(t => window.renderAt(t), Number(t));
  await (await page.$('#stage')).screenshot({ path: out });
  await browser.close();
}

async function overlay(id, out, src) {
  const { browser, page } = await open(`mode=overlay&id=${id}&src=${src || 'reel'}`);
  await page.evaluate(() => window.renderAt(0));
  await (await page.$('#stage')).screenshot({ path: out, omitBackground: true });
  await browser.close();
}

async function alpha(src, out, start, end, engine) {
  const { browser, page } = await open(src, engine);
  const frames = Math.round((end - start) * FPS);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-c:v', 'png', '-pix_fmt', 'rgba', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const stage = await page.$('#stage');
  for (let f = 0; f < frames; f++) {
    await page.evaluate(t => window.renderAt(t), start + f / FPS);
    const buf = await stage.screenshot({ type: 'png', omitBackground: true });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`${out}: ${f}/${frames}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
}

async function still4(out, t, bpm, off) {
  const { browser, page } = await open(`bpm=${bpm}&off=${off}&bg=1`, ENGINE4);
  await page.evaluate(t => window.renderAt(t), t);
  await (await page.$('#stage')).screenshot({ path: out });
  await browser.close();
}

async function still5(out, times) {
  const { browser, page } = await open('bg=1', ENGINE5);
  for (const t of times) {
    await page.evaluate(t => window.renderAt(t), t);
    await (await page.$('#stage')).screenshot({ path: times.length > 1 ? out.replace(/\.png$/, `_${t.toFixed(2)}.png`) : out });
  }
  await browser.close();
}

async function asset(mode, out) {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'assets.html') + '?mode=' + mode);
  await page.evaluate(() => window.ready);
  await (await page.$('#stage')).screenshot({ path: out, omitBackground: true });
  await browser.close();
}

const [cmd, ...a] = process.argv.slice(2);
const run = cmd === 'video' ? video(a[0], a[1], a[2], a[3] && Number(a[3]), a[4] && Number(a[4]))
  : cmd === 'still' ? still(a[0], a[1], a[2], a[3], a[4])
  : cmd === 'overlay' ? overlay(a[0], a[1], a[2])
  : cmd === 'alpha' ? alpha(`mode=final&src=${a[0]}`, a[1], Number(a[2]), Number(a[3]))
  : cmd === 'alpha4' ? alpha(`bpm=${a[1]}&off=${a[2]}`, a[0], 0, Number(a[3]), ENGINE4)
  : cmd === 'still4' ? still4(a[0], Number(a[1]), a[2], a[3])
  : cmd === 'alpha5' ? alpha(a[2] === 'story' ? 'cut=story' : '', a[0], 0, Number(a[1]), ENGINE5)
  : cmd === 'still5' ? still5(a[0], a[1].split(',').map(Number))
  : cmd === 'asset' ? asset(a[0], a[1])
  : Promise.reject(new Error('unknown command'));
run.catch(e => { console.error(e); process.exit(1); });
