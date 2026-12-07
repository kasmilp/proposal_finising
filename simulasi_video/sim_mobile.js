import * as THREE from './node_modules/three/build/three.module.js';

const WIDTH = 1080;
const HEIGHT = 1920;

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const smoothstep = (e0, e1, x) => {
  const t = clamp((x - e0) / (e1 - e0 || 1e-6), 0, 1);
  return t * t * (3 - 2 * t);
};
const smootherstep = (e0, e1, x) => {
  const t = clamp((x - e0) / (e1 - e0 || 1e-6), 0, 1);
  return t * t * t * (t * (t * 6 - 15) + 10);
};
function hash1(n) {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return x - Math.floor(x);
}

// ============================================================================
// CANVAS FACEPLATE TEXTURES
// ============================================================================
function makeFaceplateTexture(width, height, drawFn) {
  const c = document.createElement('canvas');
  c.width = width;
  c.height = height;
  const ctx = c.getContext('2d');
  drawFn(ctx, width, height);
  const tex = new THREE.CanvasTexture(c);
  tex.anisotropy = 8;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createMikrotikFaceplate() {
  return makeFaceplateTexture(1024, 160, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#1E293B');
    g.addColorStop(1, '#0F172A');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#0EA5A4';
    ctx.fillRect(0, 0, w, 6);
    ctx.fillStyle = '#F8FAFC';
    ctx.font = '800 32px Segoe UI, sans-serif';
    ctx.fillText('MikroTik', 26, 58);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 22px Consolas, monospace';
    ctx.fillText('RB1100AHx4', 26, 94);
    ctx.fillStyle = '#38BDF8';
    ctx.font = '600 18px Consolas, monospace';
    ctx.fillText('RouterOS 7.22.2', 26, 128);

    const startX = 275, portW = 46, gap = 8;
    const labels = ['ISP-A', 'ISP-B', 'ISP-C', 'LAN', '5', '6', '7', '8', '9', '10', '11', '12', 'MGMT'];
    for (let i = 0; i < 13; i++) {
      const px = startX + i * (portW + gap), py = 54;
      ctx.fillStyle = '#334155'; ctx.fillRect(px, py, portW, 56);
      ctx.fillStyle = '#020617'; ctx.fillRect(px + 5, py + 7, portW - 10, 42);
      ctx.fillStyle = '#D97706';
      for (let p = 0; p < 6; p++) ctx.fillRect(px + 9 + p * 5, py + 11, 2.5, 9);
      const active = i <= 3 || i === 12;
      ctx.fillStyle = i === 12 ? '#818CF8' : active ? '#22C55E' : '#475569';
      ctx.beginPath(); ctx.arc(px + portW / 2, py - 12, 5.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = i <= 2 ? '#38BDF8' : i === 12 ? '#A5B4FC' : '#CBD5E1';
      ctx.font = '700 13px Consolas, monospace'; ctx.textAlign = 'center';
      ctx.fillText(labels[i], px + portW / 2, py + 78);
    }
    ctx.textAlign = 'left';
  });
}

function createSwitchFaceplate() {
  return makeFaceplateTexture(1024, 160, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#334155'); g.addColorStop(1, '#1E293B');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#38BDF8'; ctx.fillRect(0, 0, w, 5);
    ctx.fillStyle = '#F8FAFC'; ctx.font = '800 26px Segoe UI, sans-serif';
    ctx.fillText('SWITCH CLIENT', 22, 62);
    ctx.fillStyle = '#94A3B8'; ctx.font = '700 20px Consolas, monospace';
    ctx.fillText('24-PORT LAN', 22, 98);
    for (let row = 0; row < 2; row++) {
      for (let col = 0; col < 12; col++) {
        const px = 270 + col * 57, py = 32 + row * 54;
        ctx.fillStyle = '#475569'; ctx.fillRect(px, py, 48, 40);
        ctx.fillStyle = '#090D16'; ctx.fillRect(px + 5, py + 6, 38, 28);
        ctx.fillStyle = ((row === 0 && col < 8) || (row === 1 && col < 5)) ? '#10B981' : '#334155';
        ctx.fillRect(px + 6, py + 2, 10, 4);
      }
    }
  });
}

function createServerFrontTexture() {
  return makeFaceplateTexture(512, 768, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#1E293B'); g.addColorStop(1, '#0F172A');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#6366F1'; ctx.lineWidth = 8; ctx.strokeRect(18, 18, w - 36, h - 36);
    ctx.fillStyle = '#EEF2FF'; ctx.font = '800 34px Segoe UI, sans-serif';
    ctx.fillText('SERVER CONTROLLER', 44, 86);
    ctx.fillStyle = '#818CF8'; ctx.font = '700 22px Consolas, monospace';
    ctx.fillText('QUALITY-AWARE ENGINE', 44, 122);
    ctx.fillStyle = '#38BDF8'; ctx.font = '600 18px Consolas, monospace';
    ctx.fillText('API-SSL · OUT-OF-BAND', 44, 154);

    ctx.fillStyle = '#020617'; ctx.fillRect(44, 186, w - 88, 172);
    ctx.strokeStyle = '#4F46E5'; ctx.lineWidth = 3; ctx.strokeRect(44, 186, w - 88, 172);
    ctx.strokeStyle = '#1E293B'; ctx.lineWidth = 1.5;
    for (let y = 216; y < 350; y += 28) { ctx.beginPath(); ctx.moveTo(52, y); ctx.lineTo(w - 52, y); ctx.stroke(); }
    ctx.strokeStyle = '#22D3EE'; ctx.lineWidth = 4;
    ctx.beginPath();
    for (let x = 56; x <= w - 56; x += 8) {
      const yy = 272 + Math.sin(x * 0.045) * 26 + Math.cos(x * 0.11) * 10;
      if (x === 56) ctx.moveTo(x, yy); else ctx.lineTo(x, yy);
    }
    ctx.stroke();
    ctx.fillStyle = '#A5B4FC'; ctx.font = '700 18px Consolas, monospace';
    ctx.fillText('CUSUM · HYSTERESIS · PCC', 58, 342);
    ctx.fillStyle = '#334155';
    for (let i = 0; i < 12; i++) ctx.fillRect(48, 396 + i * 24, w - 96, 10);
    ['#10B981', '#38BDF8', '#818CF8', '#10B981'].forEach((c, i) => {
      ctx.fillStyle = c; ctx.beginPath(); ctx.arc(84 + i * 56, 712, 11, 0, Math.PI * 2); ctx.fill();
    });
  });
}

function createScreenTexture(title, accent) {
  return makeFaceplateTexture(512, 320, (ctx, w, h) => {
    ctx.fillStyle = '#0F172A'; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#1E293B'; ctx.fillRect(0, 0, w, 46);
    ctx.fillStyle = accent; ctx.fillRect(0, 44, w, 4);
    ['#EF4444', '#F59E0B', '#10B981'].forEach((c, i) => {
      ctx.fillStyle = c; ctx.beginPath(); ctx.arc(24 + i * 20, 23, 6, 0, Math.PI * 2); ctx.fill();
    });
    ctx.fillStyle = '#E2E8F0'; ctx.font = '700 18px Segoe UI, sans-serif';
    ctx.fillText(title, 96, 29);
    ctx.fillStyle = '#1E293B';
    ctx.fillRect(24, 68, 210, 110); ctx.fillRect(254, 68, 234, 110); ctx.fillRect(24, 196, 464, 98);
    ctx.strokeStyle = accent; ctx.lineWidth = 4; ctx.beginPath();
    for (let x = 40; x <= 218; x += 12) {
      const y = 132 + Math.sin(x * 0.08) * 24;
      if (x === 40) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.fillStyle = '#38BDF8'; ctx.fillRect(274, 94, 160, 14);
    ctx.fillStyle = '#94A3B8'; ctx.fillRect(274, 122, 190, 10); ctx.fillRect(274, 144, 130, 10);
  });
}

// ============================================================================
// THREE.JS SCENE SETUP (PORTRAIT 1080 x 1920)
// ============================================================================
const container = document.getElementById('canvas-container');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: true });
renderer.setSize(WIDTH, HEIGHT);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#F3F6FA');
scene.fog = new THREE.Fog('#F3F6FA', 42, 84);

const camera = new THREE.PerspectiveCamera(46, WIDTH / HEIGHT, 0.1, 140);

const hemiLight = new THREE.HemisphereLight('#FFFFFF', '#CBD5E1', 1.15);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight('#FFFFFF', 1.35);
keyLight.position.set(14, 28, 16);
keyLight.castShadow = true;
keyLight.shadow.mapSize.width = 2048;
keyLight.shadow.mapSize.height = 2048;
keyLight.shadow.camera.near = 4;
keyLight.shadow.camera.far = 65;
const d = 20;
keyLight.shadow.camera.left = -d; keyLight.shadow.camera.right = d;
keyLight.shadow.camera.top = d; keyLight.shadow.camera.bottom = -d;
keyLight.shadow.bias = -0.0005;
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight('#DBEAFE', 0.65);
rimLight.position.set(-16, 12, -14);
scene.add(rimLight);

