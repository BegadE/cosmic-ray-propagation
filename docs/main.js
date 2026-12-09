import * as THREE from './vendor/three.module.js';

const $ = id => document.getElementById(id);
const state = { time: 0, playing: false, end: 5, speed: 1, view: '3d', band: 'all',
  yaw: .77, pitch: .50, distance: 2.8 };
let data, paths, colors, heatMax, views, lastTime = 0, lastPlot = -Infinity, generation = 0;
const cache = new Map();
const labels = { localized: 'Localized', single: 'Single-mode', multimode: 'Multimode' };
const formulas = {
  localized: 'N_0=g_3(E)\\prod_{j=1}^3\\sin(\\pi x_j)\\exp\\!\\left[-\\left(\\frac{x_j-c_j}{0.18}\\right)^2\\right],\\quad \\mathbf c=(0.4,0.5,0.6)',
  single: 'N_0=\\Phi_{111}\\,g_3(E)',
  multimode: 'N_0=\\Phi_{111}\\,g_3(E)+0.02\\,\\Phi_{212}\\,g_{2.5}(E)+0.015\\,\\Phi_{132}\\,g_2(E)'
};
const hints = { localized: 'A sine-windowed Gaussian, concentrated near (0.4, 0.5, 0.6).',
  single: 'One smooth spatial sine mode, with the common energy spectrum.',
  multimode: 'Three spatial sine modes with different energy spectra. A small perturbation of the single mode.' };

function math(element, tex) {
  window.katex.render(tex, element, { throwOnError: true, trust: false, output: 'htmlAndMathml' });
}
document.querySelectorAll('[data-tex]').forEach(element => math(element, element.dataset.tex));
function colorAt(value, name) {
  return colors[name][Math.max(0, Math.min(255, Math.round(value * 255)))];
}
function particleColor(energy) {
  // Magenta is a separate range marker, not the E=1 end of the TT color scale.
  return energy < 1 ? [.85, .16, .6] : colorAt(Math.log10(energy), 'energy');
}
function clockIndices(time, interval, count) {
  const position = Math.max(0, Math.min(time / interval, count - 1));
  const first = Math.min(Math.floor(position), count - 2);
  return [first, position - first];
}

function labelSprite(text, position) {
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 256;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#53616d'; ctx.font = '600 128px Arial';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 128, 134);
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(canvas), depthTest: false }));
  sprite.position.copy(position); sprite.scale.set(.14, .14, .14); return sprite;
}

function makeView(model) {
  const host = $('scene' + model), scene = new THREE.Scene();
  scene.background = new THREE.Color('#fcfcfa');
  const camera = new THREE.PerspectiveCamera(35, 1, .05, 30); camera.up.set(0, 0, 1);
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  // Supersample the display, including ordinary-DPI screens. This affects
  // drawing resolution only; particle data and simulated time are unchanged.
  const renderScale = Math.min(3, Math.max(2, (devicePixelRatio || 1) * 1.5));
  renderer.setPixelRatio(renderScale); host.append(renderer.domElement);
  scene.add(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1, 1, 1)),
    new THREE.LineBasicMaterial({ color: '#a5b0c0' })));
  scene.add(labelSprite('x', new THREE.Vector3(.6, -.5, -.5)));
  scene.add(labelSprite('y', new THREE.Vector3(-.5, .6, -.5)));
  scene.add(labelSprite('z', new THREE.Vector3(-.5, -.5, .6)));
  const geometry = new THREE.BufferGeometry();
  const material = new THREE.ShaderMaterial({
    transparent: true, depthWrite: true, vertexColors: true,
    uniforms: { pointSize: { value: 3.4 * renderScale } },
    vertexShader: 'varying vec3 pointColor; uniform float pointSize; void main(){pointColor=color;gl_PointSize=pointSize;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
    // Solid centers keep dots distinct. Antialias just the circular boundary,
    // rather than fading the whole dot into a soft, overlapping glow.
    fragmentShader: 'varying vec3 pointColor; void main(){vec2 p=2.0*gl_PointCoord-1.0;float r2=dot(p,p);float edge=fwidth(r2);float coverage=1.0-smoothstep(1.0-edge,1.0+edge,r2);if(coverage<0.01)discard;gl_FragColor=vec4(pointColor,coverage);}'
  });
  const particles = new THREE.Points(geometry, material); particles.frustumCulled = false; scene.add(particles);
  const trailGeometry = new THREE.BufferGeometry();
  const trails = new THREE.LineSegments(trailGeometry,
    new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: .55, depthWrite: false }));
  trails.frustumCulled = false; scene.add(trails);
  new ResizeObserver(() => {
    if (!host.clientWidth || !host.clientHeight) return;
    renderer.setSize(host.clientWidth, host.clientHeight);
    camera.aspect = host.clientWidth / host.clientHeight; camera.updateProjectionMatrix();
  }).observe(host);
  let pointer = null;
  host.addEventListener('pointerdown', e => { pointer = [e.clientX, e.clientY]; host.setPointerCapture(e.pointerId); });
  host.addEventListener('pointermove', e => {
    if (!pointer) return;
    state.yaw -= (e.clientX - pointer[0]) * .008;
    state.pitch = Math.max(-1.3, Math.min(1.3, state.pitch + (e.clientY - pointer[1]) * .008));
    pointer = [e.clientX, e.clientY];
  });
  for (const event of ['pointerup', 'pointercancel']) host.addEventListener(event, () => { pointer = null; });
  host.addEventListener('wheel', e => {
    e.preventDefault(); state.distance = Math.max(1.6, Math.min(4, state.distance * Math.exp(e.deltaY * .001)));
  }, { passive: false });
  return { scene, camera, renderer, geometry, particles, trailGeometry, trails };
}

