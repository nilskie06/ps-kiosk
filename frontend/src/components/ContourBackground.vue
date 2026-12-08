<template>
  <canvas ref="canvas" class="contours" aria-hidden="true"></canvas>
</template>

<script setup lang="ts">
// Slowly flowing contour lines behind the page, bending near the pointer or a tap.
// Modelled on the background of brewedops.cloud/ticketingsystem.
import { ref, onMounted, onBeforeUnmount } from 'vue'

const FRAME_MS = 1000 / 30 // enough for this slow motion, and easy on a Raspberry Pi
const SPEED = 0.12

const VERTEX = 'attribute vec2 a; void main() { gl_Position = vec4(a, 0.0, 1.0); }'

// snoise: 3D simplex noise by Ian McEwan / Ashima Arts (MIT licence)
const FRAGMENT = `
#extension GL_OES_standard_derivatives : enable
precision highp float;
uniform float uTime;
uniform vec2 uMouse;
uniform float uPace;
uniform vec2 uRes;

vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
vec4 permute(vec4 x) { return mod289(((x * 34.0) + 1.0) * x); }
vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }
float snoise(vec3 v) {
  const vec2 C = vec2(1.0 / 6.0, 1.0 / 3.0);
  const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
  vec3 i = floor(v + dot(v, C.yyy));
  vec3 x0 = v - i + dot(i, C.xxx);
  vec3 g = step(x0.yzx, x0.xyz);
  vec3 l = 1.0 - g;
  vec3 i1 = min(g.xyz, l.zxy);
  vec3 i2 = max(g.xyz, l.zxy);
  vec3 x1 = x0 - i1 + C.xxx;
  vec3 x2 = x0 - i2 + C.yyy;
  vec3 x3 = x0 - D.yyy;
  i = mod289(i);
  vec4 p = permute(permute(permute(
      i.z + vec4(0.0, i1.z, i2.z, 1.0))
    + i.y + vec4(0.0, i1.y, i2.y, 1.0))
    + i.x + vec4(0.0, i1.x, i2.x, 1.0));
  float n_ = 0.142857142857;
  vec3 ns = n_ * D.wyz - D.xzx;
  vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
  vec4 x_ = floor(j * ns.z);
  vec4 y_ = floor(j - 7.0 * x_);
  vec4 x = x_ * ns.x + ns.yyyy;
  vec4 y = y_ * ns.x + ns.yyyy;
  vec4 h = 1.0 - abs(x) - abs(y);
  vec4 b0 = vec4(x.xy, y.xy);
  vec4 b1 = vec4(x.zw, y.zw);
  vec4 s0 = floor(b0) * 2.0 + 1.0;
  vec4 s1 = floor(b1) * 2.0 + 1.0;
  vec4 sh = -step(h, vec4(0.0));
  vec4 a0 = b0.xzyw + s0.xzyw * sh.xxyy;
  vec4 a1 = b1.xzyw + s1.xzyw * sh.zzww;
  vec3 p0 = vec3(a0.xy, h.x);
  vec3 p1 = vec3(a0.zw, h.y);
  vec3 p2 = vec3(a1.xy, h.z);
  vec3 p3 = vec3(a1.zw, h.w);
  vec4 norm = taylorInvSqrt(vec4(dot(p0, p0), dot(p1, p1), dot(p2, p2), dot(p3, p3)));
  p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
  vec4 m = max(0.6 - vec4(dot(x0, x0), dot(x1, x1), dot(x2, x2), dot(x3, x3)), 0.0);
  m = m * m;
  return 42.0 * dot(m * m, vec4(dot(p0, x0), dot(p1, x1), dot(p2, x2), dot(p3, x3)));
}

void main() {
  float aspect = uRes.x / uRes.y;
  vec2 uv = gl_FragCoord.xy / uRes;
  uv.x *= aspect;
  vec2 mouse = uMouse;
  mouse.x *= aspect;
  float cursor = clamp((1.0 - distance(mouse, uv) * 1.5) * uPace, 0.0, 1.0);
  float distort = 0.5 + snoise(vec3(uv * 0.55, uTime * 0.1)) * 0.5;
  vec2 warped = (uv + cursor * 0.05 + distort * 0.5) * 0.85;
  float bands = (snoise(vec3(warped, uTime)) * 0.5 + 0.5) * 4.0;
  float line = 1.0 - smoothstep(0.0, fwidth(bands), abs(fract(bands) - 0.5));
  // black lines; premultiplied, so the cream page colour shows through
  gl_FragColor = vec4(0.0, 0.0, 0.0, line * 0.3);
}
`