const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(140, 140),
  new THREE.MeshStandardMaterial({ color: '#F6F8FC', roughness: 0.88, metalness: 0.02 })
);
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

const gridHelper = new THREE.GridHelper(64, 64, '#CBD5E1', '#E2E8F0');
gridHelper.position.y = 0.004;
gridHelper.material.transparent = true;
gridHelper.material.opacity = 0.72;
scene.add(gridHelper);

function makeFloorPad(x, z, w, h, borderHex, fillHex) {
  const grp = new THREE.Group();
  const pad = new THREE.Mesh(
    new THREE.PlaneGeometry(w, h),
    new THREE.MeshBasicMaterial({ color: fillHex, transparent: true, opacity: 0.55 })
  );
  pad.rotation.x = -Math.PI / 2;
  pad.position.y = 0.008;
  grp.add(pad);
  const edges = new THREE.EdgesGeometry(new THREE.BoxGeometry(w, 0.01, h));
  const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: borderHex, transparent: true, opacity: 0.55 }));
  line.position.y = 0.012;
  grp.add(line);
  grp.position.set(x, 0, z);
  return grp;
}

// Slightly more compact horizontal spread tailored for 9:16 mobile portrait clarity!
const POS = {
  wan1: new THREE.Vector3(-5.8, 0, -6.8),   // WAN1 Fiber Optic (IndiHome) -> ether3-ISP-C
  wan2: new THREE.Vector3(-0.6, 0, -6.8),   // WAN2 Starlink A -> ether1-ISP-A
  wan3: new THREE.Vector3( 4.6, 0, -6.8),   // WAN3 Starlink B -> ether2-ISP-B
  router: new THREE.Vector3(-1.4, 0, -0.4), // MikroTik RB1100AHx4 (RouterOS 7.22.2)
  ctrl: new THREE.Vector3( 5.6, 0,  1.2),   // Server Controller (separated, API-SSL)
  sw: new THREE.Vector3(-1.4, 0,  4.0),     // Switch Client 24 Port LAN
  pc: new THREE.Vector3(-5.2, 0,  7.6),     // Client: Komputer
  laptop: new THREE.Vector3(-1.4, 0, 7.6),  // Client: Laptop
  phone: new THREE.Vector3( 2.4, 0,  7.6),  // Client: Smartphone
};

scene.add(makeFloorPad(-0.6, -6.8, 15.2, 3.6, '#94A3B8', '#FFFFFF'));
scene.add(makeFloorPad( 5.6,  1.2,  3.8, 4.2, '#6366F1', '#EEF2FF'));

const matWhiteChassis = new THREE.MeshStandardMaterial({ color: '#FFFFFF', roughness: 0.35, metalness: 0.08 });
const matSilverMetal = new THREE.MeshStandardMaterial({ color: '#CBD5E1', roughness: 0.32, metalness: 0.55 });
const matDarkSlate = new THREE.MeshStandardMaterial({ color: '#1E293B', roughness: 0.42, metalness: 0.35 });
const matCharcoal = new THREE.MeshStandardMaterial({ color: '#334155', roughness: 0.45, metalness: 0.25 });

// ============================================================================
// 3D HARDWARE MODELS
// ============================================================================
function buildFiberONT(pos) {
  const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.12, 1.8), matSilverMetal);
  base.position.y = 0.06; base.castShadow = true; base.receiveShadow = true; g.add(base);
  const body = new THREE.Mesh(new THREE.BoxGeometry(2.05, 0.44, 1.42), matWhiteChassis);
  body.position.set(0, 0.34, 0.05); body.castShadow = true; body.receiveShadow = true; g.add(body);
  const front = new THREE.Mesh(new THREE.BoxGeometry(1.94, 0.14, 0.06), matDarkSlate);
  front.position.set(0, 0.34, 0.76); g.add(front);
  for (let i = 0; i < 4; i++) {
    const led = new THREE.Mesh(new THREE.SphereGeometry(0.042, 10, 10), new THREE.MeshBasicMaterial({ color: '#10B981' }));
    led.position.set(-0.64 + i * 0.22, 0.34, 0.80); g.add(led);
  }
  [-0.7, 0.7].forEach((ax) => {
    const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.045, 1.12, 12), matWhiteChassis);
    ant.position.set(ax, 0.94, -0.54); ant.rotation.x = -0.14; ant.castShadow = true; g.add(ant);
  });
  const fiberCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0.35, -0.64),
    new THREE.Vector3(0, 0.65, -1.18),
    new THREE.Vector3(0, 1.80, -1.28),
  ]);
  const fiberMat = new THREE.MeshStandardMaterial({ color: '#10B981', emissive: '#10B981', emissiveIntensity: 0.65, roughness: 0.2 });
  g.add(new THREE.Mesh(new THREE.TubeGeometry(fiberCurve, 20, 0.05, 10, false), fiberMat));
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(0.35, 0.035, 10, 32),
    new THREE.MeshBasicMaterial({ color: '#10B981', transparent: true, opacity: 0.75 })
  );
  ring.rotation.x = Math.PI / 2; ring.position.set(0, 1.88, -1.28); g.add(ring);
  g.position.copy(pos); scene.add(g);
  return { group: g, statusMat: fiberMat, ring };
}

function buildStarlinkTerminal(pos) {
  const g = new THREE.Group();
  const legGeo = new THREE.BoxGeometry(1.65, 0.07, 0.14);
  const leg1 = new THREE.Mesh(legGeo, matSilverMetal);
  leg1.position.y = 0.035; leg1.rotation.y = Math.PI / 4; leg1.castShadow = true;
  const leg2 = leg1.clone(); leg2.rotation.y = -Math.PI / 4;
  g.add(leg1, leg2);

  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.08, 1.12, 14), matSilverMetal);
  mast.position.set(-0.32, 0.58, 0); mast.castShadow = true; g.add(mast);

  const dishPivot = new THREE.Group();
  dishPivot.position.set(-0.32, 1.22, 0);
  dishPivot.rotation.x = -0.44; dishPivot.rotation.z = 0.12;
  const dishBack = new THREE.Mesh(new THREE.BoxGeometry(1.64, 0.08, 1.08), matCharcoal); dishBack.castShadow = true;
  const dishFace = new THREE.Mesh(new THREE.BoxGeometry(1.60, 0.04, 1.04), matWhiteChassis); dishFace.position.y = 0.055; dishFace.castShadow = true;
  dishPivot.add(dishBack, dishFace);

  const rings = [];
  const ringMat = new THREE.MeshBasicMaterial({ color: '#10B981', transparent: true, opacity: 0.7 });
  for (let i = 0; i < 3; i++) {
    const r = new THREE.Mesh(new THREE.RingGeometry(0.28 + i * 0.18, 0.32 + i * 0.18, 32), ringMat);
    r.rotation.x = -Math.PI / 2; r.position.y = 0.35 + i * 0.32;
    dishPivot.add(r); rings.push(r);
  }
  g.add(dishPivot);

  const stRouter = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.72, 0.90), matWhiteChassis);
  stRouter.position.set(0.84, 0.36, 0.20); stRouter.castShadow = true; g.add(stRouter);
  const ledMat = new THREE.MeshBasicMaterial({ color: '#10B981' });
  const led = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.04, 0.04), ledMat);
  led.position.set(0.84, 0.14, 0.66); g.add(led);

  g.position.copy(pos); scene.add(g);
  return { group: g, ringMat, rings, ledMat };
}