function allocateParticles() {
  for (const view of views) {
    const count = data.path_shape[2];
    for (const attribute of ['position', 'color'])
      view.geometry.setAttribute(attribute, new THREE.BufferAttribute(new Float32Array(count * 3), 3));
    // Twelve representative paths per initial band, with six recent segments.
    for (const attribute of ['position', 'color'])
      view.trailGeometry.setAttribute(attribute, new THREE.BufferAttribute(new Float32Array(36 * 6 * 2 * 3), 3));
    view.trailGeometry.setDrawRange(0, 0);
  }
}

function particleOffset(model, frame, particle) {
  return ((model * data.path_shape[1] + frame) * data.path_shape[2] + particle) * 4;
}
function selected(particle) {
  return state.band === 'all' || Math.floor(particle / data.markers_per_band) === Number(state.band);
}
function drawParticles() {
  const [first, blend] = clockIndices(state.time, data.path_dt, data.path_shape[1]);
  const count = data.path_shape[2];
  views.forEach((view, model) => {
    const position = view.geometry.attributes.position, color = view.geometry.attributes.color;
    let survivors = 0, belowTT = 0, survivingMass = 0;
    for (let p = 0; p < count; p++) {
      const alive = state.time <= data.death_times[model][p];
      if (alive) { survivors++; survivingMass += data.weights[p]; }
      const offset = particleOffset(model, first, p), next = offset + count * 4;
      const energy = (1 - blend) * paths[offset + 3] + blend * paths[next + 3];
      if (alive && energy < 1) belowTT++;
      if (!alive || !selected(p)) { position.setXYZ(p, 10000, 10000, 10000); continue; }
      position.setXYZ(p, ...[0, 1, 2].map(j => (1 - blend) * paths[offset + j] + blend * paths[next + j] - .5));
      color.setXYZ(p, ...particleColor(energy));
    }
    position.needsUpdate = color.needsUpdate = true;
    const linePositions = view.trailGeometry.attributes.position, lineColors = view.trailGeometry.attributes.color;
    let vertex = 0;
    if ($('trails').checked) for (let band = 0; band < 3; band++) for (let j = 0; j < 12; j++) {
      const p = band * data.markers_per_band + Math.floor(j * data.markers_per_band / 12);
      if (!selected(p) || state.time > data.death_times[model][p]) continue;
      const rgb = particleColor(paths[particleOffset(model, first, p) + 3]);
      for (let f = Math.max(0, first - 5); f <= first; f++) {
        for (let end = 0; end < 2; end++) {
          if (f === first && end === 1) linePositions.setXYZ(vertex, ...[0, 1, 2].map(k => position.array[p * 3 + k]));
          else {
            const at = particleOffset(model, f + end, p);
            linePositions.setXYZ(vertex, paths[at] - .5, paths[at + 1] - .5, paths[at + 2] - .5);
          }
          lineColors.setXYZ(vertex++, ...rgb);
        }
      }
    }
    linePositions.needsUpdate = lineColors.needsUpdate = true;
    view.trailGeometry.setDrawRange(0, vertex);
    const r = state.distance * Math.max(1, 1 / view.camera.aspect);
    view.camera.position.set(r * Math.cos(state.pitch) * Math.cos(state.yaw),
      r * Math.cos(state.pitch) * Math.sin(state.yaw), r * Math.sin(state.pitch));
    view.camera.lookAt(0, 0, 0); view.renderer.render(view.scene, view.camera);
    $('particle-mass' + model).textContent = survivors + ' in box · all cohorts\n'
      + belowTT + ' with E < 1 (outside TT)';
    const initialMass = data.weights.reduce((a, b) => a + b, 0);
    $('spatial-mass' + model).textContent = (100 * survivingMass / initialMass).toFixed(1) + '%';
  });
}