const canvas = ref<HTMLCanvasElement>()
let cleanup = () => {}

onMounted(() => {
  const el = canvas.value!
  const gl = el.getContext('webgl')
  // Without WebGL the plain page background is simply left as it is
  if (!gl || !gl.getExtension('OES_standard_derivatives')) return

  const still = window.matchMedia('(prefers-reduced-motion: reduce)')
  const target = { x: 0.5, y: 0.5 }
  const eased = { x: 0.5, y: 0.5 }
  let uniforms: Record<string, WebGLUniformLocation | null> = {}
  let frame = 0
  let last = performance.now()
  let time = 0
  let pace = 0

  const compile = (type: number, source: string) => {
    const shader = gl.createShader(type)!
    gl.shaderSource(shader, source)
    gl.compileShader(shader)
    return shader
  }

  const setup = () => {
    const program = gl.createProgram()!
    gl.attachShader(program, compile(gl.VERTEX_SHADER, VERTEX))
    gl.attachShader(program, compile(gl.FRAGMENT_SHADER, FRAGMENT))
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      console.warn('Background animation unavailable', gl.getProgramInfoLog(program))
      return false
    }
    gl.useProgram(program)
    gl.getExtension('OES_standard_derivatives')
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    const position = gl.getAttribLocation(program, 'a')
    gl.enableVertexAttribArray(position)
    gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0)
    for (const name of ['uTime', 'uMouse', 'uPace', 'uRes']) {
      uniforms[name] = gl.getUniformLocation(program, name)
    }
    return true
  }

  const draw = () => {
    gl.uniform1f(uniforms.uTime, time)
    gl.uniform2f(uniforms.uMouse, eased.x, eased.y)
    gl.uniform1f(uniforms.uPace, pace)
    gl.uniform2f(uniforms.uRes, el.width, el.height)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }

  const resize = () => {
    const ratio = Math.min(window.devicePixelRatio || 1, 1.5)
    el.width = Math.max(2, Math.round(el.clientWidth * ratio))
    el.height = Math.max(2, Math.round(el.clientHeight * ratio))
    gl.viewport(0, 0, el.width, el.height)
    draw()
  }

  const loop = (now: number) => {
    frame = requestAnimationFrame(loop)
    if (now - last < FRAME_MS - 2) return
    const step = Math.min(0.1, (now - last) / 1000)
    last = now
    time += SPEED * step
    const follow = 1 - Math.exp(-4 * step)
    const dx = (target.x - eased.x) * follow
    const dy = (target.y - eased.y) * follow
    eased.x += dx
    eased.y += dy
    // The bend is strongest while the pointer is moving, then settles
    const speed = Math.min(1, (Math.hypot(dx, dy) / step) * 0.8)
    pace += (speed - pace) * (1 - Math.exp(-8 * step))
    draw()
  }

  const start = () => {
    cancelAnimationFrame(frame)
    if (still.matches) return draw() // reduced motion: one still frame
    last = performance.now()
    frame = requestAnimationFrame(loop)
  }

  const onPointer = (event: PointerEvent) => {
    target.x = event.clientX / window.innerWidth
    target.y = 1 - event.clientY / window.innerHeight
  }
  const onLost = (event: Event) => {
    event.preventDefault() // lets the browser give the context back
    cancelAnimationFrame(frame)
  }
  const onRestored = () => {
    if (setup()) {
      resize()
      start()
    }
  }

  if (!setup()) return
  resize()
  start()

  window.addEventListener('resize', resize)
  window.addEventListener('pointermove', onPointer, { passive: true })
  window.addEventListener('pointerdown', onPointer, { passive: true })
  still.addEventListener?.('change', start)
  el.addEventListener('webglcontextlost', onLost)
  el.addEventListener('webglcontextrestored', onRestored)

  cleanup = () => {
    cancelAnimationFrame(frame)
    window.removeEventListener('resize', resize)
    window.removeEventListener('pointermove', onPointer)
    window.removeEventListener('pointerdown', onPointer)
    still.removeEventListener?.('change', start)
    el.removeEventListener('webglcontextlost', onLost)
    el.removeEventListener('webglcontextrestored', onRestored)
    gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
})

onBeforeUnmount(() => cleanup())
</script>

<style scoped>
.contours {
  position: fixed;
  inset: 0;
  z-index: -1;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
</style>
