// Speed maths, English practice, writing tasks and the speaking test. The best results stay in this browser.
const drill = document.getElementById("drill"), content = JSON.parse(drill.dataset.content);
const bestKey = (name) => `best-${document.body.dataset.user}-${name}`;
const mixed = (items) => items.map((item) => [Math.random(), item]).sort((a, b) => a[0] - b[0]).map(([, item]) => item);
const pick = (from, to) => from + Math.floor(Math.random() * (to - from + 1));
const press = (text, onclick, quiet) => el("button", { type: "button", className: quiet ? "quiet" : "", onclick }, text);
function keepBest(name, value) {                         // true for a new best result
  const before = Number(localStorage.getItem(bestKey(name)) || 0);
  if (value > before) localStorage.setItem(bestKey(name), value);
  return value > before;
}
const bestText = (name, unit) => { const best = localStorage.getItem(bestKey(name)); return el("p", { className: "muted" }, best ? `Your best result: ${best}${unit}` : "No result yet."); };

const drills = {
  /* ---------- speed maths ---------- */
  speed() {
    const LEVELS = {
      easy: ["Easy", [() => { const a = pick(12, 89), b = pick(12, 89); return [`${a} + ${b}`, a + b]; }, () => { const a = pick(40, 99), b = pick(11, 39); return [`${a} − ${b}`, a - b]; }, () => { const a = pick(3, 12), b = pick(3, 12); return [`${a} × ${b}`, a * b]; }]],
      medium: ["Medium", [() => { const a = pick(12, 39), b = pick(4, 9); return [`${a} × ${b}`, a * b]; }, () => { const b = pick(4, 15), n = pick(6, 25); return [`${b * n} ÷ ${b}`, n]; }, () => { const p = pick(1, 9) * 10, n = pick(3, 40) * 10; return [`${p}% of ${n}`, p * n / 100]; }, () => { const a = pick(150, 899), b = pick(120, 899); return [`${a} + ${b}`, a + b]; }]],
      hard: ["Hard", [() => { const a = pick(12, 35); return [`${a}²`, a * a]; }, () => { const a = pick(13, 49), b = pick(12, 25); return [`${a} × ${b}`, a * b]; }, () => { const p = pick(1, 19) * 5, n = pick(2, 30) * 20; return [`${p}% of ${n}`, p * n / 100]; }, () => { const a = pick(2, 12); return [`${a}³`, a ** 3]; }, () => { const d = pick(3, 9), n = pick(2, d - 1), k = pick(6, 30); return [`${n}/${d} of ${d * k}`, n * k]; }]],
    };
    const TRICKS = [["× 5", "Take half and add a zero: 48 × 5 = 240."], ["× 25", "Divide by 4 and add two zeros: 36 × 25 = 900."], ["Square of a number that ends in 5", "35²: 3 × 4 = 12, then write 25: 1225."], ["15%", "10% and half of it: 15% of 80 = 8 + 4 = 12."], ["× 99", "Times 100, minus the number: 47 × 99 = 4700 − 47 = 4653."], ["x% of y", "It is the same as y% of x: 16% of 50 = 50% of 16 = 8."]];
    const home = () => drill.replaceChildren(el("section", { className: "sheet drill-card" }, el("h2", {}, "60 seconds. How many can you solve?"), el("p", {}, "No paper and no calculator. The next one comes as soon as your answer is correct."),
      el("div", { className: "actions" }, Object.entries(LEVELS).map(([key, [name]]) => press(name, () => round(key)))), Object.entries(LEVELS).map(([key, [name]]) => localStorage.getItem(bestKey("speed-" + key)) ? el("p", { className: "muted" }, `${name}, best: ${localStorage.getItem(bestKey("speed-" + key))} correct`) : null)),
      el("h2", {}, "Tricks that save time"), el("dl", { className: "words sheet" }, TRICKS.map(([name, text]) => el("div", {}, el("dt", {}, name), el("dd", {}, text)))));
    function round(level) {
      const end = Date.now() + 60000, missed = [];
      let right = 0, now;
      const sum = el("p", { className: "drill-sum", "aria-live": "polite" }), clock = el("p", { className: "muted", role: "timer" }), field = el("input", { inputMode: "numeric", autocomplete: "off", "aria-label": "Your answer", maxLength: 7 });
      const next = () => { const before = now?.[0]; do now = LEVELS[level][1][pick(0, LEVELS[level][1].length - 1)](); while (now[0] === before); sum.textContent = now[0]; field.value = ""; field.focus(); };
      const skip = () => { missed.push(now); next(); };
      field.oninput = () => { if (Number(field.value.trim() || NaN) === now[1]) { right++; next(); } };
      drill.replaceChildren(el("section", { className: "sheet drill-card" }, clock, sum, el("form", { onsubmit: (event) => { event.preventDefault(); skip(); } }, field, el("button", { type: "submit", className: "quiet" }, "Skip"))));
      next();
      const show = () => {
        const left = Math.ceil((end - Date.now()) / 1000);
        if (!field.isConnected) return clearInterval(timer);
        clock.textContent = `${Math.max(0, left)} seconds, ${right} correct`;
        if (left > 0) return;
        clearInterval(timer);
        const best = keepBest("speed-" + level, right);
        drill.replaceChildren(el("section", { className: "sheet drill-card" }, el("h2", {}, `${right} correct in 60 seconds`), el("p", {}, best ? "That is your new best result!" : "Try again. A little every day makes you fast."), missed.length ? el("div", {}, el("h3", {}, "You skipped"), list(missed.map(([text, answer]) => `${text} = ${answer}`))) : null,
          el("div", { className: "actions" }, press("Again", () => round(level)), press("Other level", home, true))));
      };
      const timer = setInterval(show, 250);
      show();
    }
    home();
  },

  /* ---------- English practice ---------- */
  english() {
    const home = () => drill.replaceChildren(el("div", { className: "cards" }, [["Spot the error", "Click the part with the mistake. 8 sentences.", errors, "errors"], ["Sentence order", "Put four sentences into the correct order. 4 texts.", orders, "orders"], ["Reading", "Read a short text and answer 3 questions.", reading, "reading"]].map(([name, text, start, key]) =>
      el("section", { className: "sheet drill-choice" }, el("h2", {}, name), el("p", {}, text), bestText("english-" + key, "%"), press("Start", start)))));
    // Shows one question after the other. ask(item, answered) returns the question, and calls answered(true or false, explanation).
    function round(key, items, ask) {
      let place = 0, right = 0;
      const show = () => {
        if (place === items.length) {
          const percent = Math.round(right / items.length * 100), best = keepBest("english-" + key, percent);
          return drill.replaceChildren(el("section", { className: "sheet drill-card" }, el("h2", {}, `${right} of ${items.length} correct`), el("p", {}, best ? "That is your new best result!" : "Read the rules of your mistakes again, then repeat it."), el("div", { className: "actions" }, press("All English parts", home))));
        }
        const after = el("div", { role: "status" });
        const answered = (good, why) => { if (after.childElementCount) return; right += good; after.append(el("p", { className: "verdict " + (good ? "good" : "bad") }, good ? "Correct" : "Not correct"), ...why.map((line) => el("p", {}, line)), press(place + 1 === items.length ? "See the result" : "Next →", () => { place++; show(); })); after.lastChild.focus(); };
        drill.replaceChildren(el("section", { className: "sheet drill-question" }, el("p", { className: "muted" }, `${place + 1} of ${items.length}`), ...ask(items[place], answered), after));
      };
      show();
    }
    const mark = (buttons, chosen, correct) => buttons.forEach((button, i) => { button.disabled = true; if (i === correct) button.classList.add("right"); else if (i === chosen) button.classList.add("wrong"); });
    const errors = () => round("errors", mixed(content.errors).slice(0, 8), (item, answered) => {
      const buttons = [...item.parts, "No error"].map((part, i) => el("button", { type: "button", onclick: () => { const place = item.wrong ? item.wrong - 1 : item.parts.length; mark(buttons, i, place); answered(i === place, [item.wrong ? `Correct: “${item.correct}”` : "", item.why].filter(Boolean)); } }, part));
      return [el("h2", {}, "Which part has the mistake?"), el("div", { className: "drill-parts" }, buttons)];
    });
    const reading = () => { const text = content.passages[pick(0, content.passages.length - 1)]; round("reading", text.questions, (item, answered) => {
      const buttons = item.options.map((option, i) => el("button", { type: "button", onclick: () => { mark(buttons, i, item.correct); answered(i === item.correct, [item.why]); } }, option));
      return [el("h2", {}, text.title), el("p", { className: "drill-text" }, text.text), el("p", { className: "question" }, item.question), el("div", { className: "drill-options" }, buttons)];
    }); };
    const orders = () => round("orders", mixed(content.orders).slice(0, 4), (item, answered) => {
      let shown = mixed(item), chosen = [];
      while (shown.every((s, i) => s === item[i])) shown = mixed(item);
      const buttons = shown.map((s) => el("button", { type: "button", onclick: () => { chosen = chosen.includes(s) ? chosen.filter((c) => c !== s) : [...chosen, s]; paint(); } }));
      const check = press("Check", () => { const good = item.every((s, i) => s === chosen[i]); buttons.forEach((b) => { b.disabled = true; }); check.hidden = true; answered(good, good ? [] : ["The correct order:", ...item.map((s, i) => `${i + 1}. ${s}`)]); });
      const paint = () => { buttons.forEach((button, i) => { const n = chosen.indexOf(shown[i]) + 1; button.replaceChildren(el("b", {}, n || "·"), " " + shown[i]); button.setAttribute("aria-pressed", String(n > 0)); }); check.disabled = chosen.length < item.length; };
      paint();
      return [el("h2", {}, "Click the sentences in the correct order"), el("p", { className: "muted" }, "Click a sentence again to take it out."), el("div", { className: "drill-options" }, buttons), check];
    });
    home();
  },

  /* ---------- writing ---------- */
  writing() {
    const home = () => drill.replaceChildren(el("div", { className: "cards" }, Object.entries(content).map(([key, t]) => el("section", { className: "sheet drill-choice" }, el("p", { className: "muted" }, `${t.kind}, ${t.minutes} minutes`), el("h2", {}, t.title), bestText("writing-" + key, " of 10"), press("Write", () => write(key, t))))));
    function write(key, t) {
      const draft = bestKey("draft-" + key), text = el("textarea", { rows: 14, maxLength: 4000, spellcheck: false, "aria-label": "Your text", value: localStorage.getItem(draft) || "" }), clock = el("strong", { role: "timer" }), count = el("span", { className: "muted" }), result = el("div", { role: "status" }), end = Date.now() + t.minutes * 60000;
      const send = el("button", { type: "submit" }, "Check my text");
      const words = () => { const n = text.value.split(/\s+/).filter(Boolean).length; count.textContent = `${n} words (${t.least} to ${t.most})`; };
      text.oninput = () => { words(); localStorage.setItem(draft, text.value); };
      const tick = () => { if (!text.isConnected) return clearInterval(timer); const left = Math.max(0, Math.round((end - Date.now()) / 1000)); clock.textContent = left ? `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}` : "The time is over. In the real test you would stop here."; };
      drill.replaceChildren(el("section", { className: "sheet drill-question" }, el("div", { className: "title-row" }, el("h2", {}, t.title), clock), el("p", {}, t.task), el("form", { onsubmit: async (event) => {
        event.preventDefault();
        send.disabled = true;
        result.replaceChildren(el("p", {}, "Reading your text…"));
        try {
          const f = await api("/writing/check", { task: key, text: text.value }), part = (name, lines) => lines.length ? [el("h3", {}, name), list(lines)] : [];
          keepBest("writing-" + key, f.score);
          result.replaceChildren(el("p", { className: "verdict " + (f.score >= 6 ? "good" : "bad") }, `${f.score} of 10 points`), ...part("What is good", f.good), ...part("What to change", f.better),
            ...(f.fixes.length ? [el("h3", {}, "Corrections"), el("ul", { className: "fixes" }, f.fixes.map((x) => el("li", {}, el("del", {}, x.from), " → ", el("ins", {}, x.to), el("span", { className: "muted" }, " " + x.why))))] : []),
            el("p", { className: "muted" }, f.by === "ai" ? "Checked by the AI. It can make mistakes." : "Checked by simple rules: length, form and common mistakes. They cannot judge what you say."));
          result.scrollIntoView({ block: "nearest" });
        } catch (error) { result.replaceChildren(el("p", { className: "verdict bad" }, error.message)); }
        send.disabled = false;
      } }, text, el("div", { className: "actions" }, send, press("Other tasks", home, true), count)), result));
      words();
      const timer = setInterval(tick, 500);
      tick();
      text.focus();
    }
    home();
  },

  /* ---------- the speaking test ---------- */
  speaking() {
    const plain = (text) => text.toLowerCase().replace(/[’']/g, "").replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter(Boolean);
    function same(wanted, said) {                      // which words of the sentence were heard, in the right order
      const a = plain(wanted), b = plain(said), t = Array.from({ length: a.length + 1 }, () => new Array(b.length + 1).fill(0));
      for (let i = a.length - 1; i >= 0; i--) for (let j = b.length - 1; j >= 0; j--) t[i][j] = a[i] === b[j] ? t[i + 1][j + 1] + 1 : Math.max(t[i + 1][j], t[i][j + 1]);
      const heard = [];
      for (let i = 0, j = 0; i < a.length;) { if (j < b.length && a[i] === b[j]) { heard.push(true); i++; j++; } else if (j < b.length && t[i][j + 1] >= t[i + 1][j]) j++; else { heard.push(false); i++; } }
      return heard;
    }
    let mouth, ears;
    const home = () => drill.replaceChildren(el("section", { className: "sheet drill-card" }, el("h2", {}, "About 5 minutes, three parts"), list(["Read 4 sentences aloud.", "Listen to 4 sentences and repeat them. You do not see them.", "Speak about a topic for 45 seconds."]), el("p", {}, "Sit in a quiet room. Allow the microphone when the browser asks."), bestText("speaking", "%"), press("Start", test)));
    async function test() {
      drill.replaceChildren(el("p", { role: "status" }, "Getting ready…"));
      await askOwnVoice();
      mouth ||= makeMouth("hr", () => {});
      const tasks = [...mixed(content.read).slice(0, 4).map((text) => ({ text, kind: "Read aloud" })), ...mixed(content.repeat).slice(0, 4).map((text) => ({ text, kind: "Listen and repeat" })), { text: content.topics[pick(0, content.topics.length - 1)], kind: "Speak for 45 seconds" }], results = [];
      const step = (n) => {
        if (n === tasks.length) return finish(tasks, results);
        const { text, kind } = tasks[n], repeat = kind.startsWith("Listen"), free = kind.startsWith("Speak"), heard = el("p", { className: "drill-heard", "aria-live": "polite" }), problem = el("p", { className: "verdict bad", role: "alert", hidden: true }), after = el("div");
        const line = el("p", { className: "drill-line" }, repeat ? "Listen first" : text);
        let said = "", timer;
        const done = press("Done", () => end(), true), speak = press("Speak", begin);
        done.hidden = true;
        speak.disabled = repeat;
        drill.replaceChildren(el("section", { className: "sheet drill-card" }, el("p", { className: "muted" }, `${n + 1} of ${tasks.length}`), el("h2", {}, kind), line, el("div", { className: "actions" }, speak, done), problem, heard, after));
        const events = { onText: (t) => { said = t; heard.textContent = t; }, onLevel: () => {}, onError: (words) => { clearInterval(timer); ears.stop(); problem.textContent = words; problem.hidden = false; speak.hidden = false; done.hidden = true; if (!after.childElementCount) after.append(press("Skip this one", () => { results[n] = null; step(n + 1); }, true)); }, address: () => "/api/voice/listen" };
        async function begin() {
          problem.hidden = true;
          after.replaceChildren();
          said = heard.textContent = "";
          ears = usesOwnEars() ? ownEars(events) : browserEars(events);
          ears.start("");
          speak.hidden = true;
          done.hidden = false;
          if (repeat) line.textContent = "Say it now";
          const began = Date.now();
          timer = setInterval(() => {                 // it notices when you have finished
            if (!line.isConnected) { clearInterval(timer); return ears.stop(); }
            const seconds = (Date.now() - began) / 1000, silent = Date.now() - ears.lastVoice;
            if (free) heard.dataset.left = `${Math.max(0, Math.ceil(45 - seconds))} s`;
            if (free ? seconds >= 45 : said && !ears.waiting && silent > 2200) end();
          }, 250);
        }
        async function end() {
          clearInterval(timer);
          done.disabled = true;
          await ears.stop(true);
          done.hidden = true;
          if (free) { const words = plain(said).length, seconds = Math.max(1, ears.spoken / 1000); results[n] = { said, words, speed: Math.round(words / seconds * 60) }; return step(n + 1); }
          const marks = same(text, said), share = marks.filter(Boolean).length / marks.length;
          results[n] = { said, share };
          line.replaceChildren(...text.split(" ").flatMap((word, i) => [el("span", { className: marks[i] ? "heard" : "missed" }, word), " "]));
          after.replaceChildren(el("p", {}, `${Math.round(share * 100)}% of the words were understood.`), el("div", { className: "actions" }, press("Next →", () => step(n + 1)), press("Try again", () => step(n), true)));
        }
        if (repeat) mouth.speak(text, () => line.isConnected).then((ok) => { if (ok) { speak.disabled = false; begin(); } });
      };
      step(0);
    }
    function finish(tasks, results) {
      const sentences = results.slice(0, 8).filter(Boolean), talk = results[8], percent = sentences.length ? Math.round(sentences.reduce((sum, r) => sum + r.share, 0) / sentences.length * 100) : 0;
      if (percent) keepBest("speaking", percent);
      drill.replaceChildren(el("section", { className: "sheet drill-card" }, el("h2", {}, sentences.length ? `${percent}% of your words were understood` : "No sentence was spoken"),
        list([sentences.length && percent < 80 ? "Speak a little slower and end every word clearly." : sentences.length && "You speak clearly.", talk && (talk.words < 50 ? `In the free part you said ${talk.words} words. Aim for 75 or more: say what, why, and one example.` : `In the free part you said ${talk.words} words. Well done.`), talk && talk.speed > 175 && `You spoke fast there: about ${talk.speed} words a minute. 110 to 160 is good.`].filter(Boolean)),
        el("div", { className: "actions" }, press("Again", test), press("Back", home, true))), el("h2", {}, "Your sentences"), el("ul", { className: "sheet drill-said" }, tasks.slice(0, 8).map((t, i) => el("li", {}, el("p", {}, `${t.text} `, el("strong", {}, results[i] ? `${Math.round(results[i].share * 100)}%` : "skipped"))))));
    }
    addEventListener("pagehide", () => { mouth?.close(); ears?.stop(); });
    home();
  },
};
drills[drill.dataset.drill]();