function buildMikrotikRouter(pos) {
  const g = new THREE.Group();
  const chassis = new THREE.Mesh(new THREE.BoxGeometry(4.7, 0.68, 2.25), matSilverMetal);
  chassis.position.y = 0.36; chassis.castShadow = true; chassis.receiveShadow = true; g.add(chassis);
  [-2.52, 2.52].forEach((ex) => {
    const ear = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.64, 0.12), matDarkSlate);
    ear.position.set(ex, 0.36, 1.08); ear.castShadow = true; g.add(ear);
  });
  const fpMesh = new THREE.Mesh(new THREE.PlaneGeometry(4.62, 0.64), new THREE.MeshBasicMaterial({ map: createMikrotikFaceplate() }));
  fpMesh.position.set(0, 0.36, 1.132); g.add(fpMesh);

  const topBay = new THREE.Mesh(new THREE.BoxGeometry(3.35, 0.07, 1.25), new THREE.MeshStandardMaterial({ color: '#0F172A', roughness: 0.25, metalness: 0.55 }));
  topBay.position.set(0, 0.72, -0.04); g.add(topBay);

  const pccTex = makeFaceplateTexture(640, 220, (ctx, w, h) => {
    ctx.fillStyle = '#0F172A'; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#0EA5A4'; ctx.lineWidth = 4; ctx.strokeRect(8, 8, w - 16, h - 16);
    ctx.fillStyle = '#38BDF8'; ctx.font = '800 28px Segoe UI, sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('PCC · PER-CONNECTION CLASSIFIER', w / 2, 56);
    ctx.fillStyle = '#94A3B8'; ctx.font = '700 18px Consolas, monospace';
    ctx.fillText('NAT / CONNTRACK · SESSION-PRESERVING', w / 2, 92);
    [
      { x: 52, lbl: 'ether3-ISP-C', col: '#10B981' },
      { x: 236, lbl: 'ether1-ISP-A', col: '#38BDF8' },
      { x: 420, lbl: 'ether2-ISP-B', col: '#818CF8' },
    ].forEach((ln) => {
      ctx.fillStyle = '#1E293B'; ctx.fillRect(ln.x, 122, 168, 66);
      ctx.strokeStyle = ln.col; ctx.lineWidth = 3; ctx.strokeRect(ln.x, 122, 168, 66);
      ctx.fillStyle = '#F8FAFC'; ctx.font = '700 18px Consolas, monospace';
      ctx.fillText(ln.lbl, ln.x + 84, 162);
    });
  });
  const pccGlow = new THREE.Mesh(new THREE.PlaneGeometry(3.22, 1.14), new THREE.MeshBasicMaterial({ map: pccTex }));
  pccGlow.rotation.x = -Math.PI / 2; pccGlow.position.set(0, 0.762, -0.04); g.add(pccGlow);

  const pulseRingMat = new THREE.MeshBasicMaterial({ color: '#6366F1', transparent: true, opacity: 0.0, side: THREE.DoubleSide });
  const pulseRing = new THREE.Mesh(new THREE.RingGeometry(2.5, 2.85, 48), pulseRingMat);
  pulseRing.rotation.x = -Math.PI / 2; pulseRing.position.y = 0.18; g.add(pulseRing);

  g.position.copy(pos); scene.add(g);
  return { group: g, pulseRing, pulseRingMat };
}

function buildServerController(pos) {
  const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.BoxGeometry(2.05, 0.12, 2.4), matSilverMetal);
  base.position.y = 0.06; base.castShadow = true; base.receiveShadow = true; g.add(base);
  const tower = new THREE.Mesh(new THREE.BoxGeometry(1.72, 2.48, 2.08), matDarkSlate);
  tower.position.y = 1.34; tower.castShadow = true; tower.receiveShadow = true; g.add(tower);
  const trim = new THREE.Mesh(new THREE.BoxGeometry(1.77, 0.08, 2.13), new THREE.MeshStandardMaterial({ color: '#6366F1', emissive: '#4F46E5', emissiveIntensity: 0.5 }));
  trim.position.y = 2.60; g.add(trim);
  const front = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 2.38), new THREE.MeshBasicMaterial({ map: createServerFrontTexture() }));
  front.position.set(0, 1.34, 1.048); g.add(front);

  const haloGroup = new THREE.Group();
  haloGroup.position.set(0, 3.05, 0);
  const haloMat1 = new THREE.MeshBasicMaterial({ color: '#6366F1', transparent: true, opacity: 0.0, side: THREE.DoubleSide });
  const halo1 = new THREE.Mesh(new THREE.RingGeometry(0.92, 1.05, 48), haloMat1); halo1.rotation.x = -Math.PI / 2;
  const haloMat2 = new THREE.MeshBasicMaterial({ color: '#0EA5A4', transparent: true, opacity: 0.0, side: THREE.DoubleSide });
  const halo2 = new THREE.Mesh(new THREE.RingGeometry(0.60, 0.70, 36), haloMat2); halo2.rotation.x = -Math.PI / 2; halo2.position.y = 0.16;
  haloGroup.add(halo1, halo2); g.add(haloGroup);

  g.position.copy(pos); scene.add(g);
  return { group: g, haloGroup, haloMat1, haloMat2 };
}

function buildSwitchClient(pos) {
  const g = new THREE.Group();
  const chassis = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.50, 1.78), matCharcoal);
  chassis.position.y = 0.27; chassis.castShadow = true; chassis.receiveShadow = true; g.add(chassis);
  const fp = new THREE.Mesh(new THREE.PlaneGeometry(4.12, 0.46), new THREE.MeshBasicMaterial({ map: createSwitchFaceplate() }));
  fp.position.set(0, 0.27, 0.896); g.add(fp);
  g.position.copy(pos); scene.add(g);
  return { group: g };
}

function buildDesktopPC(pos) {
  const g = new THREE.Group();
  const standBase = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.05, 0.55), matSilverMetal); standBase.position.set(-0.22, 0.025, 0);
  const neck = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.55, 0.08), matSilverMetal); neck.position.set(-0.22, 0.30, -0.12);
  g.add(standBase, neck);
  const bezel = new THREE.Mesh(new THREE.BoxGeometry(1.70, 1.04, 0.09), matDarkSlate); bezel.position.set(-0.22, 0.86, -0.05); bezel.castShadow = true;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.58, 0.92), new THREE.MeshBasicMaterial({ map: createScreenTexture('Workstation · Client LAN', '#0EA5A4') }));
  screen.position.set(-0.22, 0.86, 0.002); g.add(bezel, screen);
  const tower = new THREE.Mesh(new THREE.BoxGeometry(0.54, 1.12, 0.92), matCharcoal); tower.position.set(1.02, 0.56, -0.05); tower.castShadow = true;
  const pwrLed = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 8), new THREE.MeshBasicMaterial({ color: '#38BDF8' })); pwrLed.position.set(1.02, 0.94, 0.42);
  const kb = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.04, 0.34), matSilverMetal); kb.position.set(-0.22, 0.02, 0.54);
  g.add(tower, pwrLed, kb);
  g.position.copy(pos); scene.add(g);
  return { group: g };
}

function buildLaptop(pos) {
  const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.BoxGeometry(1.44, 0.07, 1.00), matSilverMetal); base.position.y = 0.035; base.castShadow = true;
  const kbDeck = new THREE.Mesh(new THREE.BoxGeometry(1.28, 0.015, 0.54), matDarkSlate); kbDeck.position.set(0, 0.075, -0.08);
  g.add(base, kbDeck);
  const lidPivot = new THREE.Group(); lidPivot.position.set(0, 0.07, -0.48); lidPivot.rotation.x = -0.26;
  const lid = new THREE.Mesh(new THREE.BoxGeometry(1.44, 0.95, 0.05), matSilverMetal); lid.position.set(0, 0.48, 0); lid.castShadow = true;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.32, 0.83), new THREE.MeshBasicMaterial({ map: createScreenTexture('Laptop · Active Session', '#0284C7') }));
  screen.position.set(0, 0.48, 0.028); lidPivot.add(lid, screen); g.add(lidPivot);
  g.position.copy(pos); scene.add(g);
  return { group: g };
}

function buildSmartphone(pos) {
  const g = new THREE.Group();
  const dock = new THREE.Mesh(new THREE.CylinderGeometry(0.40, 0.46, 0.08, 24), matSilverMetal); dock.position.y = 0.04; dock.castShadow = true; g.add(dock);
  const phone = new THREE.Mesh(new THREE.BoxGeometry(0.56, 1.10, 0.07), matDarkSlate); phone.position.set(0, 0.63, 0); phone.rotation.x = -0.14; phone.castShadow = true;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.48, 0.98), new THREE.MeshBasicMaterial({ map: createScreenTexture('Mobile', '#6366F1') }));
  screen.position.set(0, 0.63, 0.038); screen.rotation.x = -0.14; g.add(phone, screen);
  g.position.copy(pos); scene.add(g);
  return { group: g };
}

const devWan1 = buildFiberONT(POS.wan1);
const devWan2 = buildStarlinkTerminal(POS.wan2);
const devWan3 = buildStarlinkTerminal(POS.wan3);
const devRouter = buildMikrotikRouter(POS.router);
const devCtrl = buildServerController(POS.ctrl);
const devSwitch = buildSwitchClient(POS.sw);
buildDesktopPC(POS.pc);
buildLaptop(POS.laptop);
buildSmartphone(POS.phone);

// ============================================================================
// CONDUITS (SOLID PRODUCTION vs DASHED API-SSL MANAGEMENT)
// ============================================================================
function buildPipe(points, radius, colorHex) {
  const curve = new THREE.CatmullRomCurve3(points, false, 'catmullrom', 0.14);
  const mat = new THREE.MeshStandardMaterial({ color: colorHex, emissive: colorHex, emissiveIntensity: 0.25, roughness: 0.35, metalness: 0.2 });
  const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 64, radius, 12, false), mat);
  mesh.receiveShadow = true; scene.add(mesh);
  return { curve, mesh, mat };
}

