// The study chat on the right side. openHelper({question, challenge, editor, title, ask}) opens it for one question.
const openHelper = (() => {
  let about = {}, talk = [], busy = null;
  const say = (who, ...content) => { const node = el("div", { className: "bubble-" + who }, ...content); log.append(node); log.scrollTop = log.scrollHeight; return node; };
  const log = el("div", { className: "chat-log", role: "log", "aria-live": "polite" });
  const topic = el("p", { className: "chat-topic" });
  const input = el("textarea", { rows: 1, maxLength: 2000, placeholder: "Ask anything about this…", "aria-label": "Your message" });
  const send = el("button", { type: "submit" }, "Send");
  const chips = el("div", { className: "chat-chips" });
  const status = el("p", { className: "muted chat-status" });
  const panel = el("aside", { id: "chat", className: "chat", hidden: true, "aria-label": "Study helper" },
    el("header", {}, el("strong", {}, "Study helper"), el("button", { type: "button", className: "quiet", onclick: clear }, "New chat"), el("button", { type: "button", className: "quiet", "aria-label": "Close the study helper", onclick: close }, "✕")),
    topic, log, chips, el("form", { onsubmit: (event) => { event.preventDefault(); if (busy) busy.abort(); else ask(input.value); } }, input, send), status);
  const launcher = el("button", { type: "button", className: "chat-open", onclick: () => open() }, "Ask the helper");
  document.body.append(panel, launcher);

  const CHIPS = [["Give me a hint", "hint", () => about.question || about.challenge], ["Explain step by step", "steps", () => about.question || about.challenge],
    ["Explain my code", "code", () => about.editor], ["What is my error?", "error", () => about.editor], ["Say it in simpler words", "simple", () => talk.length]];

  // Only these three things get a look of their own: code blocks, `code` and **bold**. Everything else stays plain text.
  function draw(node, text) {
    node.replaceChildren(...text.split(/```[\w+]*\n?/).flatMap((part, i) => (i % 2 ? [el("pre", {}, el("code", {}, part.trimEnd()))]
      : part.split(/(\*\*[^*\n]+\*\*|`[^`\n]+`)/).map((bit) => (/^\*\*.+\*\*$/.test(bit) ? el("strong", {}, bit.slice(2, -2)) : /^`.+`$/.test(bit) ? el("code", {}, bit.slice(1, -1)) : bit.replace(/^#+ /gm, ""))))));
  }
  function refresh() {
    topic.textContent = about.title ? "About " + about.title : "Open a question and press “Explain”, or ask about any topic.";
    chips.replaceChildren(...CHIPS.filter(([, , fits]) => fits()).map(([label, kind]) => el("button", { type: "button", className: "chip", disabled: Boolean(busy), onclick: () => ask(label + ".", kind) }, label)));
    send.textContent = busy ? "Stop" : "Send";
  }
  function clear() { busy?.abort(); talk = []; log.replaceChildren(); refresh(); }
  function close() { panel.hidden = true; document.body.classList.remove("chatting"); launcher.focus(); }
  function open() {
    panel.hidden = false;
    document.body.classList.add("chatting");
    refresh();
    input.focus({ preventScroll: true });
    api("/chat").then(({ ai, model }) => { status.textContent = ai ? `Free AI on this computer (${model}). It is small and can be wrong, so check important answers.` : "The free AI is not running. You get saved steps, hints and simple code explanations."; })
      .catch(() => { status.textContent = ""; });
  }
  async function ask(text, kind = "") {
    text = text.trim();
    if (!text || busy) return;
    input.value = "";
    talk.push({ role: "user", content: text });
    say("me", text);
    const node = say("helper", "…");
    const mine = busy = new AbortController();
    refresh();
    let answer = "";
    try {
      const response = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, signal: mine.signal,
        body: JSON.stringify({ messages: talk.slice(-12), question: about.question, challenge: about.challenge, kind, ...(about.editor?.() ?? {}) }) });
      if (!response.ok) throw new Error((await response.json().catch(() => ({}))).error || "The helper could not answer. Try again.");
      const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
      for (let part = await reader.read(); !part.done; part = await reader.read()) {
        const atEnd = log.scrollHeight - log.scrollTop - log.clientHeight < 60;
        draw(node, answer += part.value);
        if (atEnd) log.scrollTop = log.scrollHeight;
      }
      if (!answer) draw(node, answer = "I have no answer for that. Try to ask in another way.");
    } catch (error) {
      if (error.name !== "AbortError") { node.classList.add("bad-text"); node.textContent = error instanceof TypeError ? "The server is not running. Start it with: python app.py" : error.message; }
      else if (!answer) node.textContent = "(stopped)";
    }
    if (busy === mine) {
      if (answer) talk.push({ role: "assistant", content: answer.slice(0, 3000) }); else talk.pop();
      busy = null;
    }
    refresh();
  }
  input.addEventListener("keydown", (event) => { if (event.key === "Enter" && !event.shiftKey && !event.isComposing) { event.preventDefault(); if (!busy) ask(input.value); } });
  panel.addEventListener("keydown", (event) => { if (event.key === "Escape") close(); });

  return (next = {}) => {
    const same = next.question === about.question && next.challenge === about.challenge;
    if (!same) clear();
    about = next;
    open();
    if (next.ask) ask(...next.ask);
  };
})();