function heatmaps(first, blend) {
  $('slice-label').textContent = 'Same XY plane: z = ' + data.z.toFixed(3);
  for (let q = 0; q < 2; q++) {
    const energy = data.heat_energies[q], maximum = heatMax[q];
    $('heat-label' + q).textContent = (q ? 'Higher energy' : 'Low energy') + ' · E = ' + energy.toFixed(2);
    $('density-max' + q).textContent = (maximum * energy ** 3).toPrecision(3);
    for (let model = 0; model < 3; model++) {
      const old = data.heatmaps[model][first][q], next = data.heatmaps[model][first + 1][q], n = old.length;
      const small = document.createElement('canvas'); small.width = small.height = n;
      const ctx = small.getContext('2d'), image = ctx.createImageData(n, n);
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
        const rgb = colorAt(((1 - blend) * old[x][y] + blend * next[x][y]) / maximum, 'density');
        image.data.set([...rgb.map(v => Math.round(255 * v)), 255], ((n - 1 - y) * n + x) * 4);
      }
      ctx.putImageData(image, 0, 0);
      const target = $((q ? 'heat-high' : 'heat') + model).getContext('2d');
      target.clearRect(0, 0, 360, 360); target.drawImage(small, 34, 10, 310, 310);
      target.font = '13px Raleway'; target.fillStyle = '#68707e';
      target.fillText('0', 28, 338); target.fillText('1', 338, 338); target.fillText('x', 185, 354);
      target.fillText('1', 13, 19); target.fillText('0', 13, 320); target.fillText('y', 4, 170);
    }
  }
}

