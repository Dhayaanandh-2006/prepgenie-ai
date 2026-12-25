// Pixel fireworks for a good mock test score (pixelfx). Use: party()
import { createFrame, clearFrame, createFx, composite } from "pixelfx/src/core/index.js";
import * as firework from "pixelfx/src/fx/explosions/firework-burst.js";

const BLUE = ["#0b2a5c", "#10479c", "#0a66d6", "#0a84ff", "#5cb0ff", "#b5dcff", "#ffffff"];
const PINK = ["#4d0d22", "#8c1a40", "#d12a5c", "#ff375f", "#ff7a96", "#ffc2cf", "#ffffff"];

window.party = function party() {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const scale = 3, w = Math.ceil(innerWidth / scale), h = Math.ceil(innerHeight / scale);
  const canvas = Object.assign(document.createElement("canvas"), { width: w, height: h, className: "party" });
  canvas.setAttribute("aria-hidden", "true");
  document.body.append(canvas);
  const ctx = canvas.getContext("2d"), frame = createFrame(w, h), image = ctx.createImageData(w, h);
  const waiting = [[0.25, 0.35, 0, BLUE], [0.72, 0.28, 0.5, PINK], [0.5, 0.42, 1.1, BLUE]].map(([x, y, at, palette], i) =>
    ({ at, fx: createFx(firework, { x: Math.round(w * x), y: Math.round(h * y), palette, seed: 9 + i }) }));
  let start, last;
  requestAnimationFrame(function draw(now) {
    start ??= now;
    const dt = Math.min(0.05, (now - (last ?? now)) / 1000), t = (now - start) / 1000;
    last = now;
    clearFrame(frame);
    const live = waiting.filter((shot) => !shot.fx.done());
    for (const shot of live) if (t >= shot.at) { shot.fx.update(dt); shot.fx.draw(frame); }
    composite(frame, image.data);
    ctx.putImageData(image, 0, 0);
    if (live.length && t < 8) requestAnimationFrame(draw);
    else canvas.remove();
  });
};
