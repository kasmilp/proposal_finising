/**
 * Deterministic 1080x1920 (9:16 Mobile Portrait) 30 FPS 3D Video Renderer.
 *
 * Modes:
 *   node render_video_mobile.mjs --preview   -> Captures 8 mobile keyframe PNGs into previews_mobile/
 *   node render_video_mobile.mjs             -> Renders full 1080x1920 30 FPS MP4 with synced audio
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PREVIEW_ONLY = process.argv.includes('--preview');
const FPS = 30;
const WIDTH = 1080;
const HEIGHT = 1920;

const CHROME_CANDIDATES = [
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
];
const CHROME_EXE = CHROME_CANDIDATES.find((p) => fs.existsSync(p));
if (!CHROME_EXE) throw new Error('Chrome/Edge executable not found.');

const FFMPEG_EXE = path.resolve(
  __dirname,
  '..\\.venv\\Lib\\site-packages\\imageio_ffmpeg\\binaries\\ffmpeg-win-x86_64-v9.0.2.exe'
);
const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, 'audio', 'manifest.json'), 'utf-8'));

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.png': 'image/png',
  '.svg': 'image/svg+xml',
};

function startStaticServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = (req.url || '/').split('?')[0];
      const rel = cleanUrl === '/' ? 'sim_mobile.html' : cleanUrl.replace(/^\/+/, '');
      const full = path.join(__dirname, rel);
      if (!full.startsWith(__dirname) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
        res.writeHead(404); res.end('Not found'); return;
      }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(full).toLowerCase()] || 'application/octet-stream' });
      fs.createReadStream(full).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
  });
}

function httpGetJson(url) {
  return new Promise((resolve, reject) => {
    const req = http.get(url, (res) => {
      let body = '';
      res.on('data', (c) => { body += c; });
      res.on('end', () => { try { resolve(JSON.parse(body)); } catch (e) { reject(e); } });
    });
    req.on('error', reject);
    req.setTimeout(1500, () => req.destroy(new Error('timeout')));
  });
}

class CDPClient {
  constructor(wsUrl) { this.wsUrl = wsUrl; this.id = 0; this.pending = new Map(); this.events = new Map(); }
  connect() {
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(this.wsUrl);
      this.ws.addEventListener('open', () => resolve());
      this.ws.addEventListener('error', (err) => reject(err));
      this.ws.addEventListener('message', (ev) => {
        const msg = JSON.parse(ev.data);
        if (msg.id && this.pending.has(msg.id)) {
          const { res, rej } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) rej(new Error(msg.error.message)); else res(msg.result);
        } else if (msg.method && this.events.has(msg.method)) {
          this.events.get(msg.method).forEach((fn) => fn(msg.params));
        }
      });
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  on(method, fn) { if (!this.events.has(method)) this.events.set(method, []); this.events.get(method).push(fn); }
  close() { if (this.ws) this.ws.close(); }
}

async function launchChrome(cdpPort) {
  const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'sim3d-mob-'));
  const args = [
    '--headless=new', '--no-sandbox', '--disable-gpu-sandbox',
    '--disable-crash-reporter', '--disable-breakpad', '--disable-extensions',
    `--remote-debugging-port=${cdpPort}`, `--user-data-dir=${userDataDir}`,
    `--window-size=${WIDTH},${HEIGHT}`, '--force-device-scale-factor=1',
    '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
    '--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=angle',
    '--enable-unsafe-swiftshader', 'about:blank',
  ];
  const proc = spawn(CHROME_EXE, args, { stdio: ['ignore', 'pipe', 'pipe'] });
  let stderr = '';
  proc.stderr.on('data', (d) => { stderr += d.toString(); });
  for (let i = 0; i < 60; i++) {
    try {
      const targets = await httpGetJson(`http://127.0.0.1:${cdpPort}/json/list`);
      const page = targets.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (page) return { proc, wsUrl: page.webSocketDebuggerUrl, userDataDir };
    } catch {}
    await new Promise((r) => setTimeout(r, 200));
  }
  proc.kill();
  throw new Error(`Chrome CDP failed:\n${stderr.slice(-1000)}`);
}

async function main() {
  const { server, port } = await startStaticServer();
  const cdpPort = 9322 + Math.floor(Math.random() * 500);
  const { proc: chromeProc, wsUrl, userDataDir } = await launchChrome(cdpPort);
  const cdp = new CDPClient(wsUrl);
  await cdp.connect();

  try {
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: WIDTH, height: HEIGHT, deviceScaleFactor: 1, mobile: true,
    });
    await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__HEADLESS_CAPTURE__ = true;' });

    let loadResolve;
    const loadPromise = new Promise((r) => { loadResolve = r; });
    cdp.on('Page.loadEventFired', () => loadResolve());
    await cdp.send('Page.navigate', { url: `http://127.0.0.1:${port}/sim_mobile.html` });
    await loadPromise;

    for (let i = 0; i < 60; i++) {
      const check = await cdp.send('Runtime.evaluate', { expression: 'typeof window.renderAt === "function"', returnByValue: true });
      if (check.result?.value === true) break;
      await new Promise((r) => setTimeout(r, 100));
    }

    await cdp.send('Runtime.evaluate', { expression: `window.initTimeline(${JSON.stringify(manifest)});` });

    const previewsDir = path.join(__dirname, 'previews_mobile');
    fs.mkdirSync(previewsDir, { recursive: true });

    if (PREVIEW_ONLY) {
      console.log('Capturing 8 mobile 9:16 keyframe previews (1080x1920 PNG)...');
      for (const sc of manifest.scenes) {
        const sampleT = sc.start + sc.duration * 0.65;
        await cdp.send('Runtime.evaluate', { expression: `window.renderAt(${sampleT.toFixed(4)}); true;` });
        const shot = await cdp.send('Page.captureScreenshot', { format: 'png' });
        const outPng = path.join(previewsDir, `mobile_scene_${String(sc.scene).padStart(2, '0')}_${sc.id}.png`);
        fs.writeFileSync(outPng, Buffer.from(shot.data, 'base64'));
        console.log(`  Saved ${path.basename(outPng)} (t=${sampleT.toFixed(2)}s)`);
      }
      return;
    }

    const totalDur = manifest.total_duration;
    const totalFrames = Math.ceil(totalDur * FPS);
    const outMp4 = path.join(__dirname, 'Simulasi_3D_Adaptive_Load_Balancing_MultiWAN_HP_9x16.mp4');
    const masterWav = path.join(__dirname, 'audio', 'master_narration.wav');

    const ffArgs = [
      '-y', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-framerate', String(FPS), '-i', 'pipe:0',
      '-i', masterWav, '-map', '0:v:0', '-map', '1:a:0',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
      '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
      '-movflags', '+faststart', '-shortest', outMp4,
    ];

    console.log(`Rendering ${totalFrames} mobile frames (${totalDur.toFixed(2)}s @ ${FPS} FPS, ${WIDTH}x${HEIGHT})...`);
    const ff = spawn(FFMPEG_EXE, ffArgs, { stdio: ['pipe', 'inherit', 'pipe'] });
    let ffErr = '';
    ff.stderr.on('data', (d) => { ffErr += d.toString(); });

    const tStart = Date.now();
    const previewFrames = new Map();
    for (const sc of manifest.scenes) previewFrames.set(Math.round((sc.start + sc.duration * 0.68) * FPS), sc);

    for (let f = 0; f < totalFrames; f++) {
      const t = f / FPS;
      await cdp.send('Runtime.evaluate', { expression: `window.renderAt(${t.toFixed(5)}); true;` });
      const shot = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 96 });
      const buf = Buffer.from(shot.data, 'base64');

      if (previewFrames.has(f)) {
        const sc = previewFrames.get(f);
        fs.writeFileSync(path.join(previewsDir, `frame_mobile_${String(sc.scene).padStart(2, '0')}_${sc.id}.jpg`), buf);
      }
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));

      if ((f + 1) % 150 === 0 || f === totalFrames - 1) {
        const pct = (((f + 1) / totalFrames) * 100).toFixed(1);
        const elapsed = ((Date.now() - tStart) / 1000).toFixed(1);
        const fpsRate = ((f + 1) / ((Date.now() - tStart) / 1000)).toFixed(1);
        console.log(`  Progress: ${f + 1}/${totalFrames} (${pct}%) | ${elapsed}s elapsed | ${fpsRate} fps`);
      }
    }

    ff.stdin.end();
    const exitCode = await new Promise((resolve) => ff.on('close', resolve));
    if (exitCode !== 0) throw new Error(`FFmpeg failed (code ${exitCode}):\n${ffErr.slice(-2000)}`);
    const sizeMb = (fs.statSync(outMp4).size / (1024 * 1024)).toFixed(2);
    console.log(`\nSUCCESS -> ${outMp4} (${sizeMb} MB, ${totalDur.toFixed(2)}s)`);
  } finally {
    cdp.close(); chromeProc.kill(); server.close();
    try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch {}
  }
}

main().catch((err) => { console.error(err); process.exit(1); });