function spectrum(first, blend) {
  const canvas = $('spectrum'), ctx = canvas.getContext('2d'), w = canvas.width, h = canvas.height;
  const left = 80, right = w - 30, top = 30, bottom = h - 55;
  ctx.clearRect(0, 0, w, h);
  const initial = data.spectrum[0][0].map((v, q) => v * data.energy[q] ** 3);
  const maximum = Math.max(...initial) * 1.08;
  const x = e => left + (e - 1) / 9 * (right - left), y = v => bottom - v / maximum * (bottom - top);
  ctx.font = '16px Raleway'; ctx.fillStyle = '#68707e'; ctx.textAlign = 'right';
  for (let i = 0; i <= 4; i++) {
    const value = maximum * i / 4;
    ctx.strokeStyle = '#e4e8ef'; ctx.lineWidth = 1; ctx.beginPath();
    ctx.moveTo(left, y(value)); ctx.lineTo(right, y(value)); ctx.stroke();
    ctx.fillText(value.toPrecision(2), left - 12, y(value) + 5);
  }
  ctx.strokeStyle = '#8491a5'; ctx.beginPath(); ctx.moveTo(left, top); ctx.lineTo(left, bottom); ctx.lineTo(right, bottom); ctx.stroke();
  const palette = ['#68707e', '#2852e6', '#b46b35', '#8a54ae'];
  const curves = [initial, ...data.spectrum.map(model => model[first].map((v, q) =>
    ((1 - blend) * v + blend * model[first + 1][q]) * data.energy[q] ** 3))];
  curves.forEach((values, index) => {
    ctx.strokeStyle = palette[index]; ctx.lineWidth = index ? 2.5 : 1.5;
    ctx.setLineDash(index ? [] : [7, 5]); ctx.beginPath();
    values.forEach((v, q) => q ? ctx.lineTo(x(data.energy[q]), y(v)) : ctx.moveTo(x(data.energy[q]), y(v)));
    ctx.lineTo(x(10), y(0)); ctx.stroke();
  });
  ctx.setLineDash([3, 6]); ctx.strokeStyle = '#8a54ae';
  const front = x(10 / (1 + state.time)); ctx.beginPath(); ctx.moveTo(front, top); ctx.lineTo(front, bottom); ctx.stroke();
  ctx.setLineDash([]); ctx.textAlign = 'center';
  for (const e of [1, 2, 4, 6, 8, 10]) ctx.fillText(String(e), x(e), bottom + 25);
  ctx.fillText('Energy E', w / 2, h - 8);
}

function draw(now) {
  if (data) {
    if (state.playing && lastTime) {
      state.time = Math.min(state.end, state.time + Math.min(now - lastTime, 200) / 1000 * state.end / 30 * state.speed);
      if (state.time === state.end) { state.playing = false; $('play').textContent = 'Replay'; }
    }
    const [first, blend] = clockIndices(state.time, data.saved_dt, data.times.length);
    $('time').textContent = state.time.toFixed(2) + ' / ' + state.end.toFixed(2);
    $('timeline').value = Math.round(state.time / data.dt);
    $('run-state').textContent = state.playing ? 'Running' : 'Paused';
    for (let k = 0; k < 3; k++) $('mass' + k).textContent =
      (100 * ((1 - blend) * data.mass[k][first] + blend * data.mass[k][first + 1]) / data.mass[k][0]).toFixed(1) + '%';
    if (state.view === '3d') drawParticles();
    else if (now - lastPlot > 60) {
      if (state.view === 'heatmap') heatmaps(first, blend); else spectrum(first, blend);
      lastPlot = now;
    }
  }
  lastTime = now; requestAnimationFrame(draw);
}

async function loadCase(name) {
  const request = ++generation;
  state.playing = false; $('play').disabled = true; $('play').textContent = 'Play';
  $('timeline').disabled = true;
  $('status').textContent = 'Loading ' + labels[name].toLowerCase() + ' fields and diffusion paths…';
  // Keep the previous experiment paused until the complete new dataset is ready.
  if (!cache.has(name)) cache.set(name, (async () => {
    const response = await fetch('cases/' + name + '.json?v=4');
    if (!response.ok) throw new Error('Missing extended data. Run export_lab.py first.');
    const fields = await response.json();
    if (fields.particle_removal !== 'spatial_box_only') throw new Error('Rebuild particle data with export_lab.py to continue cooling below E=1.');
    const binary = await fetch('cases/' + fields.path_file + '?v=4');
    if (!binary.ok) throw new Error('Missing particle path data.');
    const trajectory = new Float32Array(await binary.arrayBuffer());
    if (trajectory.length !== fields.path_shape.reduce((a, b) => a * b, 1)) throw new Error('Invalid path-buffer dimensions.');
    return { fields, trajectory };
  })());
  const loaded = await cache.get(name);
  if (request !== generation) return;
  data = loaded.fields; paths = loaded.trajectory; state.time = 0;
  if (!views) views = [0, 1, 2].map(makeView);
  allocateParticles();
  heatMax = [0, 1].map(q => {
    let maximum = 0;
    for (const model of data.heatmaps) for (const frame of model)
      for (const row of frame[q]) for (const value of row) maximum = Math.max(maximum, value);
    return maximum;
  });
  $('case-hint').textContent = hints[name];
  $('experiment-label').textContent = labels[name] + ' initial condition';
  math($('initial-formula'), formulas[name]);
  $('grid-note').textContent = data.n + '³ spatial points × ' + data.m + ' energy unknowns. TT: Δt = ' + data.dt + '. All values are dimensionless.';
  $('validation').textContent = 'Every extended TT diffusion solve meets the 10⁻⁹ residual threshold. '
    + 'Tracer mass restricted to 1 ≤ E ≤ 10 was checked against TT with a five-standard-error sampling allowance plus 2% discretization allowance. '
    + 'Final tracer/TT mass discrepancies are ' + data.tracer_validation.map(v => (100 * v.final_mass_difference).toFixed(2) + '%').join(', ') + ' of initial mass for Models I–III.';
  const clipping = Math.max(...data.tt_validation.flatMap(model => model.diagnostics.map(d => d.clipped_mass_fraction)));
  if (clipping > 0) $('validation').textContent += ' Sampling clips only a negligible negative tail; maximum removed mass fraction: ' + clipping.toExponential(2) + '. Raw TT fields are retained.';
  $('status').textContent = ''; $('play').disabled = false; $('play').textContent = 'Play';
  $('timeline').disabled = false; lastPlot = -Infinity;
}
function failure(error) {
  $('status').textContent = error.message; $('play').disabled = true; console.error(error);
}

