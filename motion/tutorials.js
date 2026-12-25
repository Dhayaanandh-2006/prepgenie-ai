// The four tutorial videos on the home page: dots (static/js/dots.js) and pixel effects (pixelfx).
// motion/make_tutorials.cjs calls start(name) and then frame() for each picture.
import { createFrame, clearFrame, createFx, composite } from "pixelfx/src/core/index.js";
import * as firework from "pixelfx/src/fx/explosions/firework-burst.js";
import * as confetti from "pixelfx/src/fx/ui/confetti.js";
import * as countdown from "pixelfx/src/fx/ui/countdown.js";
import * as collect from "pixelfx/src/fx/pickups/collect-burst.js";

const W = 1280, H = 720, PX = 4, FPS = 30, INTRO = 0.9;      // the title gets this much extra time
const INK = "#f5f7ff", SOFT = "#a9b3d1", BLUE = "#4da3ff", GOOD = "#63d889", BAD = "#ff7a86", GOLD = "#ffc45c";
const canvas = Object.assign(document.createElement("canvas"), { width: W, height: H });
const ctx = canvas.getContext("2d");
const small = Object.assign(document.createElement("canvas"), { width: W / PX, height: H / PX });
const smallCtx = small.getContext("2d");
const clamp = (v) => Math.max(0, Math.min(1, v));
const smooth = (v) => { v = clamp(v); return v * v * (3 - 2 * v); };
const part = (t, from, long) => smooth((t - from) / long);                     // 0 before, 1 after
const spring = (v) => (v <= 0 ? 0 : 1 - Math.exp(-6 * v) * Math.cos(9 * v));     // comes in with a small bounce
const mix = (a, b, v) => a + (b - a) * v;

