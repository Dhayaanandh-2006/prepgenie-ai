// Dots that fly together to form words and pictures. Used on the home page, for right answers,
// and to draw the tutorial videos (motion/tutorials.js).
window.Dots = (function () {
  const COLOURS = ["#0a84ff", "#5e5ce6", "#bf5af2", "#ff375f", "#ff9f0a", "#30b0c7"];
  const TAU = Math.PI * 2;

  // Small repeatable random numbers, so a video looks the same each time it is made.
  function randomFrom(seed) {
    return () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }

  // Draw a word or picture where nobody sees it, then keep every few pixels as a dot.
  function points(shape, box, most, twoLines = false) {
    const w = Math.max(1, Math.round(box.w)), h = Math.max(1, Math.round(box.h));
    const canvas = Object.assign(document.createElement("canvas"), { width: w, height: h });
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    ctx.fillStyle = ctx.strokeStyle = "#000";
    if (typeof shape === "string") {
      const font = (size) => `800 ${size}px "Segoe UI", -apple-system, sans-serif`;
      ctx.font = font(100);
      const wide = (line) => ctx.measureText(line).width, words = shape.split(" ");
      const fit = (lines) => ({ lines, size: Math.min(h * 0.86 / (1 + (lines.length - 1) * 1.05), 96 * w / Math.max(...lines.map(wide))) });
      let best = fit([shape]);
      if (twoLines) for (let i = 1; i < words.length; i++) {     // break the line where the letters become largest
        const two = fit([words.slice(0, i).join(" "), words.slice(i).join(" ")]);
        if (two.size > best.size) best = two;
      }
      ctx.font = font(best.size);
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      best.lines.forEach((line, i) => ctx.fillText(line, w / 2, h * 0.52 + (i - (best.lines.length - 1) / 2) * best.size * 0.98));
    } else {
      const size = Math.min(w, h);
      ctx.translate((w - size) / 2, (h - size) / 2);
      ctx.scale(size / 100, size / 100);                     // pictures are drawn in a 100 × 100 box
      shape(ctx);
    }
    const pixels = ctx.getImageData(0, 0, w, h).data;
    let ink = 0;
    for (let i = 3; i < pixels.length; i += 4) if (pixels[i] > 128) ink++;
    const step = Math.max(2, Math.sqrt(ink / most)), found = [];
    for (let row = 0, y = step / 2; y < h; y += step, row++)
      for (let x = (row % 2 ? step : step / 2); x < w; x += step)
        if (pixels[(Math.floor(y) * w + Math.floor(x)) * 4 + 3] > 128) found.push({ x: box.x + x, y: box.y + y, at: x / w });
    found.step = step;
    return found;
  }

  const PICTURES = {
    cap(c) {
      c.beginPath(); c.moveTo(50, 16); c.lineTo(98, 38); c.lineTo(50, 60); c.lineTo(2, 38); c.fill();
      c.beginPath(); c.moveTo(22, 53); c.lineTo(50, 66); c.lineTo(78, 53); c.lineTo(78, 72); c.quadraticCurveTo(50, 92, 22, 72); c.fill();
      c.fillRect(89, 40, 4, 30); c.beginPath(); c.arc(91, 74, 5, 0, TAU); c.fill();
    },
    tick(c) { c.lineWidth = 15; c.lineCap = c.lineJoin = "round"; c.beginPath(); c.moveTo(16, 54); c.lineTo(40, 78); c.lineTo(85, 24); c.stroke(); },
    lock(c) {
      c.lineWidth = 9; c.beginPath(); c.arc(50, 38, 20, Math.PI, 0); c.lineTo(70, 50); c.moveTo(30, 38); c.lineTo(30, 50); c.stroke();
      c.beginPath(); c.roundRect(18, 46, 64, 46, 9); c.fill();
      c.globalCompositeOperation = "destination-out"; c.beginPath(); c.arc(50, 66, 7, 0, TAU); c.fill(); c.fillRect(47, 68, 6, 13);
    },
    clock(c) { c.lineWidth = 9; c.lineCap = "round"; c.beginPath(); c.arc(50, 50, 40, 0, TAU); c.stroke(); c.beginPath(); c.moveTo(50, 27); c.lineTo(50, 51); c.lineTo(67, 61); c.stroke(); },
  };

  // A group of dots. Spare dots drift behind the word like stars.
  function swarm(count, w, h, { seed = 7, colours = COLOURS } = {}) {
    const random = randomFrom(seed);
    const dots = Array.from({ length: count }, (_, i) => ({
      x: random() * w, y: random() * h, vx: 0, vy: 0, colour: colours[i % colours.length], size: 0.6 + random() * 1.1,
      phase: random() * TAU, homeX: random() * w, homeY: random() * h, wait: 0, goal: null, radius: 1 }));
    let time = 0;
    return {
      dots,
      form(goals) {
        const order = dots.slice();
        for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
        order.forEach((dot, i) => {
          dot.goal = goals[i] || null;
          dot.wait = dot.goal ? dot.goal.at * 0.45 + random() * 0.12 : 0;      // the word is written from left to right
          if (dot.goal) { dot.radius = goals.step * 0.36; dot.colour = colours[Math.floor(dot.goal.at * colours.length * 0.999)]; }
        });
      },
      burst(cx, cy, force = 1) {
        for (const dot of dots) {
          if (!dot.goal) continue;
          const angle = Math.atan2(dot.y - cy, dot.x - cx) + (random() - 0.5), speed = (200 + random() * 620) * force;
          dot.vx += Math.cos(angle) * speed;
          dot.vy += Math.sin(angle) * speed;
          dot.goal = null;
        }
      },
      step(dt, mouse) {
        time += dt;
        for (const dot of dots) {
          let pull = 0.5, drag = 1.6, toX = dot.homeX + Math.sin(time * 0.2 + dot.phase) * 24, toY = dot.homeY + Math.cos(time * 0.17 + dot.phase) * 24;
          if (dot.goal && (dot.wait -= dt) <= 0) {
            pull = 70; drag = 9.5;                                   // a soft spring: a small bounce, then rest
            toX = dot.goal.x;
            toY = dot.goal.y + Math.sin(time * 2.2 + dot.goal.x * 0.02) * 1.6;
          }
          dot.vx += (toX - dot.x) * pull * dt;
          dot.vy += (toY - dot.y) * pull * dt;
          if (mouse) {
            const dx = dot.x - mouse.x, dy = dot.y - mouse.y, d = dx * dx + dy * dy;
            if (d < 5200) { const push = (1 - d / 5200) * 5200 * dt / (Math.sqrt(d) + 1); dot.vx += dx * push; dot.vy += dy * push; }
          }
          const slow = Math.exp(-drag * dt);
          dot.x += (dot.vx *= slow) * dt;
          dot.y += (dot.vy *= slow) * dt;
        }
      },
      draw(ctx, starAlpha = 0.5, strength = 1) {
        for (const dot of dots) {
          const busy = Math.min(1, Math.hypot(dot.vx, dot.vy) / 160);
          ctx.globalAlpha = strength * (dot.goal ? 1 : Math.max(busy, starAlpha * (0.55 + 0.45 * Math.sin(time * 1.8 + dot.phase))));
          ctx.fillStyle = dot.colour;
          ctx.beginPath();
          ctx.arc(dot.x, dot.y, dot.goal ? dot.radius : dot.size + busy * 1.2, 0, TAU);
          ctx.fill();
        }
        ctx.globalAlpha = 1;
      },
    };
  }

  const calm = matchMedia("(prefers-reduced-motion: reduce)");

  // The home page: one word or picture after the other. Click for the next one.
  function hero(section, place, shapes) {
    const canvas = Object.assign(document.createElement("canvas"), { className: "dots" });
    canvas.setAttribute("aria-hidden", "true");
    section.prepend(canvas);
    const ctx = canvas.getContext("2d");
    let group, index = 0, age = 0, last = 0, waiting = 0, mouse = null, seen = true, width = 0, hold = true;
    const next = () => {
      const outer = section.getBoundingClientRect(), inner = place.getBoundingClientRect();
      index = (index + 1) % shapes.length;
      group.form(points(shapes[index], { x: inner.left - outer.left, y: inner.top - outer.top, w: inner.width, h: inner.height }, group.dots.length - 70, true));
      hold = true;
      age = 0;
    };
    function resize() {
      const box = section.getBoundingClientRect(), scale = Math.min(devicePixelRatio || 1, 2);
      if (canvas.width === Math.floor(box.width * scale) && canvas.height === Math.floor(box.height * scale)) return;   // a phone hid its address bar
      canvas.width = box.width * scale;
      canvas.height = box.height * scale;
      ctx.setTransform(scale, 0, 0, scale, 0, 0);
      if (box.width === width) return next(index--);              // only the height changed: keep the dots
      width = box.width;
      group = swarm(width < 700 ? 850 : 1300, width, box.height);
      index--;
      next();
      if (calm.matches) for (let i = 0; i < 240; i++) group.step(1 / 60);
      paint();
    }
    function paint() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      group.draw(ctx);
    }
    function frame(now) {
      waiting = requestAnimationFrame(frame);
      const dt = Math.min(0.033, (now - last) / 1000);
      last = now;
      age += dt;
      if (hold && age > 11.5) scatter();                       // about 1.5 seconds to form, then 10 seconds to read
      if (!hold && age > 0.75) next();
      group.step(dt, mouse);
      paint();
    }
    function scatter() {
      const outer = section.getBoundingClientRect(), inner = place.getBoundingClientRect();
      group.burst(inner.left - outer.left + inner.width / 2, inner.top - outer.top + inner.height / 2);
      hold = false;
      age = 0;
    }
    function run() {
      cancelAnimationFrame(waiting);
      if (group && seen && !document.hidden && !calm.matches) { last = performance.now(); waiting = requestAnimationFrame(frame); }
    }
    section.addEventListener("pointermove", (event) => { const box = section.getBoundingClientRect(); mouse = { x: event.clientX - box.left, y: event.clientY - box.top }; }, { passive: true });
    section.addEventListener("pointerleave", () => { mouse = null; });
    place.addEventListener("click", () => { if (hold && !calm.matches) scatter(); });
    new IntersectionObserver(([entry]) => { seen = entry.isIntersecting; run(); }).observe(section);
    document.addEventListener("visibilitychange", run);
    calm.addEventListener("change", run);
    let timer;
    addEventListener("resize", () => { clearTimeout(timer); timer = setTimeout(resize, 150); });
    document.fonts.ready.then(() => { resize(); run(); });
  }

  // A small burst of confetti dots, for example on a right answer.
  function pop(x, y) {
    if (calm.matches) return;
    const canvas = Object.assign(document.createElement("canvas"), { className: "party", width: innerWidth, height: innerHeight });
    canvas.setAttribute("aria-hidden", "true");
    document.body.append(canvas);
    const ctx = canvas.getContext("2d");
    const bits = Array.from({ length: 70 }, (_, i) => {
      const angle = -Math.PI / 2 + (Math.random() - 0.5) * 2.6, speed = 220 + Math.random() * 520;
      return { x, y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, r: 2 + Math.random() * 4, colour: COLOURS[i % COLOURS.length] };
    });
    let start, last;
    requestAnimationFrame(function draw(now) {
      start ??= now;
      const dt = Math.min(0.033, (now - (last ?? now)) / 1000), age = (now - start) / 1300;
      last = now;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (const bit of bits) {
        bit.vx *= Math.exp(-2.4 * dt);
        bit.vy = bit.vy * Math.exp(-2.4 * dt) + 700 * dt;
        bit.x += bit.vx * dt;
        bit.y += bit.vy * dt;
        ctx.globalAlpha = Math.max(0, 1 - age * age);
        ctx.fillStyle = bit.colour;
        ctx.beginPath();
        ctx.arc(bit.x, bit.y, bit.r * Math.max(0, 1 - age * 0.5), 0, TAU);
        ctx.fill();
      }
      if (age < 1) requestAnimationFrame(draw);
      else canvas.remove();
    });
  }

  return { COLOURS, PICTURES, points, swarm, hero, pop };
})();
