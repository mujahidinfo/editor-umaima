import {
  Color, ColorManagement, Mesh, OrthographicCamera, PlaneGeometry, Scene,
  ShaderMaterial, SphereGeometry, Vector2, WebGLRenderer,
} from 'three';

// Shaders below write brand hex values straight to the screen.
ColorManagement.enabled = false;

const silkVertex = /* glsl */ `
  uniform float uTime; uniform vec2 uSize; uniform vec2 uPointer; uniform float uPress;
  varying vec3 vN; varying float vH;
  float fold(vec2 p) {
    float t = uTime * .16;
    p += .22 * vec2(sin(p.y * 1.7 + t * 1.3), cos(p.x * 1.3 - t));
    float a = sin(p.x * 2.3 + p.y * 1.5 + t * 2.);
    float b = sin(p.x * 4.1 - p.y * 2.2 - t * 1.6 + a * .9);
    float c = sin(p.y * 6.3 + p.x * 2.7 + t * 1.1 + b);
    return a * .5 + b * .27 + c * .1;
  }
  float height(vec2 p) {
    vec2 d = p - uPointer;
    return fold(p) + uPress * .55 * exp(-dot(d, d) * 9.);
  }
  void main() {
    vec2 p = position.xy / uSize.y * 1.6;
    float e = .012, h = height(p);
    vN = normalize(vec3(h - height(p + vec2(e, 0.)), h - height(p + vec2(0., e)), e * 3.4));
    vH = h;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position.xy, 0., 1.);
  }`;

const silkFragment = /* glsl */ `
  uniform vec3 uDark; uniform vec3 uMid; uniform vec3 uLight;
  varying vec3 vN; varying float vH;
  float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main() {
    vec3 n = normalize(vN);
    float lit = dot(n, normalize(vec3(-.45, .6, .75)));
    float sheen = pow(max(dot(n, normalize(vec3(-.2, .35, 1.))), 0.), 14.);
    vec3 c = mix(uDark, uMid, smoothstep(-.15, .7, lit));
    c = mix(c, uLight, sheen * .55 + smoothstep(.2, .9, vH) * .18);
    c += (hash(gl_FragCoord.xy) - .5) * .028;
    gl_FragColor = vec4(c, 1.);
  }`;

const orbVertex = /* glsl */ `
  varying vec3 vN;
  void main() { vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`;

const orbFragment = /* glsl */ `
  uniform vec3 uGold; uniform vec2 uLean;
  varying vec3 vN;
  float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main() {
    vec3 n = normalize(vN);
    float lit = dot(n, normalize(vec3(-.55 + uLean.x, .55 + uLean.y, .7)));
    vec3 c = mix(uGold * vec3(.80, .70, .66), uGold, smoothstep(-.25, .55, lit));
    c = mix(c, vec3(.98, .84, .64), pow(max(lit, 0.), 5.) * .6);
    c += (hash(gl_FragCoord.xy) - .5) * .05;
    gl_FragColor = vec4(c, smoothstep(0., .12, n.z));
  }`;

type Options = { dark: string; mid: string; light: string; orb?: boolean };

/** Draws moving silk (and the gold orb) behind a section. Leaves the CSS background if WebGL is missing. */
export function silk(section: HTMLElement, { dark, mid, light, orb }: Options) {
  const canvas = document.createElement('canvas');
  canvas.className = 'silk';
  canvas.setAttribute('aria-hidden', 'true');
  let renderer: WebGLRenderer;
  try { renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'low-power' }); } catch { return; }

  const scene = new Scene();
  const camera = new OrthographicCamera();
  camera.position.z = 2000;
  camera.far = 4000;

  const uniforms = {
    uTime: { value: 8 }, uSize: { value: new Vector2(1, 1) }, uPointer: { value: new Vector2(9, 9) }, uPress: { value: 0 },
    uDark: { value: new Color(dark) }, uMid: { value: new Color(mid) }, uLight: { value: new Color(light) },
  };
  const cloth = new Mesh(
    new PlaneGeometry(1, 1, 220, 130),
    new ShaderMaterial({ vertexShader: silkVertex, fragmentShader: silkFragment, uniforms, depthTest: false }),
  );
  cloth.frustumCulled = false;
  scene.add(cloth);

  const lean = new Vector2();
  const ball = new Mesh(
    new SphereGeometry(1, 72, 48),
    new ShaderMaterial({ vertexShader: orbVertex, fragmentShader: orbFragment, transparent: true, uniforms: { uGold: { value: new Color('#e0a458') }, uLean: { value: lean } } }),
  );
  if (orb) scene.add(ball);

  let w = 1, h = 1;
  const resize = () => {
    if (w === section.clientWidth && h === section.clientHeight) return;
    w = section.clientWidth; h = section.clientHeight;
    const small = Math.min(w, innerHeight) <= 760;
    // Silk is soft, so phones can draw it with fewer pixels and folds.
    renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.25 : 1.75));
    renderer.setSize(w, h, false);
    Object.assign(camera, { left: -w / 2, right: w / 2, top: h / 2, bottom: -h / 2 });
    camera.updateProjectionMatrix();
    cloth.geometry.dispose();
    cloth.geometry = small ? new PlaneGeometry(w, h, 90, 120) : new PlaneGeometry(w, h, 220, 130);
    uniforms.uSize.value.set(w, h);
  };

  const target = new Vector2(), eased = new Vector2();
  let press = 0;
  section.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') return;
    const b = section.getBoundingClientRect();
    target.set((e.clientX - b.left) / w - .5, .5 - (e.clientY - b.top) / h);
    press = 1;
  });
  section.addEventListener('pointerleave', () => { press = 0; target.set(0, 0); });

  const stacked = matchMedia('(max-width: 760px), (max-width: 1100px) and (orientation: portrait)');
  let sunk = 0;
  const place = (t: number) => {
    // The orb starts as the brand circle in the corner and sets behind the headscarf on scroll.
    const small = stacked.matches;
    const gone = Math.min(1, Math.max(0, -section.getBoundingClientRect().top / (h * .62)));
    sunk += (gone - sunk) * .09;
    const k = sunk * sunk * (3 - 2 * sunk);
    const r = w * (small ? .2 : .115) * (1 + k * (small ? .9 : .75));
    const from = { x: w * (small ? .45 : .455), y: h / 2 - w * (small ? .05 : .045) };
    const to = { x: small ? 0 : w * .07, y: h / 2 - (small ? w * .92 : h * .4) };
    const lift = Math.sin(t * .7) * r * .035;
    ball.scale.setScalar(r);
    ball.position.set(
      from.x + (to.x - from.x) * k + eased.x * w * .018,
      from.y + (to.y - from.y) * k + lift + eased.y * w * .014, 0);
    lean.set(eased.x * .9, eased.y * .7);
  };

  let last = 0;
  const frame = (now: number) => {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    uniforms.uTime.value += dt;
    eased.lerp(target, .06);
    uniforms.uPointer.value.set(eased.x * w / h * 1.6, eased.y * 1.6);
    uniforms.uPress.value += (press - uniforms.uPress.value) * .05;
    if (orb) place(uniforms.uTime.value);
    renderer.render(scene, camera);
  };

  section.prepend(canvas);
  resize();
  frame(0);
  section.classList.add('has-silk');
  new ResizeObserver(() => { resize(); frame(performance.now()); }).observe(section);
  // Only draw while the section is on screen.
  new IntersectionObserver(([e]) => renderer.setAnimationLoop(e.isIntersecting ? frame : null)).observe(section);
  canvas.addEventListener('webglcontextlost', () => { section.classList.remove('has-silk'); canvas.remove(); });
}
