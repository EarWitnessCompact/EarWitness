// Scroll-driven 3D scene for Earwitness compact (three.js).
// The model (model/earwitness.glb) comes from docs/src/case.py, mode "web": the case parts, the
// battery, gap pad, magnets, clip plate, keeper, and the board as a slab with images of the KiCad model.
// Coordinates below are in the case frame of case.py: mm, origin at the centre of the outline,
// +y toward the microphone end, +z out of the front. KiCad board points are converted with kc().
import * as THREE from "three";
import { GLTFLoader } from "./vendor/three/examples/jsm/loaders/GLTFLoader.js";
import { RoomEnvironment } from "./vendor/three/examples/jsm/environments/RoomEnvironment.js";

const show = document.getElementById("show");
const canvas = document.getElementById("c");
const labelBox = document.getElementById("labels");
const caps = [...document.querySelectorAll(".cap")];
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

// The classic script in index.html waits for window.ew3d; if this module never runs (import or
// importmap failure), it switches the page to the still picture on its own.
window.ew3d = "started";
function fail() {
  window.ew3d = "failed";
  const h = document.documentElement; h.classList.remove("try3d", "has3d"); h.classList.add("no3d");
}
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); }
catch (e) { fail(); }

if (renderer) { try { start(); } catch (e) { fail(); } }

