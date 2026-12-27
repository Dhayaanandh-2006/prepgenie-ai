// Genie, the floating genie of the logo, and its chat window. openHelper({question, challenge, editor, title, ask}) opens it for one question.
const openHelper = (() => {
  const { user, name } = document.body.dataset;
  const KEY = "genie-chat-" + user;                       // the chat stays while you move between pages, and goes when you log out
  const wide = matchMedia("(min-width: 72rem)");
  let about = {}, onThisPage = false, talk = [], busy = null, docked = false;
  const genie = () => document.getElementById("genie").content.firstElementChild.cloneNode(true);
  const tool = (label, onclick, text) => el("button", { type: "button", className: "quiet", title: label, "aria-label": label, onclick }, text);

  const log = el("div", { className: "chat-log", role: "log", "aria-live": "polite" });
  const topic = el("p", { className: "chat-topic" });
  const chips = el("div", { className: "chat-chips" });
  const mood = el("span", {}, "Your study genie");
  const input = el("textarea", { rows: 1, maxLength: 2000, placeholder: "Ask Genie anything…", "aria-label": "Your message" });
  const send = el("button", { type: "submit", className: "chat-send" });
  const status = el("p", { className: "muted chat-status" });
  const dock = tool("Open at the side", () => { docked = !docked; place(); }, "⇥");
  const panel = el("aside", { id: "chat", className: "chat", hidden: true, "aria-label": "Chat with Genie" },
    el("header", {}, genie(), el("div", {}, el("strong", {}, "Genie"), mood), tool("Start a new chat", () => { clear(); input.focus(); }, "New chat"), dock, tool("Close the chat", close, "✕")),
    topic, log, chips, el("form", { onsubmit: (event) => { event.preventDefault(); if (busy) busy.abort(); else ask(input.value); } }, input, send), status);
  const launcher = el("button", { type: "button", className: "chat-open", "aria-label": "Chat with Genie, your study genie", onclick: () => open() }, genie());
  const hello = el("button", { type: "button", className: "chat-hello", hidden: true, tabIndex: -1, onclick: () => open() });
  document.body.append(panel, hello, launcher);
  document.addEventListener("click", (event) => { if (event.target.closest('a[href="#genie"]')) { event.preventDefault(); open(); } });

  const CHIPS = [["Give me a hint", "hint", () => about.question || about.challenge], ["Explain step by step", "steps", () => about.question || about.challenge],
    ["Explain my code", "code", () => about.editor], ["What is my error?", "error", () => about.editor], ["Say it in simpler words", "simple", () => talk.length]];
  const IDEAS = ["Explain time and work with an example", "Ask me 3 aptitude questions, one at a time", "How do I introduce myself in an HR interview?", "What is recursion? Show a small Python example"];

  for (const spot of document.querySelectorAll("[data-genie]")) spot.append(genie());       // the drawings of the AI interview

  /* ---------- text with a little formatting. Everything is added as text, never as HTML ---------- */
  const inline = (text) => text.split(/(\*\*[^*\n]+\*\*|`[^`\n]+`|\[[^\]\n]+\]\(https?:\/\/[^\s)]+\))/).map((bit) => {
    if (/^\*\*.+\*\*$/.test(bit)) return el("strong", {}, bit.slice(2, -2));
    if (/^`.+`$/.test(bit)) return el("code", {}, bit.slice(1, -1));
    const link = bit.match(/^\[(.+)\]\((.+)\)$/);
    return link ? sourceLink(link[1], link[2]) : bit;
  });
  const cells = (line) => line.trim().replace(/^\||\|$/g, "").split("|").map((cell) => inline(cell.trim()));
  function blocks(text) {
    const out = [], lines = text.split("\n");
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i], item = line.match(/^\s*(?:[-*•]|(\d+)[.)])\s+(.*)/);
      if (item) {
        const tag = item[1] ? "ol" : "ul", last = out.at(-1);
        const row = el("li", {}, inline(item[2]));
        if (last?.tagName === tag.toUpperCase() && !last.closed) last.append(row);
        else out.push(el(tag, item[1] ? { start: Number(item[1]) } : {}, row));
      } else if (line.includes("|") && /^[\s|:-]+$/.test(lines[i + 1] || "") && lines[i + 1].includes("-")) {
        const rows = [];
        for (i += 2; i < lines.length && lines[i].includes("|"); i++) rows.push(cells(lines[i]));
        out.push(table(cells(lines[i - rows.length - 2]), rows));
        i--;
      } else if (/^#+ /.test(line)) out.push(el("h4", {}, inline(line.replace(/^#+ /, ""))));
      else if (/^\s*(---+|\*\*\*+)\s*$/.test(line)) out.push(el("hr"));
      else if (!line.trim()) { if (out.length && !/^(OL|UL)$/.test(out.at(-1).tagName)) out.at(-1).closed = true; }
      else if (/^\s{2,}/.test(line) && /^(OL|UL)$/.test(out.at(-1)?.tagName)) out.at(-1).lastElementChild.append(el("br"), ...inline(line.trim()));
      else if (out.at(-1)?.tagName === "P" && !out.at(-1).closed) out.at(-1).append(el("br"), ...inline(line));
      else out.push(el("p", {}, inline(line)));
    }
    return out;
  }
  function draw(node, text) {
    node.replaceChildren(...text.split(/^[ \t]*```/m).flatMap((part, i) => {
      if (i % 2 === 0) return blocks(part);
      const code = part.replace(/^[^\n]*\n?/, "").trimEnd();
      return [el("div", { className: "chat-code" }, el("pre", {}, el("code", {}, code)), copyButton(code, "Copy code"))];
    }));
  }
  const copyButton = (text, label = "Copy") => el("button", { type: "button", className: "quiet", onclick: async (event) => {
    const button = event.currentTarget;
    try { await navigator.clipboard.writeText(text); button.textContent = "Copied"; } catch { button.textContent = "Could not copy"; }
    setTimeout(() => { button.textContent = label; }, 1500);
  } }, label);

  /* ---------- the window ---------- */
  const say = (who, content = "") => {
    const node = el("div", { className: "bubble-" + who });
    if (who === "me") node.textContent = content; else draw(node, content);
    log.append(node);
    log.scrollTop = log.scrollHeight;
    return node;
  };
  function finish(node, text) {                            // Copy and Try again under an answer
    log.querySelectorAll(".again").forEach((button) => button.remove());
    node.after(el("div", { className: "chat-tools" }, copyButton(text), el("button", { type: "button", className: "quiet again", onclick: () => {
      if (busy) return;
      const { content, kind } = talk.at(-2);
      talk.splice(-2);
      redraw();
      ask(content, kind);
    } }, "Try again")));
    log.scrollTop = log.scrollHeight;
  }
  function redraw() {
    log.replaceChildren();
    talk.forEach(({ role, content }) => { const node = say(role === "user" ? "me" : "helper", content); if (role === "assistant") finish(node, content); });
    if (!talk.length) log.append(el("div", { className: "chat-empty" }, genie(), el("h3", {}, `Hi${name ? " " + name.split(" ")[0] : ""}, I'm Genie!`),
      el("p", {}, about.title ? "Ask me anything about this question." : "Ask me anything: aptitude, coding, interviews or any other topic."),
      about.title ? null : el("div", {}, IDEAS.map((idea) => el("button", { type: "button", onclick: () => ask(idea) }, idea)))));
  }
  function refresh() {
    topic.hidden = !about.title;
    topic.textContent = "About " + about.title;
    chips.replaceChildren(...CHIPS.filter(([, , fits]) => fits()).map(([label, kind]) => el("button", { type: "button", className: "chip", disabled: Boolean(busy), onclick: () => ask(label + ".", kind) }, label)));
    send.replaceChildren(busy ? "■" : "↑");
    send.setAttribute("aria-label", busy ? "Stop" : "Send");
    log.setAttribute("aria-busy", String(Boolean(busy)));   // a screen reader waits for the complete answer
  }
  function show(state, text) { panel.dataset.state = state; mood.textContent = text; }
  function save() {
    try { sessionStorage.setItem(KEY, JSON.stringify({ talk: talk.slice(-40), about: { question: about.question, challenge: about.challenge, title: about.title }, open: !panel.hidden, docked })); } catch { /* the chat still works, it is only not kept */ }
  }
  function clear() { busy?.abort(); talk = []; if (!onThisPage) about = {}; redraw(); refresh(); save(); }
  function place() {
    const side = docked && wide.matches && !panel.hidden;
    panel.classList.toggle("docked", side);
    document.body.classList.toggle("chatting", side);
    document.body.classList.toggle("chat-is-open", !panel.hidden);
    dock.textContent = side ? "⇤" : "⇥";
    dock.title = side ? "Make it float" : "Open at the side";
    dock.setAttribute("aria-label", dock.title);
    save();
  }
  function close() { panel.hidden = true; place(); launcher.focus(); }
  function open(focus = true) {
    panel.hidden = false;
    hello.hidden = true;
    place();
    refresh();
    log.scrollTop = log.scrollHeight;
    if (focus) input.focus({ preventScroll: true });
    api("/chat").then(({ ai, model, smart }) => { status.textContent = smart ? `Smart AI on the internet (${model}). Do not type private details. It can be wrong, so check important answers.` : ai ? `Free AI on this computer (${model}). It can be wrong, so check important answers.` : "Genie's AI is not running. Start the Ollama app. Until then you get saved steps, hints and code explanations."; })
      .catch(() => { status.textContent = ""; });
  }

  async function ask(text, kind = "") {
    text = text.trim();
    if (!text || busy) return;
    if (!talk.length) log.replaceChildren();
    input.value = "";
    talk.push({ role: "user", content: text, kind });
    say("me", text);
    const node = say("helper");
    node.append(el("span", { className: "typing", "aria-label": "Genie is thinking" }, el("i"), el("i"), el("i")));
    log.scrollTop = log.scrollHeight;
    const mine = busy = new AbortController();
    show("thinking", "Thinking…");
    const slow = setTimeout(() => { if (busy === mine) mood.textContent = "Waking up. The first answer takes longer…"; }, 6000);
    refresh();
    let answer = "", waiting = false;
    const paint = () => {
      waiting = false;
      if (!answer) return;
      const atEnd = log.scrollHeight - log.scrollTop - log.clientHeight < 80;
      draw(node, answer);
      if (atEnd) log.scrollTop = log.scrollHeight;
    };
    try {
      const response = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, signal: mine.signal,
        body: JSON.stringify({ messages: talk.slice(-16).map(({ role, content }) => ({ role, content })), question: about.question, challenge: about.challenge, kind, ...(about.editor?.() ?? {}) }) });
      if (!response.ok) throw new Error((await response.json().catch(() => ({}))).error || "Genie could not answer. Try again.");
      const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
      for (let part = await reader.read(); !part.done; part = await reader.read()) {
        if (!answer && part.value) { clearTimeout(slow); show("talking", "Answering…"); }
        answer += part.value;
        if (!waiting) { waiting = true; requestAnimationFrame(paint); }
      }
      answer ||= "I have no answer for that. Try to ask in another way.";
    } catch (error) {
      if (error.name !== "AbortError") { answer = ""; node.classList.add("bad-text"); node.textContent = error instanceof TypeError ? "The server is not running. Start it with: python app.py" : error.message; }
      else if (!answer) node.textContent = "(stopped)";
    }
    clearTimeout(slow);
    if (busy !== mine) return;                             // a new chat was started in the meantime
    busy = null;
    show("", "Your study genie");
    if (answer) { talk.push({ role: "assistant", content: answer.slice(0, 6000) }); draw(node, answer); finish(node, answer); } else talk.pop();
    refresh();
    save();
  }

  input.addEventListener("keydown", (event) => { if (event.key === "Enter" && !event.shiftKey && !event.isComposing) { event.preventDefault(); if (!busy) ask(input.value); } });
  panel.addEventListener("keydown", (event) => { if (event.key === "Escape") close(); });
  wide.addEventListener("change", place);
  document.getElementById("logout")?.addEventListener("click", () => sessionStorage.removeItem(KEY));

  // The genie leans to the mouse
  if (matchMedia("(hover: hover) and (prefers-reduced-motion: no-preference)").matches) {
    let next = null;
    addEventListener("pointermove", (event) => {
      if (!next) requestAnimationFrame(() => {
        for (const face of document.querySelectorAll(".chat-open .genie, .chat header .genie")) {
          const box = face.getBoundingClientRect();
          if (!box.width) continue;
          const x = next.clientX - box.left - box.width / 2, y = next.clientY - box.top - box.height / 2;
          face.style.setProperty("--lean", (x / Math.max(Math.hypot(x, y), 60) * 5).toFixed(1) + "deg");
        }
        next = null;
      });
      next = event;
    }, { passive: true });
  }

  // Bring back the chat from the last page
  let kept = null;
  try { kept = JSON.parse(sessionStorage.getItem(KEY)); } catch { /* nothing to bring back */ }
  if (kept) ({ talk, about, docked } = kept);
  redraw();
  refresh();
  if (kept?.open && innerWidth > 640) open(false);

  // A small bubble pops up beside Genie now and then. Never while you type, talk to Genie or look at another tab. Settings turn it off.
  const CALLS = ["Ask me!", "Stuck? Ask me!", "Need a hint? Ask me!", "Any doubt? Just ask me!", "I can explain it. Ask me!"];
  let calls = kept ? Math.floor(Math.random() * CALLS.length) : -1;
  function call() {
    const quiet = !panel.hidden || document.hidden || localStorage.getItem("greeting") === "off" || document.body.classList.contains("talking") || document.activeElement?.matches("input, textarea, select, [contenteditable]");
    if (!quiet) {
      hello.textContent = calls < 0 ? `Hi${name ? " " + name.split(" ")[0] : ""}! Ask me anything` : CALLS[calls % CALLS.length];
      calls++;
      hello.hidden = false;
      if (!kept) save();
      setTimeout(() => { hello.hidden = true; }, 7000);
    }
    setTimeout(call, 50000);
  }
  setTimeout(call, 2000);

  return (next = {}) => {
    const same = next.question === about.question && next.challenge === about.challenge;
    onThisPage = true;
    if (!same) { busy?.abort(); busy = null; talk = []; }
    about = next;
    if (!same) redraw();
    docked = true;                                         // at the side, so the question stays visible
    open();
    if (next.ask) ask(...next.ask);
  };
})();
