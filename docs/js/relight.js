// Live preview for #profiles: relights 12 real Aetheria blocks with their own LabPBR maps.
// One WebGL context; draws only when the profile, the weather or the torch changes (no idle loop).
// Without WebGL the <img> fallback inside the frame stays visible.

const PROFILES = {
  potato:    { mode: 0, ms: '1.2', rows: ['Off', 'Off', 'Off', 'Off', 'Off'] },
  balanced:  { mode: 1, ms: '3.8', rows: ['On', 'On', '12 steps', '8 steps', '10 steps'] },
  cinematic: { mode: 2, ms: '6.5', rows: ['On', 'On', '24 steps', '16 steps', '16 steps'] },
};
const FRAME_MS = 16.7; // one frame at 60 fps

const root = document.querySelector('[data-relight]');
if (root) init(root);

function init(root) {
  const canvas = root.querySelector('canvas');
  const cues = [...root.querySelectorAll('[data-cue]')];
  const msOut = root.querySelector('[data-ms]');
  const bar = root.querySelector('[data-bar]');
  const cells = [...root.querySelectorAll('[data-row]')];
  let profile = 'balanced';
  const env = { time: 1, wet: 0 }; // sunset, dry
  const TIMES = { day: 0, sunset: 1, night: 2 };
  const envButtons = [...root.querySelectorAll('[data-env-time], [data-env-wet]')];

  const gl = canvas.getContext('webgl', { antialias: false, premultipliedAlpha: false });
  const draw = gl ? setupGL(gl, canvas, root) : null;

  // torch position in canvas uv; eases back to rest when the pointer leaves
  const rest = [0.64, 0.42];
  let torch = [...rest], target = [...rest], raf = 0;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');

  function frame() {
    raf = 0;
    const k = reduce.matches ? 1 : 0.25;
    torch[0] += (target[0] - torch[0]) * k;
    torch[1] += (target[1] - torch[1]) * k;
    draw?.(PROFILES[profile].mode, torch, env.time, env.wet);
    if (Math.abs(target[0] - torch[0]) + Math.abs(target[1] - torch[1]) > 0.001) request();
  }
  const request = () => { if (!raf) raf = requestAnimationFrame(frame); };

  canvas.addEventListener('pointermove', e => {
    const r = canvas.getBoundingClientRect();
    target = [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height];
    request();
  });
  canvas.addEventListener('pointerleave', () => { target = [...rest]; request(); });

  function setProfile(id) {
    profile = id;
    const p = PROFILES[id];
    cues.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.cue === id)));
    msOut.textContent = p.ms;
    bar.style.setProperty('--load', (parseFloat(p.ms) / FRAME_MS).toFixed(3));
    cells.forEach((c, i) => { c.textContent = p.rows[i]; });
    request();
  }
  cues.forEach(b => b.addEventListener('click', () => setProfile(b.dataset.cue)));

  envButtons.forEach(b => b.addEventListener('click', () => {
    const { envTime, envWet } = b.dataset;
    if (envTime) env.time = TIMES[envTime]; else env.wet = Number(envWet);
    envButtons.forEach(o => o.setAttribute('aria-pressed',
      String(o.dataset.envTime ? TIMES[o.dataset.envTime] === env.time : Number(o.dataset.envWet) === env.wet)));
    request();
  }));

  // keys 1, 2, 3 fire the cues while the section is on screen and no field has focus
  let onScreen = false;
  new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; if (onScreen) draw?.load(); }).observe(root);
  addEventListener('keydown', e => {
    if (!onScreen || e.metaKey || e.ctrlKey || e.altKey || e.target.closest('input, textarea, select')) return;
    const id = { 1: 'potato', 2: 'balanced', 3: 'cinematic' }[e.key];
    if (id) setProfile(id);
  });

  new ResizeObserver(() => request()).observe(canvas);
  setProfile(profile);
}