for (const name of ['3d', 'heatmap', 'spectrum']) {
  const button = $('tab-' + name);
  button.onclick = () => {
    state.view = name; lastPlot = -Infinity;
    for (const id of ['band', 'trails', 'reset-camera']) $(id).disabled = name !== '3d';
    for (const candidate of ['3d', 'heatmap', 'spectrum']) {
      const active = candidate === name;
      $('tab-' + candidate).setAttribute('aria-selected', String(active));
      $('tab-' + candidate).tabIndex = active ? 0 : -1;
      $('view-' + candidate).hidden = !active;
    }
  };
  button.onkeydown = event => {
    const names = ['3d', 'heatmap', 'spectrum'];
    if (!['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
    event.preventDefault();
    const next = names[(names.indexOf(name) + (event.key === 'ArrowRight' ? 1 : 2)) % 3];
    $('tab-' + next).click(); $('tab-' + next).focus();
  };
}
$('play').onclick = () => {
  if (state.time >= state.end) state.time = 0;
  state.playing = !state.playing; $('play').textContent = state.playing ? 'Pause' : 'Play';
};
$('restart').onclick = () => { state.time = 0; state.playing = false; $('play').textContent = 'Play'; lastPlot = -Infinity; };
$('timeline').oninput = event => {
  if (!data) return;
  state.time = Number(event.target.value) * data.dt;
  if (!state.playing) $('play').textContent = state.time >= state.end ? 'Replay' : 'Play';
  lastPlot = -Infinity;
};
$('speed').oninput = event => {
  state.speed = Number(event.target.value);
  $('speed-value').textContent = state.speed.toLocaleString(undefined, { maximumFractionDigits: 2 }) + '×';
  $('speed-hint').textContent = (30 / state.speed).toFixed(0) + ' seconds per run. The simulation time step stays fixed.';
};
$('band').onchange = event => { state.band = event.target.value; };
$('reset-camera').onclick = () => { state.yaw = .77; state.pitch = .50; state.distance = 2.8; };
$('case').onchange = event => { loadCase(event.target.value).catch(failure); };

async function initialize() {
  if (location.protocol === 'file:') throw new Error('Use view_animation.py to open the offline lab through localhost.');
  const response = await fetch('colors.json'); if (!response.ok) throw new Error('Run export_lab.py first.');
  colors = await response.json();
  for (const [id, name] of [['energy-gradient', 'energy'], ['density-gradient0', 'density'], ['density-gradient1', 'density']])
    $(id).style.background = 'linear-gradient(to right, ' + colors[name].filter((_, i) => i % 8 === 0)
      .map(c => 'rgb(' + c.map(v => Math.round(v * 255)).join(',') + ')').join(',') + ')';
  await loadCase('localized'); requestAnimationFrame(draw);
}
initialize().catch(failure);