function start() {
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.NeutralToneMapping;
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb0b0b8, 0.6));
  const sun = new THREE.DirectionalLight(0xffffff, 1.4); sun.position.set(-1, 2, 3); scene.add(sun);
  const camera = new THREE.PerspectiveCamera(30, 1, 1, 2000);

  const spin = new THREE.Group(); scene.add(spin);       // turns the whole device
  const root = new THREE.Group(); spin.add(root);         // case frame; moved to centre the board
  const model = new THREE.Group(); model.rotation.x = Math.PI / 2; root.add(model);   // glTF Y-up -> case frame
  const g = (x, y, z) => new THREE.Vector3(x, z, -y);     // case frame -> glTF frame (inside model)

  // board: KiCad (x, y) in mm -> case frame; side F is the top face (z 0.8), side B the bottom (z 0)
  const BX = -10.9;
  const kc = (x, y, side) => [x - 16.5 + BX, 16.5 - y, side === "F" ? 0.8 : 0];

  const PARTS = [   // name in the model, label, where it goes when the device opens (mm, case frame)
    ["front_cover", "Front cover", [0, 0, 54]],
    ["board", "Circuit board", [0, 0, 34]],
    ["pad", "Gap pad", [-3, -9, 24]],
    ["cell", "Battery, 180 mAh", [0, 0, 16]],
    ["back_shell", "Back shell", [0, 0, 0]],
    ["magnet_1", "Magnets", [0, 0, -15]],
    ["magnet_2", null, [0, 0, -15]],
    ["clip", "Clip plate", [0, 0, -32]],
    ["keeper", "Keeper", [0, 0, -48]],
  ];
  const SPOTS = [   // what is on the board
    ["F", 16.5, 7.2, "nRF5340 Bluetooth module"],
    ["F", 1.4, 18.3, "USB-C, charging and files"],
    ["F", 27.0, 24.4, "Battery charger"],
    ["F", 26.0, 18.6, "3.3 V converter"],
    ["F", 30.05, 12.0, "Button"],
    ["F", 4.5, 26.7, "Status lights"],
    ["B", 4.2, 5.0, "Microphone"],
    ["B", 28.8, 5.0, "Microphone"],
    ["B", 16.5, 26.6, "microSD card"],
    ["B", 25.4, 14.2, "8 MB memory"],
    ["B", 28.5, 21.0, "Battery socket"],
  ];

  const parts = {}; const labels = []; const spots = [];
  new GLTFLoader().load("model/earwitness.glb", (gltf) => { try { setup(gltf); } catch (e) { fail(); } }, undefined, fail);
  function setup(gltf) {
    if (window.ew3d === "failed") return;
    window.ew3d = "running"; document.documentElement.classList.add("has3d");
    model.add(gltf.scene);
    for (const [name, text, d] of PARTS) {
      const o = gltf.scene.getObjectByName(name);
      if (!o) continue;
      const mats = [];
      o.traverse((m) => { if (m.isMesh) { m.material = m.material.clone(); m.material.transparent = true; mats.push(m.material); } });
      model.updateMatrixWorld(true);
      const anchor = new THREE.Object3D();   // label anchor: right end of the part, at mid height
      const box = new THREE.Box3().setFromObject(o);
      anchor.position.copy(o.worldToLocal(new THREE.Vector3(box.max.x, (box.min.y + box.max.y) / 2, (box.min.z + box.max.z) / 2)));
      o.add(anchor);
      parts[name] = { o, home: o.position.clone(), d: g(...d), mats };
      if (text) labels.push({ anchor, el: tag("part", text) });
    }
    for (const [side, x, y, text] of SPOTS) {
      const a = new THREE.Object3D(); a.position.copy(g(...kc(x, y, side)));
      parts.board.o.add(a);
      const n = new THREE.Vector3(0, side === "F" ? 1 : -1, 0);   // face normal, glTF frame
      spots.push({ a, side, n, el: tag("spot", text) });
    }
    resize(); loop();
  }

  function tag(kind, text) {
    const el = document.createElement("div"); el.className = kind; el.innerHTML = `<i></i><span>${text}</span>`;
    labelBox.appendChild(el); return el;
  }

  // ---- timeline
  const ease = (t) => t * t * (3 - 2 * t);
  const seg = (p, a, b) => ease(Math.min(1, Math.max(0, (p - a) / (b - a))));
  const mix = (a, b, t) => a + (b - a) * t;
  let target = 0, p = 0, last = performance.now();

  function progress() {
    const r = show.getBoundingClientRect(), span = r.height - innerHeight;
    return span > 0 ? Math.min(1, Math.max(0, -r.top / span)) : 0;
  }
  addEventListener("scroll", () => { target = progress(); }, { passive: true });

  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  addEventListener("resize", resize);

  const tmp = new THREE.Vector3(), nrm = new THREE.Vector3(), camDir = new THREE.Vector3();
  function place(el, v, show_, dx = 0) {
    tmp.copy(v).project(camera);
    const x = Math.min((tmp.x * 0.5 + 0.5) * canvas.clientWidth + dx, canvas.clientWidth - el.offsetWidth - 8);   // keep on screen
    el.style.transform = `translate(${x}px, ${(-tmp.y * 0.5 + 0.5) * canvas.clientHeight}px)`;
    el.classList.toggle("on", show_);
  }

  function loop() {
    requestAnimationFrame(loop);
    target = progress();
    const now = performance.now(), dt = Math.min(0.1, (now - last) / 1000); last = now;
    p += (target - p) * (reduce ? 1 : 1 - Math.exp(-dt * 5));
    const t = now / 1000;

    // chapters (see the captions in index.html)
    const edge = seg(p, 0.1, 0.17) - seg(p, 0.24, 0.3);          // turn to the thin edge and back
    const open = seg(p, 0.28, 0.42) - seg(p, 0.82, 0.9);         // open, later close
    const focus = seg(p, 0.52, 0.58) - seg(p, 0.8, 0.85);        // zoom onto the board
    const flip = seg(p, 0.66, 0.72);                             // board: top -> bottom
    const back = seg(p, 0.84, 0.92);                             // show the back with the clip plate
    const idle = Math.sin(t * 0.5) * 0.06 * (1 - focus);

    // device orientation
    let rx = mix(-0.62, -0.08, edge), ry = mix(-0.5 + idle, 1.48, edge), rz = mix(-0.12, 0, edge);
    rx = mix(rx, -1.02, open * (1 - focus)); ry = mix(ry, 0.42 + idle, open * (1 - focus));
    rx = mix(rx, -0.32, focus); ry = mix(ry, mix(0.12, Math.PI - 0.12, flip), focus); rz = mix(rz, 0, focus);
    rx = mix(rx, -0.5, back); ry = mix(ry, Math.PI + 0.55, back);
    spin.rotation.set(rx, ry, rz);

    // parts
    for (const k in parts) {
      const q = parts[k], isAcc = k === "clip" || k === "keeper";
      const e = open;
      q.o.position.copy(q.home).addScaledVector(q.d, e);
      let a = isAcc ? Math.max(seg(p, 0.3, 0.4) * (1 - seg(p, 0.82, 0.86)), k === "clip" ? back : 0) : 1;
      if (k !== "board") a *= 1 - focus;
      for (const m of q.mats) { m.opacity = a; m.depthWrite = a > 0.5; }
      q.o.visible = a > 0.01;
    }
    // centre on the board while it is in focus
    root.position.set(-BX * focus, 0, -(0.4 + 34 * open) * focus);

    // camera: fit what is shown into part of the frame (mm), and place it above or below the middle
    const T = 2 * Math.tan(THREE.MathUtils.degToRad(15)), A = camera.aspect;
    const narrow = A < 1;                       // phones: use more of the width
    const fitd = (w, h, fw, fh, boost = 1.75) => Math.max(w / (Math.min(0.9, fw * (narrow ? boost : 1)) * A), h / fh) / T;
    let dist = mix(fitd(66, 48, 0.46, 0.44), fitd(80, 150, 0.62, 0.68, 1.0), open);
    dist = mix(dist, fitd(44, 40, 0.7, 0.6), focus);
    const hero = 1 - seg(p, 0.04, 0.12);
    const yc = mix(0.08, -0.12, hero);          // + moves the object up the screen (fraction of the frame)
    const xc = narrow ? 0.12 * open * (1 - focus) : 0;   // room on the right for the part names
    const cx = xc * dist * T * A, cy = -yc * dist * T;
    camera.position.set(cx, cy, dist); camera.lookAt(cx, cy, 0);

    renderer.render(scene, camera);

    // part labels while open, board callouts while in focus
    const lab = open > 0.97 && focus < 0.03 && p < 0.52;
    for (const l of labels) place(l.el, l.anchor.getWorldPosition(nrm), lab, 10);
    camera.getWorldDirection(camDir);
    for (const s of spots) {
      s.a.getWorldPosition(nrm);
      const facing = s.n.clone().transformDirection(s.a.matrixWorld).dot(camDir) < -0.3;
      const want = focus > 0.95 && (s.side === "F" ? flip < 0.05 : flip > 0.95);
      place(s.el, nrm, want && facing);
    }

    for (const c of caps) {
      const on = p >= +c.dataset.in && p < +c.dataset.out;
      c.classList.toggle("on", on);
    }
  }
}
