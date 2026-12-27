// The liquid background on every page: glowing waves drawn by the graphics card.
// Without WebGL, glass.css shows a still colour gradient instead.
(function () {
  const SHADER = `
    precision highp float;
    uniform vec2 size; uniform vec2 mouse; uniform float time; uniform float dark;
    // Height of the liquid. Bending the coordinates again and again makes it flow.
    float height(vec2 p) {
      for (float i = 1.0; i < 4.0; i++) {
        p.x += 0.55 / i * cos(i * 1.6 * p.y + time * 0.55 + i);
        p.y += 0.45 / i * cos(i * 1.4 * p.x + time * 0.40);
      }
      return sin(p.x * 1.3 + p.y * 1.7);
    }
    void main() {
      vec2 p = (gl_FragCoord.xy * 2.0 - size) / min(size.x, size.y) * 0.85;
      vec2 away = p - mouse;                                 // the pointer pushes a soft ripple
      float d = length(away);
      p += away * 0.22 * exp(-d * d * 3.0);
      float h = height(p), e = 0.02;
      vec2 slope = vec2(height(p + vec2(e, 0.0)) - h, height(p + vec2(0.0, e)) - h) / e;
      vec3 normal = normalize(vec3(-slope, 2.6));
      float shine = pow(max(dot(normal, normalize(vec3(-0.45, 0.6, 1.0))), 0.0), 26.0);
      float rim = pow(1.0 - abs(h), 5.0);                    // thin glowing bands
      float a = 0.5 + 0.5 * h, b = 0.5 + 0.5 * sin(p.x * 0.8 - p.y * 0.5 + time * 0.2);
      vec3 light = mix(mix(vec3(0.78, 0.88, 1.0), vec3(0.88, 0.84, 1.0), b), mix(vec3(0.97, 0.98, 1.0), vec3(1.0, 0.90, 0.93), b), a);
      light += shine * 0.16 + rim * 0.05 * vec3(0.4, 0.8, 1.0);
      vec3 night = mix(mix(vec3(0.01, 0.03, 0.10), vec3(0.07, 0.03, 0.16), b), mix(vec3(0.02, 0.11, 0.24), vec3(0.17, 0.05, 0.20), b), a);
      night += shine * 0.10 * vec3(0.5, 0.7, 1.0) + rim * vec3(0.02, 0.08, 0.16);
      gl_FragColor = vec4(min(mix(light, night, dark), 1.0), 1.0);
    }`;
  const canvas = document.createElement("canvas");
  canvas.id = "liquid";
  canvas.setAttribute("aria-hidden", "true");
  const gl = canvas.getContext("webgl", { alpha: false, antialias: false, depth: false, powerPreference: "low-power" });
  if (!gl) return;

  const program = gl.createProgram();
  for (const [type, code] of [[gl.VERTEX_SHADER, "attribute vec2 at; void main() { gl_Position = vec4(at, 0.0, 1.0); }"], [gl.FRAGMENT_SHADER, SHADER]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, code);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return;
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);   // one big triangle
  const at = gl.getAttribLocation(program, "at");
  gl.enableVertexAttribArray(at);
  gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  const place = (name) => gl.getUniformLocation(program, name);
  const size = place("size"), mouse = place("mouse"), time = place("time"), dark = place("dark");
  document.body.prepend(canvas);

  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const pointer = { x: 9, y: 9, toX: 9, toY: 9 };
  let clock = 20 + Math.random() * 40, last = 0, waiting = 0;

  function resize() {
    canvas.width = Math.max(1, Math.round(innerWidth / 2));       // half size is enough, because the picture is soft
    canvas.height = Math.max(1, Math.round(innerHeight / 2));
    gl.viewport(0, 0, canvas.width, canvas.height);
    draw();
  }
  function draw() {
    gl.uniform2f(size, canvas.width, canvas.height);
    gl.uniform2f(mouse, pointer.x, pointer.y);
    gl.uniform1f(time, clock);
    gl.uniform1f(dark, document.documentElement.dataset.theme === "dark" ? 1 : 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function frame(now) {
    waiting = requestAnimationFrame(frame);
    if (now - last < 30) return;                                  // about 30 pictures a second saves battery
    clock += Math.min(now - last, 100) / 1000;
    last = now;
    pointer.x += (pointer.toX - pointer.x) * 0.08;
    pointer.y += (pointer.toY - pointer.y) * 0.08;
    draw();
  }
  function run() {                                                // stands still for reduced motion and hidden tabs
    cancelAnimationFrame(waiting);
    if (calm.matches || document.hidden || localStorage.getItem("motion") === "off") draw();
    else waiting = requestAnimationFrame(frame);
  }
  addEventListener("pointermove", (event) => {
    const unit = Math.min(innerWidth, innerHeight);
    pointer.toX = (event.clientX * 2 - innerWidth) / unit * 0.85;
    pointer.toY = (innerHeight - event.clientY * 2) / unit * 0.85;
  }, { passive: true });
  canvas.addEventListener("webglcontextlost", () => { cancelAnimationFrame(waiting); canvas.remove(); });
  addEventListener("resize", resize);
  document.addEventListener("themechange", draw);
  document.addEventListener("visibilitychange", run);
  calm.addEventListener("change", run);
  document.addEventListener("motionchange", run);         // the switch in the settings
  resize();
  run();
})();