function text(words, x, y, size, colour = INK, align = "left", weight = 600) {
  ctx.font = `${weight} ${size}px "Segoe UI", sans-serif`;
  ctx.fillStyle = colour;
  ctx.textAlign = align;
  ctx.textBaseline = "middle";
  ctx.fillText(words, x, y);
}
function box(x, y, w, h, fill = "rgba(34,44,98,.88)", line = "rgba(255,255,255,.22)", r = 22) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  ctx.fillStyle = fill;
  ctx.fill();
  if (line) { ctx.strokeStyle = line; ctx.lineWidth = 2; ctx.stroke(); }
}
function layer(alpha, dy, draw, scale = 1, cx = W / 2, cy = 340) {
  if (alpha <= 0) return;
  ctx.save();
  ctx.globalAlpha = clamp(alpha);
  ctx.translate(cx, cy + dy);
  ctx.scale(scale, scale);
  ctx.translate(-cx, -cy);
  draw();
  ctx.restore();
}
function cursor(t, stops) {                              // stops: [time, x, y, click]
  let now = stops[0], next = stops[0];
  for (const stop of stops) if (stop[0] <= t) now = stop;
  next = stops[stops.indexOf(now) + 1] || now;
  const v = next === now ? 1 : part(t, Math.max(now[0] + 0.35, next[0] - 0.7), Math.min(0.7, next[0] - now[0] - 0.35));
  const x = mix(now[1], next[1], v), y = mix(now[2], next[2], v), press = now[3] ? 1 - clamp((t - now[0]) / 0.3) : 0;
  if (t < stops[0][0]) return;
  if (press) { ctx.beginPath(); ctx.arc(x, y, 14 + (1 - press) * 40, 0, 7); ctx.strokeStyle = `rgba(255,255,255,${press})`; ctx.lineWidth = 5; ctx.stroke(); }
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(2.1 - press * 0.35, 2.1 - press * 0.35);
  ctx.beginPath();
  for (const [a, b] of [[0, 0], [0, 17], [4, 13.4], [7, 19.6], [9.8, 18.3], [7, 12.3], [12.3, 12.3]]) ctx.lineTo(a, b);
  ctx.closePath();
  ctx.fillStyle = "#fff"; ctx.strokeStyle = "#10142b"; ctx.lineWidth = 1.4;
  ctx.fill(); ctx.stroke();
  ctx.restore();
}
function bubble(x, y, r, fill, colour = BLUE) {
  ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.strokeStyle = fill > 0 ? colour : "#7f8ab0"; ctx.lineWidth = 3.5; ctx.stroke();
  if (fill > 0) { ctx.beginPath(); ctx.arc(x, y, (r - 6) * Math.min(1.15, spring(fill)), 0, 7); ctx.fillStyle = colour; ctx.fill(); }
}
function mark(x, y, right, v) {
  if (v <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(spring(v), spring(v));
  ctx.beginPath(); ctx.arc(0, 0, 24, 0, 7); ctx.fillStyle = right ? GOOD : BAD; ctx.fill();
  ctx.strokeStyle = "#0b1024"; ctx.lineWidth = 6; ctx.lineCap = "round"; ctx.beginPath();
  if (right) { ctx.moveTo(-10, 1); ctx.lineTo(-3, 9); ctx.lineTo(11, -8); } else { ctx.moveTo(-8, -8); ctx.lineTo(8, 8); ctx.moveTo(8, -8); ctx.lineTo(-8, 8); }
  ctx.stroke(); ctx.restore();
}

// Each scene: title in dots, captions [time, words], effects [time, effect, x, y, options, behind the cards?], and a draw function.
const SCENES = {
  sources: {
    title: "Sources", end: "tick", long: 11.9,
    steps: [[2.3, "Try the question first"], [4.7, "Press View Answer"], [6.9, "Open the source to read more"]],
    fx: [[5.3, collect, 388, 387, { palette: ["#0b2410", "#16501c", "#22882a", "#3cc23a", "#7ee84c", "#c4ff8a", "#f0ffd6", "#ffffff"] }], [8.4, collect, 985, 420, {}]],
    draw(t) {
      const slide = part(t, 7.4, 0.8), x = mix(330, 110, slide), shown = part(t, 5.3, 0.4);
      const rows = ["The list is empty", "The list is sorted", "The list is short", "The list is linked"];
      box(x, 90, 620, 460);
      text("When can you use binary search?", x + 36, 140, 32, INK, "left", 700);
      rows.forEach((row, i) => {
        const y = 205 + i * 62;
        if (i === 1 && shown) { ctx.globalAlpha = shown; box(x + 24, y - 27, 572, 54, "rgba(99,216,137,.25)", null, 14); ctx.globalAlpha = 1; }
        bubble(x + 58, y, 15, i === 1 ? t - 3.6 : 0, shown > 0.5 ? GOOD : BLUE);
        text(row, x + 92, y, 27);
      });
      if (shown < 1) layer(1 - shown, 0, () => { box(x + 36, 456, 210, 60, "#0a84ff", null, 30); text("View Answer", x + 141, 486, 25, "#fff", "center", 700); });
      if (shown) layer(shown, 0, () => { text("Source:", x + 36, 486, 26, SOFT); text("Binary search - Wikipedia", x + 132, 486, 26, BLUE); ctx.fillStyle = BLUE; ctx.fillRect(x + 132, 503, 318, 2.5); });
      layer(part(t, 7.7, 0.4), 0, () => {
        box(820, 90, 340, 460, "rgba(255,255,255,.95)", null);
        text("Binary search", 850, 140, 30, "#1d1d1f", "left", 700);
        const lit = part(t, 8.3, 0.7);
        ctx.fillStyle = "#ffe08a"; ctx.fillRect(846, 262, 282 * lit, 74);
        ctx.fillStyle = "#c5cad8";
        [[186, 270], [218, 240], [372, 280], [404, 210], [436, 262], [468, 180]].forEach(([y, w]) => { ctx.beginPath(); ctx.roundRect(850, y, w, 12, 6); ctx.fill(); });
        text("Finds a value in", 852, 283, 25, "#1d1d1f"); text("a sorted list.", 852, 316, 25, "#1d1d1f");
      }, mix(0.6, 1, spring(t - 7.7)), 990, 320);
      cursor(t, [[2.8, 900, 600], [3.6, 388, 267, 1], [5.3, 470, 486, 1], [7.3, 590, 488, 1], [8.4, 760, 590]]);
    },
  },
  clock: {
    title: "Beat the clock", end: "clock", long: 15.4,
    steps: [[2.3, "Open Mock test and choose a length"], [4.5, "Get ready"], [7.4, "Answer before the time runs out"], [10.2, "Submit and see every solution"]],
    fx: [[4.5, countdown, 640, 320, {}], [10.5, confetti, 640, 560, {}, true], [10.5, firework, 230, 230, {}, true], [11.1, firework, 1050, 220, { palette: ["#4d0d22", "#8c1a40", "#d12a5c", "#ff375f", "#ff7a96", "#ffc2cf", "#ffffff"] }, true]],
    draw(t) {
      layer(1 - part(t, 4.2, 0.3), 0, () => [[10, "Daily test", 10], [20, "Section test", 25], [50, "Full test", 60]].forEach(([n, name, minutes], i) => {
        const on = i === 1 && t > 3.6, x = 150 + i * 340;
        box(x, 170, 300, 300, on ? "rgba(10,132,255,.45)" : undefined, on ? BLUE : undefined);
        text(String(n), x + 150, 265, 100, on ? "#fff" : BLUE, "center", 800); text(name, x + 150, 365, 32, INK, "center", 700); text(`${minutes} minutes`, x + 150, 415, 26, SOFT, "center");
      }));
      layer(part(t, 7.3, 0.3) * (1 - part(t, 10.1, 0.3)), 0, () => {
        const run = clamp((t - 7.4) / 2.6), left = Math.round(mix(1500, 95, run)), low = run > 0.8;
        box(120, 90, 1040, 460);
        text(`${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`, 640, 160, 84, low ? BAD : INK, "center", 800);
        box(170, 222, 940, 12, "rgba(255,255,255,.15)", null, 6); box(170, 222, Math.max(12, 940 * (1 - run * 0.94)), 12, low ? BAD : BLUE, null, 6);
        for (let q = 0; q < 20; q++) {
          const x = 178 + Math.floor(q / 5) * 240, y = 282 + (q % 5) * 54;
          text(String(q + 1), x, y, 23, SOFT);
          for (let i = 0; i < 4; i++) bubble(x + 56 + i * 40, y, 14, i === (q * 7 + 1) % 4 ? t - 7.6 - q * 0.115 : 0);
        }
      });
      layer(part(t, 10.3, 0.2), 0, () => { box(400, 130, 480, 350); text("17 / 20", 640, 270, 120, GOOD, "center", 800); text("Your score", 640, 385, 36, INK, "center"); text("Example result", 640, 432, 23, SOFT, "center"); }, mix(0.5, 1, spring(t - 10.3)), 640, 305);
      if (t < 4.3) cursor(t, [[2.8, 1000, 600], [3.6, 640, 400, 1]]);
    },
  },
  weak: {
    title: "Weak topics", end: "tick", long: 13.4,
    steps: [[2.3, "Answer, then mark right or wrong"], [5, "Open Weak topics to see your lowest score"], [7.6, "Practise that topic again and watch it rise"]],
    fx: [[10, collect, 850, 305, {}]],
    draw(t) {
      layer(1 - part(t, 4.7, 0.3), 0, () => ["Probability", "SQL joins", "Arrays"].forEach((name, row) => {
        const y = 185 + row * 135;
        box(200, y - 52, 880, 104);
        text(name, 240, y, 34, INK, "left", 700);
        for (let i = 0; i < 6; i++) mark(560 + i * 84, y, [[0, 1, 0, 0, 1, 0], [1, 1, 0, 1, 0, 1], [1, 1, 1, 1, 1, 0]][row][i] === 1, t - 2.8 - i * 0.22 - row * 0.1);
      }));
      layer(part(t, 4.9, 0.3), 0, () => {
        const grow = spring((t - 5.1) * 0.8), rise = part(t, 8.3, 1.8);
        [["Probability", mix(33, 78, rise)], ["SQL joins", 67], ["Arrays", 83]].forEach(([name, score], i) => {
          const y = 185 + i * 135, low = i === 0 && score < 60, pulse = low ? 0.16 + 0.12 * Math.sin(t * 6) : 0;
          if (i === 0 && t < 10.4) box(140, y - 58, 1000, 116, `rgba(255,122,134,${pulse})`, low ? BAD : GOOD);
          text(name, 180, y, 34, INK, "left", 700);
          box(420, y - 20, 560, 40, "rgba(255,255,255,.12)", null, 20);
          box(420, y - 20, Math.max(40, 560 * score / 100 * Math.min(1, grow)), 40, low ? BAD : i === 0 ? GOOD : BLUE, null, 20);
          text(`${Math.round(score * Math.min(1, grow))}%`, 1010, y, 36, low ? BAD : INK, "left", 800);
        });
      });
      if (t > 6.8 && t < 8.6) cursor(t, [[6.8, 1000, 610], [7.8, 300, 200, 1]]);
    },
  },
  private: {
    title: "Private", end: "lock", long: 12.9,
    steps: [[2.3, "No account and no password"], [4.8, "Your scores are saved on this computer"], [7.6, "Your topic is searched online. Your scores are not sent."]],
    fx: [[6.9, collect, 640, 440, {}]],
    draw(t) {
      layer(1 - part(t, 4.5, 0.3), 0, () => {
        box(440, 110, 400, 400);
        text("Sign up", 640, 170, 38, INK, "center", 700);
        ["Email", "Password"].forEach((name, i) => { box(480, 220 + i * 80, 320, 58, "rgba(255,255,255,.08)", undefined, 14); text(name, 504, 249 + i * 80, 25, SOFT); });
        box(480, 400, 320, 62, "rgba(77,163,255,.4)", null, 31); text("Create account", 640, 431, 26, INK, "center");
        const v = part(t, 3.4, 0.35), w = part(t, 3.65, 0.35);
        ctx.strokeStyle = BAD; ctx.lineWidth = 20; ctx.lineCap = "round";
        if (v) { ctx.beginPath(); ctx.moveTo(420, 100); ctx.lineTo(mix(420, 860, v), mix(100, 520, v)); ctx.stroke(); }
        if (w) { ctx.beginPath(); ctx.moveTo(860, 100); ctx.lineTo(mix(860, 420, w), mix(100, 520, w)); ctx.stroke(); }
      });
      layer(part(t, 4.6, 0.4), 0, () => {
        const x = mix(640, 400, part(t, 7.5, 0.7));
        if (t > 7.9) for (let i = 0; i < 64; i++) {                         // a shield of dots
          const angle = i / 64 * Math.PI * 2 + t * 0.35, r = mix(420, 262, spring(t - 7.9 - (i % 8) * 0.03));
          ctx.beginPath(); ctx.arc(x + Math.cos(angle) * r, 330 + Math.sin(angle) * r * 0.86, 5.5, 0, 7); ctx.fillStyle = Dots.COLOURS[i % 6]; ctx.fill();
        }
        box(x - 190, 200, 380, 240, "#141b3a", "#8fa3e6", 18);
        ctx.beginPath(); ctx.moveTo(x - 236, 484); ctx.lineTo(x + 236, 484); ctx.lineTo(x + 196, 446); ctx.lineTo(x - 196, 446); ctx.closePath(); ctx.fillStyle = "#8fa3e6"; ctx.fill();
        ["Probability  78%", "SQL joins  67%", "Arrays  83%"].forEach((row, i) => {
          const v = part(t, 5 + i * 0.55, 0.7);
          layer(v, 0, () => { const y = mix(-20, 250 + i * 66, v), px = mix(x + (i - 1) * 380, x, v); box(px - 150, y - 25, 300, 50, "rgba(77,163,255,.32)", null, 12); text(row, px, y, 25, INK, "center"); });
        });
        layer(part(t, 8.2, 0.4), 0, () => {
          ctx.strokeStyle = GOLD; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.arc(1010, 320, 95, 0, 7); ctx.stroke();
          for (const s of [0.38, 1]) { ctx.beginPath(); ctx.ellipse(1010, 320, 95 * s * 0.98, 95, 0, 0, 7); ctx.lineWidth = 3.5; ctx.stroke(); }
          ctx.beginPath(); ctx.moveTo(915, 320); ctx.lineTo(1105, 320); ctx.moveTo(928, 272); ctx.lineTo(1092, 272); ctx.moveTo(928, 368); ctx.lineTo(1092, 368); ctx.stroke();
        });
        const send = part(t, 8.8, 1.1);
        if (send > 0 && send < 1) { const px = mix(560, 930, send), y = 320 - Math.sin(send * Math.PI) * 90; box(px - 110, y - 26, 220, 52, GOLD, null, 26); text("Probability", px, y, 26, "#2a1c00", "center", 700); }
      });
      if (t < 4.6) cursor(t, [[2.6, 1040, 600], [3.4, 900, 560]]);
    },
  },
};

function pixels(target, behind, alpha) {                // the pixelfx effects, drawn small and shown 4 times larger
  clearFrame(target);
  effects.forEach((fx, i) => { if (fx && !fx.done() && Boolean(scene.fx[i][5]) === behind) { fx.update(1 / FPS); fx.draw(target); } });
  const image = smallCtx.createImageData(W / PX, H / PX);
  composite(target, image.data);
  smallCtx.putImageData(image, 0, 0);
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(small, 0, 0, W, H);
  ctx.restore();
}

let scene, swarm, back, front, time, effects, mode;
window.start = function start(name) {
  scene = SCENES[name];
  swarm = Dots.swarm(1150, W, H, { seed: 11, colours: ["#4da3ff", "#7d7aff", "#d07bff", "#ff6b8a", "#ffb340", "#5ad1e6"] });
  back = createFrame(W / PX, H / PX);
  front = createFrame(W / PX, H / PX);
  effects = [];
  time = 0;
  mode = "";
  return Math.round(scene.long * FPS);
};
window.frame = function frame() {
  const t = time - INTRO, last = scene.long - INTRO - 2.8;                          // the dots form a picture at the end
  const enter = (name, work) => { if (mode < name) { mode = name; work(); } };
  if (time >= 0.05) enter("a", () => swarm.form(Dots.points(scene.title, { x: 120, y: 210, w: 1040, h: 260 }, 1080)));
  if (t >= 1.85) enter("b", () => swarm.burst(W / 2, 340, 1.3));
  if (t >= last) enter("c", () => swarm.form(Dots.points(Dots.PICTURES[scene.end], { x: 440, y: 130, w: 400, h: 400 }, 1000)));
  if (time >= scene.long - 0.4) enter("d", () => swarm.burst(W / 2, 330, 1.3));
  for (let i = 0; i < 4; i++) swarm.step(1 / FPS / 4);

  const sky = ctx.createLinearGradient(0, 0, W, H);
  sky.addColorStop(0, "#070c24"); sky.addColorStop(0.55, "#101a48"); sky.addColorStop(1, "#2a1148");
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);
  const show = part(t, 2.1, 0.35) * (1 - part(t, last - 0.15, 0.35));
  swarm.draw(ctx, 0.7, 1 - show * 0.55);
  scene.fx.forEach(([at, module, x, y, options], i) => { if (t >= at && !effects[i]) effects[i] = createFx(module, { x: Math.round(x / PX), y: Math.round(y / PX), seed: 5 + i, ...options }); });
  pixels(back, true, show);
  layer(show, 0, () => scene.draw(t));
  const current = scene.steps.findLastIndex(([at]) => t >= at);
  if (current >= 0 && t < last) {
    const [at, words] = scene.steps[current], v = part(t, at, 0.3);
    layer(v * show, (1 - v) * 24, () => {
      ctx.font = '700 38px "Segoe UI", sans-serif';
      const wide = ctx.measureText(words).width + 76, x = (W - wide) / 2;
      ctx.beginPath(); ctx.arc(x + 27, 632, 27, 0, 7); ctx.fillStyle = "#0a84ff"; ctx.fill();
      text(String(current + 1), x + 27, 633, 31, "#fff", "center", 800);
      text(words, x + 76, 632, 38, INK, "left", 700);
    });
  }
  pixels(front, false, show);
  time += 1 / FPS;
  return canvas.toDataURL("image/jpeg", 0.93);
};
