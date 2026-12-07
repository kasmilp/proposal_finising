/**
 * Deterministic 1920x1080 30 FPS 3D Video Renderer via Headless Chrome CDP + FFmpeg.
 *
 * Modes:
 *   node render_video.mjs --preview   -> Captures 8 keyframe PNGs (one per scene) into previews/
 *   node render_video.mjs             -> Renders full 1080p 30 FPS MP4 with synced audio + SRT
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
const WIDTH = 1920;
const HEIGHT = 1080;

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
if (!fs.existsSync(FFMPEG_EXE)) throw new Error(`FFmpeg not found at ${FFMPEG_EXE}`);

const MANIFEST_PATH = path.join(__dirname, 'audio', 'manifest.json');
const manifest = JSON.parse(fs.readFileSync(MANIFEST_PATH, 'utf-8'));

// Static file server for simulasi_video/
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
      const rel = cleanUrl === '/' ? 'sim.html' : cleanUrl.replace(/^\/+/, '');
      const full = path.join(__dirname, rel);
      if (!full.startsWith(__dirname) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
        res.writeHead(404);
        res.end('Not found');
        return;
      }
      const ext = path.extname(full).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(full).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => {
      resolve({ server, port: server.address().port });
    });
  });
}

// Lightweight CDP Client over Node 24 native WebSocket
class CDPClient {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.id = 0;
    this.pending = new Map();
    this.events = new Map();
  }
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
          if (msg.error) rej(new Error(msg.error.message));
          else res(msg.result);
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
  on(method, fn) {
    if (!this.events.has(method)) this.events.set(method, []);
    this.events.get(method).push(fn);
  }
  close() {
    if (this.ws) this.ws.close();
  }
}

function httpGetJson(url) {
  return new Promise((resolve, reject) => {
    const req = http.get(url, (res) => {
      let body = '';
      res.on('data', (c) => { body += c; });
      res.on('end', () => {
        try { resolve(JSON.parse(body)); } catch (e) { reject(e); }
      });
    });
    req.on('error', reject);
    req.setTimeout(1500, () => { req.destroy(new Error('timeout')); });
  });
}

async function launchChrome(cdpPort) {
  const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'sim3d-chrome-'));
  const args = [
    '--headless=new',
    '--no-sandbox',
    '--disable-gpu-sandbox',
    '--disable-crash-reporter',
    '--disable-breakpad',
    '--disable-extensions',
    `--remote-debugging-port=${cdpPort}`,
    `--user-data-dir=${userDataDir}`,
    `--window-size=${WIDTH},${HEIGHT}`,
    '--force-device-scale-factor=1',
    '--hide-scrollbars',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-background-timer-throttling',
    '--disable-renderer-backgrounding',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
    '--use-gl=angle',
    '--enable-unsafe-swiftshader',
    'about:blank',
  ];
  const proc = spawn(CHROME_EXE, args, { stdio: ['ignore', 'pipe', 'pipe'] });
  let stderr = '';
  proc.stderr.on('data', (d) => { stderr += d.toString(); });

  // Wait for CDP endpoint to be ready
  for (let i = 0; i < 60; i++) {
    try {
      const targets = await httpGetJson(`http://127.0.0.1:${cdpPort}/json/list`);
      const page = targets.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (page) {
        return { proc, wsUrl: page.webSocketDebuggerUrl, userDataDir };
      }
    } catch {}
    await new Promise((r) => setTimeout(r, 200));
  }
  proc.kill();
  throw new Error(`Chrome CDP failed to start:\n${stderr.slice(-1000)}`);
}

function writeSRT(cues, outPath) {
  const fmt = (sec) => {
    const ms = Math.max(0, Math.round(sec * 1000));
    const h = Math.floor(ms / 3600000);
    const m = Math.floor((ms % 3600000) / 60000);
    const s = Math.floor((ms % 60000) / 1000);
    const r = ms % 1000;
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')},${String(r).padStart(3, '0')}`;
  };
  const lines = cues.map((c, i) => `${i + 1}\n${fmt(c.start)} --> ${fmt(c.end)}\n${c.text}\n`).join('\n');
  fs.writeFileSync(outPath, lines, 'utf-8');
}

async function main() {
  const { server, port } = await startStaticServer();
  const cdpPort = 9222 + Math.floor(Math.random() * 500);
  const { proc: chromeProc, wsUrl, userDataDir } = await launchChrome(cdpPort);
  const cdp = new CDPClient(wsUrl);
  await cdp.connect();

  try {
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: WIDTH,
      height: HEIGHT,
      deviceScaleFactor: 1,
      mobile: false,
    });

    // Inject headless capture flag BEFORE page scripts run
    await cdp.send('Page.addScriptToEvaluateOnNewDocument', {
      source: 'window.__HEADLESS_CAPTURE__ = true;',
    });

    let loadResolve;
    const loadPromise = new Promise((r) => { loadResolve = r; });
    cdp.on('Page.loadEventFired', () => loadResolve());

    await cdp.send('Page.navigate', { url: `http://127.0.0.1:${port}/sim.html` });
    await loadPromise;

    // Wait for module script to expose window.renderAt
    for (let i = 0; i < 60; i++) {
      const check = await cdp.send('Runtime.evaluate', {
        expression: 'typeof window.renderAt === "function"',
        returnByValue: true,
      });
      if (check.result?.value === true) break;
      await new Promise((r) => setTimeout(r, 100));
    }

    // Pass exact manifest timeline into simulation
    await cdp.send('Runtime.evaluate', {
      expression: `window.initTimeline(${JSON.stringify(manifest)});`,
    });

    const previewsDir = path.join(__dirname, 'previews');
    fs.mkdirSync(previewsDir, { recursive: true });

    if (PREVIEW_ONLY) {
      console.log('Capturing 8 scene keyframe previews (1920x1080 PNG)...');
      for (const sc of manifest.scenes) {
        const sampleT = sc.start + sc.duration * 0.65;
        await cdp.send('Runtime.evaluate', {
          expression: `window.renderAt(${sampleT.toFixed(4)}); true;`,
        });
        const shot = await cdp.send('Page.captureScreenshot', { format: 'png' });
        const outPng = path.join(previewsDir, `scene_${String(sc.scene).padStart(2, '0')}_${sc.id}.png`);
        fs.writeFileSync(outPng, Buffer.from(shot.data, 'base64'));
        console.log(`  Saved ${path.basename(outPng)} (t=${sampleT.toFixed(2)}s)`);
      }
      return;
    }

    // FULL 1080p 30 FPS VIDEO RENDER -> DIRECT PIPE TO FFMPEG
    const totalDur = manifest.total_duration;
    const totalFrames = Math.ceil(totalDur * FPS);
    const outMp4 = path.join(__dirname, 'Simulasi_3D_Adaptive_Load_Balancing_MultiWAN.mp4');
    const outSrt = path.join(__dirname, 'Simulasi_3D_Adaptive_Load_Balancing_MultiWAN.srt');
    const masterWav = path.join(__dirname, 'audio', 'master_narration.wav');

    writeSRT(manifest.cues || [], outSrt);

    const ffArgs = [
      '-y',
      '-f', 'image2pipe',
      '-vcodec', 'mjpeg',
      '-framerate', String(FPS),
      '-i', 'pipe:0',
      '-i', masterWav,
      '-map', '0:v:0',
      '-map', '1:a:0',
      '-c:v', 'libx264',
      '-preset', 'medium',
      '-crf', '18',
      '-pix_fmt', 'yuv420p',
      '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
      '-c:a', 'aac',
      '-b:a', '192k',
      '-ar', '48000',
      '-movflags', '+faststart',
      '-shortest',
      outMp4,
    ];

    console.log(`Rendering ${totalFrames} frames (${totalDur.toFixed(2)}s @ ${FPS} FPS, 1920x1080)...`);
    const ff = spawn(FFMPEG_EXE, ffArgs, { stdio: ['pipe', 'inherit', 'pipe'] });
    let ffErr = '';
    ff.stderr.on('data', (d) => { ffErr += d.toString(); });

    const tStart = Date.now();
    // Save keyframe previews on the fly too
    const previewFrames = new Map();
    for (const sc of manifest.scenes) {
      previewFrames.set(Math.round((sc.start + sc.duration * 0.68) * FPS), sc);
    }

    for (let f = 0; f < totalFrames; f++) {
      const t = f / FPS;
      await cdp.send('Runtime.evaluate', {
        expression: `window.renderAt(${t.toFixed(5)}); true;`,
      });
      const shot = await cdp.send('Page.captureScreenshot', {
        format: 'jpeg',
        quality: 96,
      });
      const buf = Buffer.from(shot.data, 'base64');

      if (previewFrames.has(f)) {
        const sc = previewFrames.get(f);
        fs.writeFileSync(
          path.join(previewsDir, `frame_scene_${String(sc.scene).padStart(2, '0')}_${sc.id}.jpg`),
          buf
        );
      }

      if (!ff.stdin.write(buf)) {
        await new Promise((r) => ff.stdin.once('drain', r));
      }

      if ((f + 1) % 150 === 0 || f === totalFrames - 1) {
        const pct = (((f + 1) / totalFrames) * 100).toFixed(1);
        const elapsed = ((Date.now() - tStart) / 1000).toFixed(1);
        const fpsRate = ((f + 1) / ((Date.now() - tStart) / 1000)).toFixed(1);
        console.log(`  Progress: ${f + 1}/${totalFrames} (${pct}%) | ${elapsed}s elapsed | ${fpsRate} fps`);
      }
    }

    ff.stdin.end();
    const exitCode = await new Promise((resolve) => ff.on('close', resolve));
    if (exitCode !== 0) {
      throw new Error(`FFmpeg failed (code ${exitCode}):\n${ffErr.slice(-2000)}`);
    }

    const sizeMb = (fs.statSync(outMp4).size / (1024 * 1024)).toFixed(2);
    console.log(`\nSUCCESS -> ${outMp4} (${sizeMb} MB, ${totalDur.toFixed(2)}s)`);
    console.log(`SRT     -> ${outSrt}`);
  } finally {
    cdp.close();
    chromeProc.kill();
    server.close();
    try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch {}
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