const linkWan1 = buildPipe([
  new THREE.Vector3(-2.6, 0.14, -1.5),
  new THREE.Vector3(-2.6, 0.14, -3.5),
  new THREE.Vector3(-5.8, 0.14, -3.5),
  new THREE.Vector3(-5.8, 0.14, -5.9),
], 0.09, '#0D9488');

const linkWan2 = buildPipe([
  new THREE.Vector3(-1.4, 0.14, -1.5),
  new THREE.Vector3(-1.4, 0.14, -3.9),
  new THREE.Vector3(-0.6, 0.14, -3.9),
  new THREE.Vector3(-0.6, 0.14, -5.9),
], 0.09, '#0D9488');

const linkWan3 = buildPipe([
  new THREE.Vector3(-0.2, 0.14, -1.5),
  new THREE.Vector3(-0.2, 0.14, -3.5),
  new THREE.Vector3( 4.6, 0.14, -3.5),
  new THREE.Vector3( 4.6, 0.14, -5.9),
], 0.09, '#0D9488');

const linkRouterSwitch = buildPipe([
  new THREE.Vector3(-1.4, 0.14, 0.72),
  new THREE.Vector3(-1.4, 0.14, 3.12),
], 0.11, '#0284C7');

const linkSwPC = buildPipe([
  new THREE.Vector3(-2.6, 0.11, 4.9),
  new THREE.Vector3(-2.6, 0.11, 5.8),
  new THREE.Vector3(-5.2, 0.11, 5.8),
  new THREE.Vector3(-5.2, 0.11, 7.0),
], 0.07, '#38BDF8');

const linkSwLaptop = buildPipe([
  new THREE.Vector3(-1.4, 0.11, 4.9),
  new THREE.Vector3(-1.4, 0.11, 7.0),
], 0.07, '#38BDF8');

const linkSwPhone = buildPipe([
  new THREE.Vector3(-0.2, 0.11, 4.9),
  new THREE.Vector3(-0.2, 0.11, 5.8),
  new THREE.Vector3( 2.4, 0.11, 5.8),
  new THREE.Vector3( 2.4, 0.11, 7.0),
], 0.07, '#38BDF8');

// SEPARATE API-SSL MANAGEMENT PATH
const apiCurve = new THREE.CatmullRomCurve3([
  new THREE.Vector3( 0.95, 0.26, -0.4),
  new THREE.Vector3( 3.0,  0.26, -0.4),
  new THREE.Vector3( 3.6,  0.26,  1.2),
  new THREE.Vector3( 4.7,  0.26,  1.2),
], false, 'catmullrom', 0.15);

const apiDashMat = new THREE.MeshStandardMaterial({ color: '#6366F1', emissive: '#4F46E5', emissiveIntensity: 0.45, roughness: 0.3 });
const NUM_DASHES = 15;
for (let i = 0; i < NUM_DASHES; i++) {
  const p0 = apiCurve.getPoint((i + 0.15) / NUM_DASHES);
  const p1 = apiCurve.getPoint((i + 0.68) / NUM_DASHES);
  const seg = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, p0.distanceTo(p1), 10), apiDashMat);
  seg.position.copy(p0.clone().add(p1).multiplyScalar(0.5));
  seg.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), p1.clone().sub(p0).normalize());
  scene.add(seg);
}

// ============================================================================
// DATA PACKETS
// ============================================================================
const sphereGeo = new THREE.SphereGeometry(0.16, 14, 14);
const diamondGeo = new THREE.OctahedronGeometry(0.19, 0);
const apiCubeGeo = new THREE.BoxGeometry(0.23, 0.23, 0.23);

const matPktNormal = new THREE.MeshBasicMaterial({ color: '#0EA5A4' });
const matPktNew = new THREE.MeshBasicMaterial({ color: '#0284C7' });
const matPktOld = new THREE.MeshBasicMaterial({ color: '#F59E0B' });
const matPktLoss = new THREE.MeshBasicMaterial({ color: '#EF4444' });
const matPktApiStats = new THREE.MeshBasicMaterial({ color: '#818CF8' });
const matPktApiCmd = new THREE.MeshBasicMaterial({ color: '#4F46E5' });

const PKT_COUNT = 45;
const prodPackets = [];
for (let i = 0; i < PKT_COUNT; i++) {
  const isLegacyCandidate = i % 3 === 0;
  const mesh = new THREE.Mesh(isLegacyCandidate ? diamondGeo : sphereGeo, matPktNormal);
  mesh.visible = false;
  scene.add(mesh);
  prodPackets.push({
    mesh,
    isLegacyCandidate,
    clientIdx: i % 3,
    phaseOffset: i / PKT_COUNT,
    speed: 0.24 + hash1(i * 19.3) * 0.07,
    seed: hash1(i * 73.1),
  });
}

const apiPackets = [];
for (let i = 0; i < 8; i++) {
  const mesh = new THREE.Mesh(apiCubeGeo, matPktApiStats);
  mesh.visible = false;
  scene.add(mesh);
  apiPackets.push({ mesh, phaseOffset: i / 8 });
}

const cmdPulse = new THREE.Mesh(new THREE.SphereGeometry(0.28, 18, 18), matPktApiCmd);
cmdPulse.visible = false;
scene.add(cmdPulse);

const clientCurves = [linkSwPC.curve, linkSwLaptop.curve, linkSwPhone.curve];
const wanCurves = [linkWan1.curve, linkWan2.curve, linkWan3.curve];

function sampleProductionPath(clientIdx, wanIdx, u) {
  if (u < 0.28) return clientCurves[clientIdx].getPoint(clamp(1.0 - u / 0.28, 0, 1));
  if (u < 0.52) return linkRouterSwitch.curve.getPoint(clamp(1.0 - (u - 0.28) / 0.24, 0, 1));
  return wanCurves[wanIdx].getPoint(clamp((u - 0.52) / 0.48, 0, 1));
}

// ============================================================================
// FLOATING LABELS
// ============================================================================
const labelsLayer = document.getElementById('labels-layer');
const labelDefs = [
  { id: 'wan1', pos: new THREE.Vector3(-5.8, 2.50, -6.8), html: `<div class="nl-row"><span class="nl-dot" id="dot-wan1"></span><span class="nl-title">WAN1 · Fiber Optic</span></div><div class="nl-sub"><span class="nl-iface">ether3-ISP-C</span><span class="nl-badge badge-ok" id="bdg-wan1">STABIL</span></div>` },
  { id: 'wan2', pos: new THREE.Vector3(-0.6, 2.50, -6.8), html: `<div class="nl-row"><span class="nl-dot" id="dot-wan2"></span><span class="nl-title">WAN2 · Starlink A</span></div><div class="nl-sub"><span class="nl-iface">ether1-ISP-A</span><span class="nl-badge badge-ok" id="bdg-wan2">STABIL</span></div>` },
  { id: 'wan3', pos: new THREE.Vector3( 4.6, 2.50, -6.8), html: `<div class="nl-row"><span class="nl-dot" id="dot-wan3"></span><span class="nl-title">WAN3 · Starlink B</span></div><div class="nl-sub"><span class="nl-iface">ether2-ISP-B</span><span class="nl-badge badge-ok" id="bdg-wan3">STABIL</span></div>` },
  { id: 'router', pos: new THREE.Vector3(-1.4, 1.38, -0.4), html: `<div class="nl-row"><span class="nl-dot" style="background:#0284C7"></span><span class="nl-title">MikroTik RB1100AHx4</span></div><div class="nl-sub"><span class="nl-iface">RouterOS 7.22.2</span><span class="nl-badge badge-rec" id="bdg-router">PCC AKTIF</span></div>` },
  { id: 'ctrl', pos: new THREE.Vector3( 5.6, 3.55,  1.2), html: `<div class="nl-row"><span class="nl-dot" style="background:#6366F1"></span><span class="nl-title">Server Controller</span></div><div class="nl-sub"><span class="nl-iface api">API-SSL</span><span class="nl-badge badge-ctrl" id="bdg-ctrl">STANDBY</span></div>` },
  { id: 'api', pos: new THREE.Vector3( 2.8, 0.90,  0.4), cls: 'api-tag', html: `<div class="nl-title">API-SSL · Manajemen</div>` },
  { id: 'sw', pos: new THREE.Vector3(-1.4, 1.00,  4.0), cls: 'compact', html: `<div class="nl-title">Switch Client · 24 Port LAN</div>` },
  { id: 'pc', pos: new THREE.Vector3(-5.2, 1.72,  7.6), cls: 'compact', html: `<div class="nl-title">Komputer</div>` },
  { id: 'laptop', pos: new THREE.Vector3(-1.4, 1.48,  7.6), cls: 'compact', html: `<div class="nl-title">Laptop</div>` },
  { id: 'phone', pos: new THREE.Vector3( 2.4, 1.55,  7.6), cls: 'compact', html: `<div class="nl-title">Smartphone</div>` },
];