function setupGL(gl, canvas, root) {
  const vs = `attribute vec2 p; varying vec2 uv; void main(){ uv = vec2(p.x, -p.y) * .5 + .5; gl_Position = vec4(p, 0., 1.); }`;
  const fs = `precision highp float;
varying vec2 uv;
uniform sampler2D uA, uN, uS, uH;
uniform vec2 uTorch; uniform float uMode, uAspect, uTime, uWet;
const vec2 GRID = vec2(4., 3.);
const float PI = 3.14159265;

// one block's texel, clamped inside its own cell so parallax never bleeds into a neighbour
vec2 cellUV(vec2 cell, vec2 local){ return (cell + clamp(local, .002, .998)) / GRID; }

float D_GGX(float nh, float a){ float a2 = a*a; float d = nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
vec3 F_Schlick(float vh, vec3 f0){ return f0 + (1.-f0)*pow(1.-vh, 5.); }
float V_Smith(float nv, float nl, float a){ float k = a*.5; return 1./((nv*(1.-k)+k)*(nl*(1.-k)+k)); }
vec3 tonemap(vec3 c){ c = c*(2.51*c+.03)/(c*(2.43*c+.59)+.14); return clamp(c,0.,1.); }

void main(){
  vec2 g = uv * GRID;
  vec2 cell = floor(g), local = fract(g);
  vec3 P = vec3(uv.x * uAspect, uv.y, 0.);
  vec3 V = normalize(vec3((uv - .5) * vec2(uAspect, 1.) * .55, 1.));

  // Cinematic: steep parallax through the height map (alpha of _n)
  if (uMode > 1.5) {
    vec2 stp = -V.xy / V.z * .045 / 14.;
    float layer = 1.;
    for (int i = 0; i < 14; i++) {
      if (texture2D(uH, cellUV(cell, local)).r >= layer) break;
      local += stp; layer -= 1./14.;
    }
  }
  vec2 t = cellUV(cell, local);
  vec3 albedo = pow(texture2D(uA, t).rgb, vec3(2.2));
  vec4 nm = texture2D(uN, t);
  vec4 sp = texture2D(uS, t);

  vec3 N = vec3(0., 0., 1.);
  float ao = 1.;
  if (uMode > .5) { N.xy = nm.rg * 2. - 1.; N.y = -N.y; N.z = sqrt(max(1. - dot(N.xy, N.xy), 0.)); ao = nm.b; }

  // the torch the player holds (Ambient Luminescence) and the sky light of the hour: 0 day, 1 sunset, 2 night
  vec3 T = vec3(uTorch.x * uAspect, uTorch.y, .22);
  vec3 Lt = T - P; float d = length(Lt); Lt /= d;
  float torchK = .5;
  vec3 Ls = normalize(vec3(-.35, -.6, .75));
  vec3 sunCol = vec3(1., .93, .82) * 1.05;
  vec3 sky = vec3(.14, .17, .22);
  if (uTime > 1.5) { torchK = 1.3; Ls = normalize(vec3(.45, -.5, .7)); sunCol = vec3(.26, .4, .9) * .2; sky = vec3(.016, .022, .045); }
  else if (uTime > .5) { torchK = 1.; Ls = normalize(vec3(-.85, -.2, .36)); sunCol = vec3(1., .5, .2) * .8; sky = vec3(.065, .052, .07); }
  vec3 torchCol = vec3(1., .58, .26) * 3.2 * torchK / (1. + 18. * d * d);

  float f0raw = sp.g * 255.;
  float metal = f0raw >= 229.5 ? 1. : 0.;
  vec3 f0 = metal > .5 ? albedo : vec3((f0raw / 255.) * (f0raw / 255.));
  float a = max((1. - sp.r) * (1. - sp.r), .045);

  // rain: rough, porous stone drinks water and darkens; the film on top is smooth and catches the light
  if (uWet > .5) {
    albedo *= mix(1., .5, (1. - sp.r) * (1. - metal));
    a = max(a * .22, .045);
    if (metal < .5) f0 = max(f0, vec3(.09));
    N = normalize(mix(N, vec3(0., 0., 1.), .35));
  }

  vec3 col = albedo * sky * ao; // ambient
  for (int i = 0; i < 2; i++) {
    vec3 L = i == 0 ? Lt : Ls; vec3 C = i == 0 ? torchCol : sunCol;
    float nl = max(dot(N, L), 0.);
    vec3 diff = albedo * (1. - metal) / PI * 3.;
    vec3 spec = vec3(0.);
    if (uMode > .5) {
      vec3 H = normalize(L + V);
      float nh = max(dot(N, H), 0.), nv = max(dot(N, V), .05), vh = max(dot(V, H), 0.);
      spec = D_GGX(nh, a) * V_Smith(nv, nl, a) * F_Schlick(vh, f0) * .25;
    }
    col += (diff + spec) * C * nl * (uMode > .5 ? mix(1., ao, .6) : 1.);
  }
  if (uMode > 1.5) col += vec3(1., .55, .22) * .08 * torchK * exp(-d * 9.); // bloom haze round the flame
  col += vec3(1., .78, .45) * smoothstep(.022, .0, length((uv - uTorch) * vec2(uAspect, 1.))); // the flame

  gl_FragColor = vec4(pow(tonemap(col * 1.6), vec3(1./2.2)), 1.);
}`;
  const prog = gl.createProgram();
  for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { console.warn(gl.getShaderInfoLog(s)); return null; }
    gl.attachShader(prog, s);
  }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
  gl.useProgram(prog);

  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'p');
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

  const U = n => gl.getUniformLocation(prog, n);
  let pending = 4, ready = false, last = null;
  let loading = false;
  function load() {
    if (loading) return;
    loading = true;
    const frame = canvas.parentElement;
    frame.setAttribute('aria-busy', 'true');
    ['albedo', 'normal', 'spec', 'height'].forEach((file, unit) => {
      const tex = gl.createTexture();
      const img = new Image();
      img.onerror = () => frame.removeAttribute('aria-busy'); // the static <img> stays
      img.onload = () => {
        gl.activeTexture(gl.TEXTURE0 + unit);
        gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
        for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.NEAREST);
        for (const p of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, p, gl.CLAMP_TO_EDGE);
        gl.uniform1i(U(['uA', 'uN', 'uS', 'uH'][unit]), unit);
        if (--pending === 0) { ready = true; frame.removeAttribute('aria-busy'); root.classList.add('is-live'); if (last) render(...last); }
      };
      img.src = `img/atlas-${file}.png`;
    });
  }

  function render(mode, torch, time, wet) {
    last = [mode, torch, time, wet];
    if (!ready) return;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    const w = Math.round(canvas.clientWidth * dpr), h = Math.round(canvas.clientHeight * dpr);
    if (!w || !h) return;
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h);
    gl.uniform1f(U('uMode'), mode);
    gl.uniform1f(U('uTime'), time);
    gl.uniform1f(U('uWet'), wet);
    gl.uniform1f(U('uAspect'), w / h);
    gl.uniform2f(U('uTorch'), torch[0], torch[1]);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  render.load = load; // atlases are fetched on first entry into view
  return render;
}