const labelEls = {};
labelDefs.forEach((def) => {
  const el = document.createElement('div');
  el.className = 'node-label' + (def.cls ? ' ' + def.cls : '');
  el.innerHTML = def.html;
  labelsLayer.appendChild(el);
  labelEls[def.id] = { el, pos: def.pos };
});

function projectLabels(sceneIdx, hudTopY) {
  const v = new THREE.Vector3();
  labelDefs.forEach((def) => {
    const item = labelEls[def.id];
    v.copy(item.pos).project(camera);
    let sx = (v.x * 0.5 + 0.5) * WIDTH;
    const sy = (-v.y * 0.5 + 0.5) * HEIGHT;

    // Keep left/right WAN labels inside safe horizontal margin so they never clip at screen edge!
    sx = clamp(sx, 118, WIDTH - 118);

    let opacity = 1.0;
    if (v.z > 1 || sy < 178 || sy > hudTopY - 12) opacity = 0;
    if (sceneIdx === 4 && def.id !== 'ctrl' && def.id !== 'api') opacity = 0;
    if (sceneIdx === 3 && (def.id === 'pc' || def.id === 'laptop' || def.id === 'phone' || def.id === 'sw' || def.id === 'ctrl')) opacity = 0;

    item.el.style.left = `${sx.toFixed(1)}px`;
    item.el.style.top = `${sy.toFixed(1)}px`;
    item.el.style.opacity = opacity.toFixed(2);
  });
}

// ============================================================================
// TIMELINE & SIMULATION STATE
// ============================================================================
let TIMELINE = { total_duration: 118.35, scenes: [], cues: [] };
window.initTimeline = function (manifest) { TIMELINE = manifest; };

function getSceneAt(t) {
  const scenes = TIMELINE.scenes;
  for (let i = 0; i < scenes.length; i++) {
    if (t < scenes[i].end || i === scenes.length - 1) {
      const sc = scenes[i];
      return { sc, u: clamp((t - sc.start) / (sc.duration || 1), 0, 1), idx: sc.scene };
    }
  }
  return { sc: scenes[0], u: 0, idx: 1 };
}

function wan2DegradationAt(t) {
  const s3 = TIMELINE.scenes[2], s7 = TIMELINE.scenes[6];
  if (t < s3.start) return 0.0;
  if (t < s3.end) return smootherstep(s3.start + 0.4, s3.end - 0.6, t);
  if (t < s7.start) return 1.0;
  if (t < s7.end) return 1.0 - smootherstep(s7.start + 0.5, s7.start + s7.duration * 0.68, t);
  return 0.0;
}

function adaptationAt(t) {
  const s5 = TIMELINE.scenes[4], s7 = TIMELINE.scenes[6];
  if (t < s5.start + s5.duration * 0.30) return 0.0;
  if (t < s5.start + s5.duration * 0.72) return smootherstep(s5.start + s5.duration * 0.30, s5.start + s5.duration * 0.72, t);
  if (t < s7.start + s7.duration * 0.58) return 1.0;
  if (t < s7.end) return 1.0 - smootherstep(s7.start + s7.duration * 0.58, s7.end - 0.4, t);
  return 0.0;
}

// ============================================================================
// SVG CHARTS (LARGE MOBILE-READABLE)
// ============================================================================
function buildSparklineSVG(t, metricType) {
  const W = 440, H = 76, pts = 44, dtWin = 18.0;
  function valFor(wan, tt) {
    const deg = wan === 2 ? wan2DegradationAt(tt) : 0;
    const n1 = Math.sin(tt * 2.1 + wan * 3.7) * 0.5 + Math.cos(tt * 4.3 + wan * 1.9) * 0.5;
    const n2 = Math.sin(tt * 5.7 + wan * 2.3);
    if (metricType === 'delay') {
      if (wan === 1) return 0.18 + n1 * 0.015;
      if (wan === 3) return 0.28 + n1 * 0.045;
      return 0.28 + n1 * 0.045 + deg * (0.56 + Math.abs(n2) * 0.10);
    }
    if (metricType === 'jitter') {
      if (wan === 1) return 0.10 + Math.abs(n1) * 0.015;
      if (wan === 3) return 0.24 + Math.abs(n1) * 0.06;
      return 0.24 + Math.abs(n1) * 0.06 + deg * (0.55 + Math.abs(n2) * 0.14);
    }
    if (metricType === 'loss') {
      if (wan === 1) return 0.06 + Math.max(0, n1) * 0.015;
      if (wan === 3) return 0.08 + Math.max(0, n1) * 0.025;
      return 0.08 + Math.max(0, n1) * 0.025 + deg * (0.68 + Math.max(0, n2) * 0.14);
    }
    if (wan === 1) return 0.80 + n1 * 0.025;
    if (wan === 3) return 0.72 + n1 * 0.04;
    return 0.72 + n1 * 0.04 - deg * (0.50 + Math.abs(n2) * 0.06);
  }
  function makePath(wan) {
    let d = '';
    for (let i = 0; i < pts; i++) {
      const frac = i / (pts - 1);
      const v = clamp(valFor(wan, Math.max(0, t - dtWin * (1 - frac))), 0.06, 0.94);
      const x = (frac * (W - 12) + 6).toFixed(1);
      const y = ((1 - v) * (H - 12) + 6).toFixed(1);
      d += (i === 0 ? `M${x},${y}` : ` L${x},${y}`);
    }
    return d;
  }
  const degNow = wan2DegradationAt(t);
  const w2Color = degNow > 0.55 ? '#EF4444' : degNow > 0.15 ? '#F59E0B' : '#0284C7';
  return `<svg class="chart-box" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
    <line x1="6" y1="20" x2="${W - 6}" y2="20" stroke="#E2E8F0" stroke-width="1.2" stroke-dasharray="4,4"/>
    <line x1="6" y1="38" x2="${W - 6}" y2="38" stroke="#E2E8F0" stroke-width="1.2" stroke-dasharray="4,4"/>
    <line x1="6" y1="56" x2="${W - 6}" y2="56" stroke="#E2E8F0" stroke-width="1.2" stroke-dasharray="4,4"/>
    <path d="${makePath(1)}" fill="none" stroke="#10B981" stroke-width="3.2" stroke-linecap="round"/>
    <path d="${makePath(3)}" fill="none" stroke="#6366F1" stroke-width="2.8" stroke-linecap="round" opacity="0.88"/>
    <path d="${makePath(2)}" fill="none" stroke="${w2Color}" stroke-width="3.8" stroke-linecap="round"/>
  </svg>`;
}

function buildCusumSVG(mode, progress) {
  const W = 940, H = 205;
  const padL = 56, padR = 24, padT = 22, padB = 34;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const yHdown = padT + plotH * (1 - 0.44);
  const yHup = padT + plotH * (1 - 0.80);

  const steps = 10;
  const visibleSteps = Math.max(1, Math.floor(progress * steps) + 1);
  const vals = mode === 'evac'
    ? [0.02, 0.05, 0.14, 0.22, 0.35, 0.49, 0.62, 0.70, 0.74, 0.76]
    : [0.04, 0.14, 0.25, 0.36, 0.48, 0.60, 0.72, 0.84, 0.90, 0.93];
  const thresh = mode === 'evac' ? 0.44 : 0.80;

  let curveD = '', dots = '', tx = null, ty = null;
  for (let i = 0; i < Math.min(steps, visibleSteps); i++) {
    const x = padL + (i / (steps - 1)) * plotW;
    const y = padT + plotH * (1 - vals[i]);
    curveD += (i === 0 ? `M${x.toFixed(1)},${y.toFixed(1)}` : ` L${x.toFixed(1)},${y.toFixed(1)}`);
    const crossed = vals[i] >= thresh;
    const fillCol = crossed ? (mode === 'evac' ? '#EF4444' : '#10B981') : (mode === 'evac' ? '#4F46E5' : '#0284C7');
    dots += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="6.5" fill="${fillCol}" stroke="#FFFFFF" stroke-width="2.2"/>`;
    if (crossed && tx === null) { tx = x; ty = y; }
  }

  return `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;background:#F8FAFC;border:1.5px solid #E2E8F0;border-radius:12px;">
    <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${H - padB}" stroke="#94A3B8" stroke-width="2"/>
    <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="#94A3B8" stroke-width="2"/>
    <line x1="${padL}" y1="${yHup.toFixed(1)}" x2="${W - padR}" y2="${yHup.toFixed(1)}" stroke="#0D9488" stroke-width="2.5" stroke-dasharray="9,6"/>
    <text x="${padL + 12}" y="${(yHup - 8).toFixed(1)}" font-size="16" font-weight="800" fill="#0F766E">Ambang Pemulihan h↑ (Lebih Ketat)</text>
    <line x1="${padL}" y1="${yHdown.toFixed(1)}" x2="${W - padR}" y2="${yHdown.toFixed(1)}" stroke="#DC2626" stroke-width="2.5" stroke-dasharray="9,6"/>
    <text x="${W - padR - 4}" y="${(yHdown + 21).toFixed(1)}" text-anchor="end" font-size="16" font-weight="800" fill="#B91C1C">Ambang Evakuasi h↓</text>
    <path d="${curveD}" fill="none" stroke="${mode === 'evac' ? '#4F46E5' : '#0284C7'}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
    ${dots}
    ${tx !== null ? `<circle cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="13" fill="none" stroke="${mode === 'evac' ? '#EF4444' : '#10B981'}" stroke-width="3"/>` : ''}
    <text x="${padL - 10}" y="${padT + 12}" text-anchor="end" font-size="16" font-weight="800" fill="#475569">${mode === 'evac' ? 'S↓' : 'S↑'}</text>
    <text x="${padL + plotW / 2}" y="${H - 9}" text-anchor="middle" font-size="16" font-weight="700" fill="#475569">Siklus Pengamatan Berurutan (k₁, k₂, ..., kₙ)</text>
  </svg>`;
}

// ============================================================================
// HUD UPDATER (BOTTOM-DOCKED MOBILE DASHBOARD)
// ============================================================================
const scenePill = document.getElementById('scene-pill');
const sceneTitle = document.getElementById('scene-title');
const hudBottom = document.getElementById('hud-bottom');
const closingOverlay = document.getElementById('closing-overlay');
const subtitleBar = document.getElementById('subtitle-bar');
const progressFill = document.getElementById('progress-fill');

function updateHUD(t, scIdx, u) {
  progressFill.style.width = `${clamp((t / TIMELINE.total_duration) * 100, 0, 100).toFixed(2)}%`;
  const deg = wan2DegradationAt(t);
  const adap = adaptationAt(t);

  const bdgW2 = document.getElementById('bdg-wan2');
  const dotW2 = document.getElementById('dot-wan2');
  if (deg > 0.65) {
    bdgW2.textContent = scIdx >= 5 && scIdx <= 6 ? 'DEGRADASI (AKTIF)' : 'DEGRADASI';
    bdgW2.className = 'nl-badge badge-bad';
    dotW2.style.background = '#EF4444';
  } else if (deg > 0.15) {
    bdgW2.textContent = scIdx === 7 ? 'MEMBAIK' : 'MENURUN';
    bdgW2.className = 'nl-badge ' + (scIdx === 7 ? 'badge-rec' : 'badge-warn');
    dotW2.style.background = scIdx === 7 ? '#0284C7' : '#F59E0B';
  } else {
    bdgW2.textContent = 'STABIL';
    bdgW2.className = 'nl-badge badge-ok';
    dotW2.style.background = '#10B981';
  }

  const bdgCtrl = document.getElementById('bdg-ctrl');
  const ctrlStates = {
    1: ['STANDBY', 'badge-ctrl'], 2: ['MONITORING', 'badge-ctrl'], 3: ['MENGAMATI', 'badge-warn'],
    4: ['ANALISIS', 'badge-ctrl'], 5: ['UPDATE PCC', 'badge-rec'], 6: ['ADAPTIF', 'badge-ok'],
    7: ['PEMULIHAN', 'badge-rec'], 8: ['STABIL', 'badge-ok'],
  };
  bdgCtrl.textContent = ctrlStates[scIdx][0];
  bdgCtrl.className = 'nl-badge ' + ctrlStates[scIdx][1];

  const bdgRouter = document.getElementById('bdg-router');
  bdgRouter.textContent = adap > 0.5 ? 'PCC ADAPTIF' : 'PCC NOMINAL';
  bdgRouter.className = 'nl-badge ' + (adap > 0.5 ? 'badge-ok' : 'badge-rec');

  const headers = {
    1: ['ADEGAN 1 / 7', 'good', 'Kondisi Jaringan Normal · PCC Multi-WAN'],
    2: ['ADEGAN 2 / 7', 'ctrl', 'Monitoring Server Controller via API-SSL'],
    3: ['ADEGAN 3 / 7', 'danger', 'Simulasi Gangguan WAN2 (Starlink A)'],
    4: ['ADEGAN 4 / 7', 'ctrl', 'Histeresis Asimetris Sekuensial'],
    5: ['ADEGAN 5 / 7', 'good', 'Redistribusi Koneksi via MikroTik'],
    6: ['ADEGAN 6 / 7', 'good', 'Kondisi Jaringan Setelah Adaptasi'],
    7: ['ADEGAN 7 / 7', 'ctrl', 'Pemulihan WAN2 & Pencegahan Flapping'],
    8: ['PENUTUP', 'good', 'Adaptive Multi-WAN Load Balancing'],
  };
  const h = headers[scIdx];
  scenePill.textContent = h[0];
  scenePill.className = 'scene-pill ' + h[1];
  sceneTitle.textContent = h[2];

  if (scIdx === 8) {
    closingOverlay.style.opacity = smoothstep(0.05, 0.25, u).toFixed(2);
    hudBottom.style.display = 'none';
  } else {
    closingOverlay.style.opacity = '0';
    hudBottom.style.display = 'flex';
  }

  const wanLegend = `<div class="wan-legend-row">
    <span class="wl-item"><span class="wl-swatch" style="background:#10B981"></span>WAN1 FO (ether3-ISP-C)</span>
    <span class="wl-item"><span class="wl-swatch" style="background:${deg > 0.55 ? '#EF4444' : deg > 0.15 ? '#F59E0B' : '#0284C7'}"></span>WAN2 SL-A (ether1-ISP-A)</span>
    <span class="wl-item"><span class="wl-swatch" style="background:#6366F1"></span>WAN3 SL-B (ether2-ISP-B)</span>
  </div>`;

  if (scIdx === 1) {
    hudBottom.innerHTML = `
      <div class="hud-header"><div class="hud-title">Indikator Kualitas Jaringan (Real-Time)</div><div class="hud-tag badge-ok">3 WAN AKTIF</div></div>
      ${wanLegend}
      <div class="metric-grid">
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Latency / Delay</span><span class="mc-state badge-ok">Stabil</span></div>${buildSparklineSVG(t, 'delay')}</div>
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Jitter</span><span class="mc-state badge-ok">Rendah</span></div>${buildSparklineSVG(t, 'jitter')}</div>
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Packet Loss</span><span class="mc-state badge-ok">Minimal</span></div>${buildSparklineSVG(t, 'loss')}</div>
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Throughput</span><span class="mc-state badge-ok">Optimal</span></div>${buildSparklineSVG(t, 'throughput')}</div>
      </div>
      <div class="alloc-row">
        <div class="alloc-item"><span class="alloc-lbl">WAN1 Fiber Optic</span><div class="alloc-track"><div class="alloc-fill" style="width:66%;background:#10B981"></div></div><span class="alloc-note">Nominal Aktif</span></div>
        <div class="alloc-item"><span class="alloc-lbl">WAN2 Starlink A</span><div class="alloc-track"><div class="alloc-fill" style="width:66%;background:#0284C7"></div></div><span class="alloc-note">Nominal Aktif</span></div>
        <div class="alloc-item"><span class="alloc-lbl">WAN3 Starlink B</span><div class="alloc-track"><div class="alloc-fill" style="width:66%;background:#6366F1"></div></div><span class="alloc-note">Nominal Aktif</span></div>
      </div>
    `;
  } else if (scIdx === 2) {
    const activeStep = Math.min(5, Math.floor(u * 5.2) + 1);
    const stepsText = [
      'Pengambilan data statistik setiap WAN via API-SSL',
      'Pengukuran kualitas jaringan melalui probe aktif',
      'Pengolahan delay, jitter, packet loss, & throughput',
      'Analisis perubahan kondisi (pengamatan berurutan)',
      'Pencatatan hasil pengamatan & log keputusan',
    ];
    hudBottom.innerHTML = `
      <div class="hud-header"><div class="hud-title">Dashboard Monitoring Server Controller</div><div class="hud-tag badge-ctrl">API-SSL STREAM</div></div>
      <div class="step-list">
        ${stepsText.map((txt, i) => {
          const n = i + 1;
          const cls = n < activeStep ? 'done' : n === activeStep ? 'active' : '';
          return `<div class="step-item ${cls}"><span class="step-num">${n < activeStep ? '✓' : n}</span><span>${txt}</span></div>`;
        }).join('')}
      </div>
      ${wanLegend}
      <div class="metric-grid">
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Latency / Delay</span><span class="mc-state badge-ok">Terpantau</span></div>${buildSparklineSVG(t, 'delay')}</div>
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Throughput</span><span class="mc-state badge-ok">Terpantau</span></div>${buildSparklineSVG(t, 'throughput')}</div>
      </div>
    `;
  } else if (scIdx === 3) {
    const stCls = deg > 0.55 ? 'badge-bad' : 'badge-warn';
    hudBottom.innerHTML = `
      <div class="hud-header"><div class="hud-title">Gangguan Terkontrol — WAN2 Starlink A</div><div class="hud-tag ${stCls}">${deg > 0.55 ? 'KUALITAS MEMBURUK' : 'TREN MENURUN'}</div></div>
      ${wanLegend}
      <div class="metric-grid">
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Latency / Delay</span><span class="mc-state ${stCls}">Meningkat ↑</span></div>${buildSparklineSVG(t, 'delay')}</div>
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Jitter</span><span class="mc-state ${stCls}">Meningkat ↑</span></div>${buildSparklineSVG(t, 'jitter')}</div>
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Packet Loss</span><span class="mc-state ${stCls}">Bertambah ↑</span></div>${buildSparklineSVG(t, 'loss')}</div>
        <div class="metric-card"><div class="metric-card-head"><span class="mc-name">Throughput</span><span class="mc-state ${stCls}">Menurun ↓</span></div>${buildSparklineSVG(t, 'throughput')}</div>
      </div>
      <div style="background:#FFFBEB;border:1.5px solid #F59E0B;border-radius:11px;padding:11px 16px;font-size:15.5px;font-weight:700;color:#92400E;">
        WAN2 (ether1-ISP-A) tidak langsung diputus — WAN1 &amp; WAN3 stabil, sementara Server Controller mengamati tren degradasi secara berurutan.
      </div>
    `;
  } else if (scIdx === 4) {
    const b1 = u > 0.14, b2 = u > 0.36, b3 = u > 0.58, b4 = u > 0.78;
    hudBottom.innerHTML = `
      <div class="hud-header"><div class="hud-title">Analisis Histeresis Asimetris Sekuensial</div><div class="hud-tag badge-ctrl">DECISION ENGINE</div></div>
      ${buildCusumSVG('evac', clamp(u * 1.12, 0, 1))}
      <div class="chips-row">
        <span class="chip">✓ Pengamatan Berurutan (Bukan 1 Sampel)</span>
        <span class="chip">✓ Headroom WAN1 &amp; WAN3</span>
        <span class="chip">✓ Komitmen Sesi Aktif</span>
      </div>
      <div class="decision-stack">
        <div class="dec-badge ${b1 ? 'lit-red' : ''}">DEGRADATION DETECTED</div>
        <div class="dec-badge ${b2 ? 'lit-indigo' : ''}">SEQUENTIAL OBSERVATION</div>
        <div class="dec-badge ${b3 ? 'lit-amber' : ''}">ASYMMETRIC THRESHOLD</div>
        <div class="dec-badge ${b4 ? 'lit-teal' : ''}">ADAPTIVE ALLOCATION DECISION</div>
      </div>
    `;
  } else if (scIdx === 5) {
    const activeStep = Math.min(4, Math.floor(u * 4.4) + 1);
    const stepsText = [
      'Controller menghitung ulang rasio pembagian koneksi',
      'Evaluasi distribusi baru berbasis kualitas & kapasitas',
      'Pembaruan aturan PCC pada MikroTik via API-SSL',
      'Penerapan pembagian baru khusus untuk sesi baru',
    ];
    hudBottom.innerHTML = `
      <div class="hud-header"><div class="hud-title">Redistribusi Koneksi via API-SSL → MikroTik</div><div class="hud-tag badge-rec">SESSION-PRESERVING</div></div>
      <div class="step-list">
        ${stepsText.map((txt, i) => {
          const n = i + 1;
          const cls = n < activeStep ? 'done' : n === activeStep ? 'active' : '';
          return `<div class="step-item ${cls}"><span class="step-num">${n < activeStep ? '✓' : n}</span><span>${txt}</span></div>`;
        }).join('')}
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
        <div style="background:#FFFBEB;border:1.5px solid #F59E0B;border-radius:11px;padding:11px 14px;">
          <div style="font-size:15.5px;font-weight:800;color:#92400E;">◆ SESI LAMA</div>
          <div style="font-size:14.5px;font-weight:600;color:#78350F;margin-top:3px;">Tetap di jalur WAN asal selama sesi berlangsung.</div>
        </div>
        <div style="background:#F0F9FF;border:1.5px solid #0284C7;border-radius:11px;padding:11px 14px;">
          <div style="font-size:15.5px;font-weight:800;color:#075985;">● SESI BARU</div>
          <div style="font-size:14.5px;font-weight:600;color:#0C4A6E;margin-top:3px;">Diarahkan lebih banyak ke WAN1 &amp; WAN3; WAN2 tetap aktif.</div>
        </div>
      </div>
    `;
  } else if (scIdx === 6) {
    hudBottom.innerHTML = `
      <div class="hud-header"><div class="hud-title">Perbandingan Sebelum vs Sesudah Adaptasi</div><div class="hud-tag badge-ok">ADAPTASI STABIL</div></div>
      <div class="alloc-row">
        <div class="alloc-item"><span class="alloc-lbl">WAN1 Fiber Optic</span><div class="alloc-track"><div class="alloc-fill" style="width:92%;background:#10B981"></div></div><span class="alloc-note">Porsi Lebih Besar</span></div>
        <div class="alloc-item"><span class="alloc-lbl">WAN3 Starlink B</span><div class="alloc-track"><div class="alloc-fill" style="width:86%;background:#6366F1"></div></div><span class="alloc-note">Porsi Lebih Besar</span></div>
        <div class="alloc-item"><span class="alloc-lbl">WAN2 Starlink A</span><div class="alloc-track"><div class="alloc-fill" style="width:22%;background:#F59E0B"></div></div><span class="alloc-note">Terpantau · Kecil</span></div>
      </div>
      <table class="cmp-table">
        <thead><tr><th>Parameter</th><th>Sebelum Adaptasi</th><th>Sesudah Adaptasi</th></tr></thead>
        <tbody>
          <tr><td>Delay &amp; Jitter Sesi Baru</td><td class="cmp-bad">Terekspos WAN2 ↑</td><td class="cmp-good">Terjaga / Menurun</td></tr>
          <tr><td>Paparan Packet Loss</td><td class="cmp-bad">Meningkat</td><td class="cmp-good">Paparan Berkurang</td></tr>
          <tr><td>Throughput Klien</td><td class="cmp-bad">Menurun</td><td class="cmp-good">Lebih Stabil</td></tr>
          <tr><td>Perubahan Konfigurasi</td><td class="cmp-bad">Rentan Berulang</td><td class="cmp-good">Minimal &amp; Terkendali</td></tr>
          <tr><td>Koneksi Jalur Asal</td><td class="cmp-bad">—</td><td class="cmp-good">Sesi Lama Terjaga</td></tr>
        </tbody>
      </table>
    `;
  } else if (scIdx === 7) {
    const restored = u > 0.62;
    hudBottom.innerHTML = `
      <div class="hud-header"><div class="hud-title">Pemulihan WAN2 &amp; Anti-Flapping (h↑ &gt; h↓)</div><div class="hud-tag ${restored ? 'badge-ok' : 'badge-rec'}">${restored ? 'PEMULIHAN BERTAHAP' : 'OBSERVASI STABILITAS'}</div></div>
      ${buildCusumSVG('rec', clamp(u * 1.15, 0, 1))}
      <div class="alloc-row">
        <div class="alloc-item"><span class="alloc-lbl">WAN1 Fiber Optic</span><div class="alloc-track"><div class="alloc-fill" style="width:${lerp(92, 68, 1 - adap).toFixed(0)}%;background:#10B981"></div></div><span class="alloc-note">Seimbang Kembali</span></div>
        <div class="alloc-item"><span class="alloc-lbl">WAN2 Starlink A</span><div class="alloc-track"><div class="alloc-fill" style="width:${lerp(22, 66, 1 - adap).toFixed(0)}%;background:#0284C7"></div></div><span class="alloc-note">${restored ? 'Pulih Bertahap' : 'Ditahan (Verifikasi)'}</span></div>
        <div class="alloc-item"><span class="alloc-lbl">WAN3 Starlink B</span><div class="alloc-track"><div class="alloc-fill" style="width:${lerp(86, 68, 1 - adap).toFixed(0)}%;background:#6366F1"></div></div><span class="alloc-note">Seimbang Kembali</span></div>
      </div>
    `;
  }

  let activeCue = '';
  for (const c of (TIMELINE.cues || [])) {
    if (t >= c.start && t <= c.end) { activeCue = c.text; break; }
  }
  if (activeCue) {
    subtitleBar.textContent = activeCue;
    subtitleBar.style.opacity = '1';
  } else {
    subtitleBar.style.opacity = '0';
  }
}

// ============================================================================
// PORTRAIT 9:16 CAMERA CHOREOGRAPHY (3D TOPOLOGY FRAMED CLEANLY IN UPPER 52%!)
// ============================================================================
// Because the bottom HUD occupies the lower ~42% of the 1920px height, we aim lookAt.z
// further south (+5..+6) so the 3D architecture projects crisply into the UPPER half (y=200..1080)!
const CAM_POSES = {
  1: { p0: [ 0.0, 23.0, 26.8], p1: [ 0.6, 22.4, 26.0], t0: [ 0.0, 0.0, 4.8], t1: [ 0.0, 0.0, 4.6] },
  2: { p0: [ 1.2, 23.0, 27.0], p1: [ 2.0, 22.4, 26.2], t0: [ 0.6, 0.0, 5.4], t1: [ 1.0, 0.0, 5.4] },
  3: { p0: [-0.4, 15.8, 15.6], p1: [-0.6, 15.2, 14.8], t0: [-0.6, 0.4, -0.4], t1: [-0.6, 0.4, -0.6] },
  4: { p0: [ 5.8, 10.6, 14.2], p1: [ 7.0,  9.8, 13.0], t0: [ 4.8, 1.0,  3.2], t1: [ 5.2, 1.0,  3.2] },
  5: { p0: [ 0.2, 22.0, 25.6], p1: [-0.2, 22.4, 26.0], t0: [ 0.0, 0.2, 4.4], t1: [ 0.0, 0.2, 4.6] },
  6: { p0: [ 0.0, 22.8, 26.6], p1: [ 0.6, 22.4, 26.0], t0: [ 0.0, 0.0, 4.8], t1: [ 0.0, 0.0, 4.8] },
  7: { p0: [ 0.4, 21.8, 25.4], p1: [ 0.0, 22.6, 26.4], t0: [ 0.2, 0.2, 4.4], t1: [ 0.0, 0.1, 4.6] },
  8: { p0: [-0.2, 23.8, 27.8], p1: [ 0.6, 24.4, 28.4], t0: [ 0.0, 0.0, 4.2], t1: [ 0.0, 0.0, 4.5] },
};

function updateCamera(t, scIdx, u) {
  const pose = CAM_POSES[scIdx];
  const prevPose = CAM_POSES[Math.max(1, scIdx - 1)];
  const blend = scIdx === 1 ? 1.0 : smootherstep(0.0, 0.18, u);
  const drift = smootherstep(0.0, 1.0, u);
  const curPos = [lerp(pose.p0[0], pose.p1[0], drift), lerp(pose.p0[1], pose.p1[1], drift), lerp(pose.p0[2], pose.p1[2], drift)];
  const curTgt = [lerp(pose.t0[0], pose.t1[0], drift), lerp(pose.t0[1], pose.t1[1], drift), lerp(pose.t0[2], pose.t1[2], drift)];
  camera.position.set(lerp(prevPose.p1[0], curPos[0], blend), lerp(prevPose.p1[1], curPos[1], blend), lerp(prevPose.p1[2], curPos[2], blend));
  camera.lookAt(lerp(prevPose.t1[0], curTgt[0], blend), lerp(prevPose.t1[1], curTgt[1], blend), lerp(prevPose.t1[2], curTgt[2], blend));
}

// ============================================================================
// MAIN FRAME STEPPER: window.renderAt(t)
// ============================================================================
window.renderAt = function (t) {
  const { u, idx: scIdx } = getSceneAt(t);
  const deg = wan2DegradationAt(t);
  const adap = adaptationAt(t);

  updateCamera(t, scIdx, u);

  const colHealthy = new THREE.Color('#0D9488');
  const colWarn = new THREE.Color('#F59E0B');
  const colBad = new THREE.Color('#EF4444');
  const wan2Col = deg < 0.5 ? colHealthy.clone().lerp(colWarn, deg * 2) : colWarn.clone().lerp(colBad, (deg - 0.5) * 2);

  linkWan2.mat.color.copy(wan2Col);
  linkWan2.mat.emissive.copy(wan2Col);
  linkWan2.mat.emissiveIntensity = 0.25 + deg * 0.45;
  devWan2.ringMat.color.copy(wan2Col);
  devWan2.ledMat.color.copy(wan2Col);

  [devWan2, devWan3].forEach((st, si) => {
    const isDeg = si === 0 ? deg : 0;
    st.rings.forEach((r, ri) => {
      const cyc = (t * (0.9 - isDeg * 0.35) + ri * 0.33) % 1.0;
      r.position.y = 0.22 + cyc * 1.15;
      const scScale = 0.65 + cyc * 0.85;
      r.scale.set(scScale, scScale, 1);
    });
  });
  const fPulse = 0.92 + Math.sin(t * 3.5) * 0.08;
  devWan1.ring.scale.set(fPulse, fPulse, 1);

  const ctrlFocus = scIdx === 4 ? 0.90 : (scIdx === 2 || scIdx === 7 ? 0.42 : 0.10);
  devCtrl.haloMat1.opacity = ctrlFocus;
  devCtrl.haloMat2.opacity = ctrlFocus * 0.85;
  devCtrl.haloGroup.rotation.y = t * 0.85;
  devCtrl.haloGroup.position.y = 3.05 + Math.sin(t * 2.4) * 0.06;

  const apiActive = scIdx >= 2;
  apiDashMat.emissiveIntensity = apiActive ? (0.45 + Math.sin(t * 5.0) * 0.2) : 0.12;
  apiPackets.forEach((ap, i) => {
    if (!apiActive) { ap.mesh.visible = false; return; }
    ap.mesh.visible = true;
    const pos = apiCurve.getPoint((t * 0.36 + ap.phaseOffset) % 1.0);
    ap.mesh.position.copy(pos); ap.mesh.position.y += 0.10;
    ap.mesh.rotation.y = t * 2.5 + i;
  });

  let cmdActive = false, cmdU = 0;
  if (scIdx === 5 && u >= 0.14 && u <= 0.56) { cmdActive = true; cmdU = (u - 0.14) / 0.42; }
  else if (scIdx === 7 && u >= 0.56 && u <= 0.86) { cmdActive = true; cmdU = (u - 0.56) / 0.30; }
  if (cmdActive) {
    cmdPulse.visible = true;
    const pos = apiCurve.getPoint(clamp(1.0 - cmdU, 0, 1));
    cmdPulse.position.copy(pos); cmdPulse.position.y += 0.14;
    const s = 1.0 + Math.sin(cmdU * Math.PI) * 0.45;
    cmdPulse.scale.set(s, s, s);
  } else { cmdPulse.visible = false; }

  let shock = 0;
  if (scIdx === 5 && u > 0.52 && u < 0.82) shock = (u - 0.52) / 0.30;
  if (scIdx === 7 && u > 0.82) shock = (u - 0.82) / 0.18;
  if (shock > 0) {
    devRouter.pulseRingMat.opacity = (1 - shock) * 0.85;
    const rs = 0.7 + shock * 1.15;
    devRouter.pulseRing.scale.set(rs, rs, 1);
  } else { devRouter.pulseRingMat.opacity = 0; }

  const showSessionSplit = scIdx >= 5 && scIdx <= 7;
  prodPackets.forEach((pk, idx) => {
    pk.mesh.visible = true;
    const rawU = (t * pk.speed + pk.phaseOffset) % 1.0;
    let wanIdx;
    if (pk.isLegacyCandidate && showSessionSplit) {
      wanIdx = idx % 3;
    } else {
      const w2Threshold = lerp(0.333, 0.09, adap);
      const w1Threshold = w2Threshold + (1 - w2Threshold) * 0.54;
      if (pk.seed < w2Threshold) wanIdx = 1;
      else if (pk.seed < w1Threshold) wanIdx = 0;
      else wanIdx = 2;
    }
    const dropped = (wanIdx === 1 && deg > 0.35 && rawU > 0.66 && (idx % 4 === 1));
    const pos = sampleProductionPath(pk.clientIdx, wanIdx, rawU);
    pk.mesh.position.copy(pos); pk.mesh.position.y += 0.14;

    if (dropped) {
      const fade = clamp(1 - (rawU - 0.66) / 0.18, 0, 1);
      pk.mesh.material = matPktLoss;
      pk.mesh.scale.setScalar(0.15 + fade * 1.05);
      if (fade <= 0.02) pk.mesh.visible = false;
    } else if (showSessionSplit) {
      pk.mesh.material = pk.isLegacyCandidate ? matPktOld : matPktNew;
      pk.mesh.scale.setScalar(pk.isLegacyCandidate ? 1.15 : 1.0);
      if (pk.isLegacyCandidate) pk.mesh.rotation.y = t * 3.0 + idx;
    } else {
      pk.mesh.material = (wanIdx === 1 && deg > 0.45 && rawU > 0.52) ? matPktLoss : matPktNormal;
      pk.mesh.scale.setScalar(1.0);
    }
  });

  renderer.render(scene, camera);
  updateHUD(t, scIdx, u);

  // Measure actual top of bottom HUD / closing card so labels NEVER collide!
  const activeBox = scIdx === 8 ? closingOverlay : hudBottom;
  const hudTopY = activeBox.getBoundingClientRect().top || 1200;
  projectLabels(scIdx, hudTopY);
};
