// The spoken interview. Genie HR asks aloud and replies like an interviewer. Genie Coach trains one question at a time, as often as you like.
// voice.js speaks and listens. With Gemini Live it is a real conversation: the microphone stays open, and both can interrupt. Used by interview.js.
const FILLERS = /\b(um+|uh+|hm+|er+|basically|actually|you know|i mean|kind of|sort of)\b/gi;
const EXAMPLE = /\d|for example|for instance|such as|project|when i |when we |once /i;
const wordsIn = (text) => text.trim() ? text.trim().split(/\s+/).length : 0;
// Short sentences that are meant for Genie and are no answer
const WISHES = { again: /\b(repeat|say (that|it) again|once more|pardon|come again|did not (hear|understand)|didn.t (hear|understand|get))\b/i, wait: /\b(one (moment|second|minute)|let me think|give me (a|some)|wait a)\b/i, skip: /\b(skip|next question|pass this|(don.t|do not) know( the answer| this)?\W*$)/i };
const PATIENCE = { easy: 1700, medium: 1000, strict: 850 };       // so many milliseconds of silence mean: the answer is complete
const UNFINISHED = /(\b(and|so|but|because|the|a|an|to|of|with|for|um+|uh+|like|basically|then|or|is|was|my)|,|…)\W*$/i;       // nobody ends an answer with these words
const NODS = /^\W*((ok(ay)?|mm+|hm+|uh[- ]?huh|mm-?hmm|right|yeah|alright|i see|um+|uh+|ah|oh)\W*)+$/i;                             // said while listening, and no answer
const oneOf = (list) => list[Math.floor(Math.random() * list.length)];

function talkRoom({ trainer, coached, level, handsFree, onEnd }) {
  const first = (document.body.dataset.name || "").split(" ")[0], isTechnical = run.title.startsWith("Technical");
  const who = trainer ? "Genie Coach" : isTechnical ? "Genie Technical HR" : "Genie HR";
  let place = Math.max(0, run.questions.findIndex((q) => !q.feedback)), follow = false, turn = 0, over = false, listening = false, helped = false, followUp = "", asking = "";       // asking: the question, while Genie speaks it

  /* ---------- the page ---------- */
  const genie = () => document.getElementById("genie").content.firstElementChild.cloneNode(true);
  const count = el("p", { className: "muted" }), mood = el("p", { className: "hr-mood", role: "status" }), line = el("p", { className: "hr-line", "aria-live": "polite" });
  const text = el("textarea", { rows: 3, maxLength: 4000, "aria-label": "Your answer", placeholder: "Your words appear here. You can also type." });
  const mic = el("button", { type: "button", className: "mic", onclick: () => { if (listening) return pause(phone ? "Paused. Genie does not hear you" : "Paused"); if (asking) line.textContent = asking; listen(); } });
  const send = el("button", { type: "button", onclick: () => { if (!phone) return sendAnswer(); hurry = true; phone.pause(); if (!held) { hurry = false; sendAnswer(); } } }, "I have finished");
  const again = el("button", { type: "button", className: "quiet", onclick: () => ask() }, "Say it again");
  const skip = el("button", { type: "button", className: "quiet", onclick: () => skipOne() }, "Skip");
  const retry = el("button", { type: "button", onclick: () => { fresh(); review.replaceChildren(); ask("Let's try it again."); } }, "Try again");
  const onward = el("button", { type: "button", className: "quiet", onclick: () => { review.replaceChildren(); skipOne(); } }, "Next question →");
  const review = el("div", { className: "review" }), problem = el("p", { className: "verdict bad", role: "alert", hidden: true });
  const waves = el("div", { className: "waves", "aria-hidden": "true" }, [.45, .75, 1, .6, .9, .5, .8, .4].map((part) => { const bar = el("i"); bar.style.setProperty("--part", part); return bar; }));
  const talkLog = el("div", { className: "talk-log" }), talkBox = el("details", { className: "sheet talk-history", hidden: true }, el("summary", {}, "What you both said"), talkLog);
  // With the coach: a whole answer that you can read aloud. The coloured parts are the facts of somebody else.
  const paragraph = el("p", { className: "example-text" }), hint = el("p", { className: "muted" }), examples = new Map();
  const hide = el("button", { type: "button", className: "quiet", onclick: () => { localStorage.setItem("genie-example", exampleOpen() ? "hidden" : "open"); showExample(); } });
  const sample = el("div", { className: "example" }, el("div", { className: "example-head" }, el("strong", {}, "Read this aloud"), hide), paragraph, hint);
  const exampleOpen = () => localStorage.getItem("genie-example") !== "hidden";
  const loadExample = (at) => { if (!examples.has(at)) examples.set(at, api(`/interviews/${run.id}/example/${at}`, {}).catch(() => { examples.delete(at); return null; })); return examples.get(at); };
  let shown = -1, exampleWords = [];                              // the example that you see now
  async function showExample() {
    const at = place, open = exampleOpen();
    hide.textContent = open ? "Hide it" : "Show it";
    hide.setAttribute("aria-expanded", open);
    paragraph.hidden = hint.hidden = !open;
    exampleWords = [];
    if (!open) return;
    paragraph.textContent = "Genie is writing an example for you…";
    hint.textContent = "";
    const found = await loadExample(at);
    if (at !== place || !exampleOpen()) return;
    if (!found) { paragraph.textContent = "The example did not load. Use the steps under “What to do”."; return; }
    paragraph.replaceChildren(...found.text.split(/(\[[^\]]+\])/).filter(Boolean).map((part) => part[0] === "[" ? el("mark", {}, part.slice(1, -1)) : part));
    hint.textContent = found.by !== "ai" ? "These are the points of a good answer. Say them in your own words." : found.text.includes("[") ? "First read it aloud. Then change the coloured parts to your own facts, and hide it when you know it." : "Read it aloud. Then hide it and say it in your own words.";
    exampleWords = paragraph.textContent.toLowerCase().match(/[a-z0-9']+/g) || [];
    if (at + 1 < run.questions.length) loadExample(at + 1);       // the next one is ready when you get there
  }
  // You are in the middle of the paragraph: a breath after a sentence is not the end
  function stillReading(said) {
    const words = said.toLowerCase().match(/[a-z0-9']+/g) || [];
    return exampleWords.length > 0 && words.length < exampleWords.length * .85 && words.filter((w) => exampleWords.includes(w)).length > words.length * .7;
  }
  const stage = el("section", { className: "sheet hr-stage" + (trainer ? " trainer" : "") },
    el("div", { className: "call" }, count, el("div", { className: "hr-face" }, genie()), el("strong", { className: "call-name" }, who), mood, waves),
    line, trainer ? sample : null, text, problem, el("div", { className: "talk-buttons" }, mic, send, again, skip, retry, onward), review);
  const now = el("p", { className: "coach-now", role: "status" }), steps = el("div"), meters = el("dl", { className: "coach-meters" }), notes = el("div", { className: "coach-notes" });
  const coach = el("aside", { className: "sheet coach", "aria-label": "Genie Coach" }, el("header", {}, genie(), el("div", {}, el("strong", {}, trainer ? "Live tips" : "Genie Coach"), el("span", { className: "muted" }, trainer ? "While you speak" : "Only you can see this"))), now, meters, steps, notes);
  box.replaceChildren(el("div", { className: "talk-room" + (coached ? "" : " alone") }, stage, coached ? coach : null), talkBox,
    el("div", { className: "actions" }, el("button", { type: "button", className: "quiet", onclick: async () => { leave(); await saving; onEnd(); } }, trainer ? "End the training" : "End the interview")));
  document.body.classList.add("talking");

  function state(name, words) {
    const busy = name === "talking" || name === "thinking";
    stage.dataset.state = name;
    mood.textContent = words;
    mic.textContent = listening ? "Pause" : name === "talking" && asking ? "Answer now" : "Speak";
    mic.disabled = busy && !(name === "talking" && asking);          // you may interrupt the question, like in real life
    send.disabled = again.disabled = skip.disabled = busy;
    mic.hidden = send.hidden = again.hidden = skip.hidden = name === "review";
    retry.hidden = onward.hidden = name !== "review";
    text.readOnly = listening || name === "review" || name === "thinking";
  }
  function trouble(words) { problem.textContent = words; problem.hidden = !words; }
  function note(mine, words) {
    if (!words) return;
    talkLog.append(el("p", { className: mine ? "bubble-me" : "bubble-helper" }, words));
    talkBox.hidden = false;
    talkLog.scrollTop = talkLog.scrollHeight;
  }

  /* ---------- Genie speaks ---------- */
  const mouth = makeMouth(trainer ? "coach" : isTechnical ? "technical" : "hr", (level) => { stage.style.setProperty("--mouth", level.toFixed(2)); stage.style.setProperty("--level", level.toFixed(2)); }, level === "strict" && !trainer ? "strict" : undefined);
  const ACKS = trainer ? ["Okay, let me think about that.", "Alright, give me a second."] : level === "strict" ? ["Okay.", "Right."] : ["Mm-hmm.", "Okay, right.", "Hmm, okay.", "I see."];
  mouth.connect();                                    // the call is set up while the page is drawn
  let thought = null;                                 // {words, turn}: the reply that Genie prepares while it is not yet sure that you have finished
  function forgetThought() { thought?.turn.drop(); thought = null; }
  let saving = null;                                  // the points of the last answer, still on their way
  async function say(words, mine, shown = words) {      // true if nothing else started in the meantime
    if (!words) return turn === mine;
    line.textContent = shown;
    note(false, words);
    return mouth.speak(words, () => turn === mine);
  }
  async function ask(before = "", spoken = "", instead = "") {          // spoken: the question in Genie's own words. instead: what Gemini Live should do
    const mine = ++turn, q = run.questions[place], question = spoken || (follow ? followUp : q.question), tip = trainer ? `Here's my tip. ${q.coach.slice(0, 2).join(" ")}` : "", words = `${before} ${question}`.trim();
    stopEars();
    mouth.stop();
    trouble("");
    helped = false;
    asking = question;
    count.textContent = where();
    dropHeld();
    calming = reviewing = false;
    reply = null;
    cut = "";
    unasked = false;
    state("talking", mine === 1 ? "is joining the call" : "is speaking");
    showSteps(q);
    if (trainer && shown !== place) { shown = place; showExample(); }
    const order = instead || `${before ? `Say this in your own words: "${before}" Then ask` : "Ask"} this question, with the same meaning: "${question}"${tip ? ` Then give this tip in your own words: "${tip}"` : ""}`;
    const said = await live(order, mine);
    if (turn !== mine) return;
    if (said === null) { if (!await say(`${words} ${tip}`.trim(), mine, words)) return; line.textContent = question; }
    else if (trainer) line.textContent = question;
    if (follow && said) followUp = questionIn(said);
    listen();
  }
  // Gemini Live speaks in its own words, and they appear while it speaks. null: it does not work, so the old way is needed.
  const message = (order, answer = "") => `${answer ? `CANDIDATE: ${answer}\n` : ""}NOW: ${order}`;
  async function live(order, mine, answer = "", ready = null) {
    if (!ready && !await mouth.connect() || turn !== mine) return null;
    if (stage.dataset.state !== "talking" && !answer) state("talking", "is speaking");
    const onWords = (words) => { if (turn !== mine) return; if (stage.dataset.state !== "talking") state("talking", "is speaking"); mood.textContent = "is speaking"; line.textContent = words; };
    const said = await (ready ? ready.go(onWords) : mouth.tell(message(order, answer), onWords));
    if (said) note(false, said);
    return said;
  }

  /* ---------- the student speaks ---------- */
  const events = {
    onText: (words) => { if (thought && wordsIn(words) > thought.words) forgetThought(); text.value = words.slice(0, 4000); text.scrollTop = text.scrollHeight; },
    onLevel: (level) => stage.style.setProperty("--level", level.toFixed(2)),
    onError: (words) => { listening = false; ears.stop(); state("waiting", "is waiting for your answer"); trouble(words); },
    address: () => `/api/voice/listen/${run.id}/${place}`,
  };
  let ears = usesOwnEars() ? ownEars(events) : browserEars(events);

  /* ---------- a real conversation: your voice goes straight to Genie, and both can interrupt ---------- */
  let phone = null, held = null, hurry = false, reply = null, cut = "", unasked = false, calming = false, reviewing = false;       // reviewing: the coach has said what to change
  // held: the turn that Genie has prepared since your last pause, {turn, order, said, at}. reply: the answer that Genie reacts to now.
  // cut: what Genie was saying when you interrupted. unasked: its question did not come yet.
  const hangUp = () => { phone?.close(); if (ears === phone) ears = usesOwnEars() ? ownEars(events) : browserEars(events); phone = held = null; };
  if (ownVoice.live && (localStorage.getItem("genie-ears") || "auto") === "auto" && navigator.mediaDevices) {
    const other = ears, mine = phone = ears = phoneEars({ line: () => mouth.line(), isTalking: () => stage.dataset.state === "talking", onBegin: youSpeak, onSilence: youPause, onLevel: events.onLevel });
    mouth.connect().then((live) => {
      if (!live) throw new Error("");
      mouth.line().onHeard((words) => {
        if (held) held.said = `${held.said} ${words}`.trim();
        else if (!listening) return;                  // without held, you are already speaking again, and these are your words from before the breath
        if (!reviewing) text.value = `${text.value.trim()} ${words}`.trim().slice(0, 4000);
      });
      return phone.open();
    }).then(() => { if (phone === mine && !document.hidden) phone.start(); }).catch((error) => { if (over || phone !== mine) return; phone = held = null; ears = other; if (listening) ears.start(text.value.trim()); if (error.message) toast(error.message); });
  }
  const wasAsked = (words) => { const asked = follow ? "" : run.questions[place].question, need = asked.toLowerCase().match(/[a-z]{4,}/g) || []; return words.includes("?") || need.length > 0 && need.filter((w) => words.toLowerCase().includes(w)).length >= need.length * .6; };

  function youSpeak() {                               // false: not now
    const mode = stage.dataset.state;
    if (held) { held.turn?.drop(); held = null; }      // you go on, so it is still the same answer
    if (mode === "listening" || reviewing) return true;
    if (trainer && mode === "talking" && !asking) { turn++; mouth.stop(); toReview(); return true; }
    if (mode !== "talking" && !(mode === "thinking" && reply)) return false;
    turn++;
    if (reply && Date.now() - reply.began < 1400) {    // Genie was too quick: take the turn back
      reply.undone = true;
      ({ place, follow } = reply.was);
      text.value = reply.answer;
      ears.spoken = reply.spoken;
      clockTime = reply.clockTime;
      cut = "";
    } else if (!calming) {
      const words = line.textContent;
      unasked = !wasAsked(words);
      if (follow) followUp = unasked ? "" : words;
      cut = unasked ? words : "";
      count.textContent = where();
      showSteps(run.questions[place]);
      fresh();
    }
    reply = null;
    calming = false;
    asking = "";
    listening = true;
    state("listening", "is listening");
    return true;
  }
  function youPause() {
    const before = text.value.trim(), order = reviewing ? "Say only: “Okay.”" : phoneOrder(), turn = mouth.line()?.finish(order);
    if (turn) held = { turn, order, said: "", before, at: Date.now() };
    else if (listening) comfort("Sorry, the line was bad for a moment. Could you say that again?");
  }
  function phoneOrder() {
    if (trainer) return "Say only one or two words that show that you think about it, like “Okay, let me think.” Give no opinion and ask nothing.";
    const start = cut ? `You were interrupted while you were saying: "${cut.slice(-300)}" ` : "";
    return start + (unasked ? `You had not asked your question yet. React in a few words to what they said, and then ask ${follow ? "the short question that you wanted to ask" : `this question in your own words: "${run.questions[place].question}"`}` : orderFor());
  }
  // Ten times a second: has the candidate finished, or was that only a pause, a cough or an “okay”?
  function converse() {
    const silent = Date.now() - phone.lastVoice;
    if (!held) { if (listening && !phone.speaking && !text.value && silent > 11000 && !helped) { helped = true; comfort(level === "strict" ? "I'm waiting for your answer." : "Take your time. Just start with the first thing that comes to mind."); } return; }
    const { said, before } = held, all = text.value.trim(), words = wordsIn(all);
    if (reviewing) {
      if (stage.dataset.state !== "review") return;      // the points are still being counted
      if (!said && Date.now() - held.at < 1300) return;
      dropHeld();
      if (/\b(again|retry|repeat|one more|once more)\b/i.test(said)) retry.click(); else if (/\b(next|go on|move on|continue|skip)\b/i.test(said)) onward.click();
      return;
    }
    if (!said) {                                      // no words: it was only a noise
      if (Date.now() - held.at < 1300) return;
      dropHeld();
      if (cut) return carryOn("That was only a noise.");
      if (before) held = { turn: mouth.think(message(phoneOrder(), before)), order: phoneOrder(), said: before, before: "", at: Date.now() };
      return;
    }
    if (!before) {
      if (NODS.test(said) && !hurry) { dropHeld(); text.value = ""; if (cut) carryOn(`The candidate only said “${said}”, to show that they listen.`); return; }
      const wish = words < 13 && Object.keys(WISHES).find((name) => WISHES[name].test(said));
      if (wish) { dropHeld(); cut = ""; unasked = false; return grant(wish); }
      if (/\?\s*$/.test(said) && words < 23 && run.questions[place].style !== "closing") { dropHeld(); note(true, said); return carryOn(`The candidate asks you: "${said}" Answer in one short sentence, but do not give the solution.`); }
    }
    const limit = hurry ? 0 : !handsFree ? Infinity : PATIENCE[level] - 100 + (words < 6 ? 700 : words < 15 ? 150 : 0) + (UNFINISHED.test(all) || stillReading(all) ? 2500 : 0);
    if (silent > limit) accept();
    else mood.textContent = handsFree && silent > limit - 500 ? "will answer now. Go on if you want to say more" : "is listening";
  }
  function dropHeld() { held?.turn?.drop(); held = null; hurry = false; }
  // The interruption was no answer: Genie says the rest
  async function carryOn(why) {
    const mine = ++turn, question = follow ? followUp : run.questions[place].question, open = unasked;
    fresh();
    listening = false;
    state("talking", "is speaking");
    const said = await live(`${why} ${open && cut ? `Say the part that nobody heard in new, short words, and` : "Then"} ask ${question ? `your question again in short: "${question}"` : "the short question that you wanted to ask"}`, mine);
    if (turn !== mine) return;
    if (said === null) return ask();
    cut = "";
    unasked = false;
    if (follow) followUp = questionIn(said);
    listen();
  }
  // Now Genie answers. The interview moves on at once, because you may interrupt.
  async function accept() {
    const { turn: ready, order } = held, answer = text.value.trim(), id = run.id;
    held = null;
    hurry = false;
    if (trainer) return sendAnswer(ready);
    const mine = ++turn, log = talkLog.children.length, last = place + 1 >= run.questions.length && follow && !unasked, aside = unasked, now = reply = { was: { place, follow }, answer, spoken: ears.spoken, clockTime, began: Date.now(), undone: false };
    listening = false;
    state("thinking", "is about to answer");
    note(true, answer);
    if (!aside && !last) { if (follow) place++; follow = !follow; followUp = ""; }
    if (last) phone.mute();                           // Genie says goodbye
    cut = "";
    unasked = false;
    let said = await live(order, mine, answer, ready);
    if (said === null && turn === mine) said = await live(order, mine, answer);
    if (now.undone) { while (talkLog.children.length > log) talkLog.lastChild.remove(); return; }
    if (said === null && turn === mine) { ({ place, follow } = now.was); reply = null; text.value = answer; return sendAnswer(); }          // Gemini Live is gone: the other way
    if (!aside) save(id, now.was, answer, said || "", Math.min(3600, Math.round(now.spoken / 1000)));
    if (turn !== mine) return;                        // you interrupted, and youSpeak() has done the rest
    reply = null;
    fresh();
    if (last) return finishTalk();
    if (follow) followUp = questionIn(said);
    count.textContent = where();
    showSteps(run.questions[place]);
    helped = false;
    listen();
  }
  const questionIn = (said) => (said.match(/[^.!?]+[.!?]*/g) || []).filter((s) => s.includes("?")).join(" ").trim() || said;
  const where = () => `${run.title}: question ${place + 1} of ${run.questions.length}${follow ? ", second question" : ""}`;
  function save(id, was, answer, reply, seconds) {
    const body = { ...was, answer, reply, speech: { seconds, fillers: (answer.match(FILLERS) || []).length } };
    saving = Promise.resolve(saving).then(() => api(`/interviews/${id}/answer`, body)).then((data) => { run = data; const q = data.questions[was.place]; showNotes(was.follow ? q.more.feedback : q.feedback); }).catch((error) => toast(error.message));
  }
  async function toReview() { reviewing = true; state("thinking", "is counting your points"); await saving; if (over) return; line.textContent = run.questions[place].question; state("review", "Say “again” to try it again, or “next” to go on"); }

  function listen() {
    calming = false;
    if (phone && document.hidden) return pause("Paused, because you left this page");
    if (phone && !mouth.line() && !ownVoice.live) hangUp();
    turn++;
    asking = "";
    mouth.stop();
    trouble("");
    listening = true;
    state("listening", "is listening. Speak now");
    ears.start(text.value.trim());
  }
  function stopEars() { forgetThought(); asking = ""; listening = false; ears.stop(); }
  function pause(words) { phone?.mute(); dropHeld(); forgetThought(); listening = false; ears.stop(true); state("waiting", words); }

  // Like a real person: Genie notices the end of your answer, and waits longer after "and", "because" or a comma.
  function notice() {
    if (phone) return converse();
    if (!listening || !handsFree || ears.waiting) return;
    const said = text.value.trim(), words = wordsIn(said), silent = Date.now() - ears.lastVoice;
    const wish = words && words < 13 && silent > 900 && Object.keys(WISHES).find((name) => WISHES[name].test(said));
    if (wish) return grant(wish);
    if (words >= 6) {
      const limit = PATIENCE[level] + (words < 15 ? 500 : 0) + (UNFINISHED.test(said) || stillReading(said) ? 2500 : 0);
      if (!thought && !trainer && silent > 400) { const turn = mouth.think(message(orderFor(), said)); thought = turn && { words, turn }; }
      if (silent > limit) sendAnswer();
      else mood.textContent = silent > limit - 700 ? "will answer now. Go on if you want to say more" : "is listening";
    } else if (silent > 11000 && !helped) {
      helped = true;
      comfort(level === "strict" ? "I'm waiting for your answer." : oneOf(["Take your time. Just start with the first thing that comes to mind.", "No rush. Whenever you're ready."]));
    }
  }
  async function comfort(words) {
    const mine = ++turn, question = line.textContent;
    calming = true;                                   // if you start to speak now, it is the answer to the question before
    stopEars();
    state("talking", "is speaking");
    if (await live(`Say this in your own words, and nothing else: "${words}"`, mine) !== null ? turn === mine : await say(words, mine)) { line.textContent = question; listen(); }
    else line.textContent = question;
  }
  function grant(wish) {
    note(true, text.value);
    fresh();
    if (wish === "again") { const q = follow ? followUp : run.questions[place].question; return ask(oneOf(["Of course.", "Sure, no problem."]), "", `The candidate did not hear or understand the question. Say “sure” or something like it, and then ask the whole question again from its beginning, in simpler words${q ? `: "${q}"` : ". It is the question that you wanted to ask in your last turn"}. Say nothing else.`); }
    if (wish === "wait") return comfort("Sure, take your time.");
    skipOne(level === "strict" ? "All right. Let's move on." : oneOf(["That's okay, nobody knows everything. Let's try another one.", "No problem, it happens. Let's move on."]));
  }

  async function sendAnswer(ready = null) {           // ready: the short word that the coach says at once
    const mine = ++turn;
    state("thinking", "is thinking about your answer");
    trouble("");
    listening = false;
    await ears.stop(true);                              // the last words are still being read
    if (turn !== mine) return;
    const answer = text.value.trim(), seconds = Math.min(3600, Math.round(ears.spoken / 1000));
    if (!answer) { state("waiting", "is waiting for your answer"); return trouble("I did not hear anything yet. Press Speak and answer the question, or type your answer."); }
    note(true, answer);
    if (!trainer && await mouth.connect() && turn === mine) {
      const done = await replyLive(answer, seconds, mine);
      if (done || turn !== mine) return;
    }
    const sound = ready ? live("", mine, answer, ready) : mouth.speak(oneOf(ACKS), () => turn === mine), was = { place, follow }, body = { place, answer, follow, speech: { seconds, fillers: (answer.match(FILLERS) || []).length } };       // people react at once, and think then
    try {
      await saving;
      if (trainer) {
        const job = liveAnswer(run.id, body), at = place;
        saving = job.done.then((data) => { run = data; }).catch(() => {});
        const points = await job.points;               // long before the better version of the answer is written
        await sound;
        if (turn === mine) teach(run.questions[at], points, mine, job.done);
        return;
      }
      let heard = false;
      const job = liveAnswer(run.id, body);
      saving = job.done.then((data) => { run = data; const q = data.questions[was.place]; showNotes(was.follow ? q.more.feedback : q.feedback); }).catch((error) => { if (heard) toast(error.message); });
      const first = await job.first;
      heard = true;
      await sound;
      if (turn !== mine) return;
      fresh();
      if (!follow && first.next) { follow = true; followUp = first.next; return ask(first.say); }
      skipOne(first.say, follow ? first.next : "");
    } catch (error) {
      saving = null;
      if (turn !== mine) return;
      state("waiting", "is waiting for your answer");
      trouble(error.message + " Your words are still here. Press “I have finished” again.");
    }
  }
  function orderFor() {
    const q = run.questions[place], last = place + 1 >= run.questions.length;
    return !follow ? q.style === "closing" ? "The candidate asks you something about the job. Answer honestly in one or two short sentences, as an interviewer in general. You have no facts about salary, dates or this company, so say that the HR team will tell them. Then ask if there is anything else."
      : `React in a few words, then ask one short question about this answer. If it was vague, ask for the missing detail or number.${q.style === "technical" ? " If a fact was wrong, do not agree: ask a question that lets them notice it, without giving the solution." : " Ask what they did themselves, or how it ended."}`
      : last ? "React in a few words. Then say that this was your last question, that you enjoyed the talk, and say goodbye. Ask nothing."
      : `React in a few words. Then move on to this question, asked in your own words with the same meaning: "${run.questions[place + 1].question}"`;
  }
  // One step: Gemini Live hears the answer, reacts and asks the next question. The points are counted at the same time.
  async function replyLive(answer, seconds, mine) {
    const was = { place, follow }, last = place + 1 >= run.questions.length, id = run.id, ready = thought?.turn;
    thought = null;
    const said = await live(orderFor(), mine, answer, ready);
    if (said === null) return false;
    save(id, was, answer, said, seconds);
    if (turn !== mine) return true;
    fresh();
    if (was.follow && last) { await finishTalk(); return true; }
    if (was.follow) place++;
    follow = !was.follow;
    followUp = questionIn(said);
    count.textContent = where();
    showSteps(run.questions[place]);
    helped = false;
    listen();
    return true;
  }
  async function finishTalk() { state("thinking", "is counting your points"); await saving; leave(); onEnd(); }

  // The coach says what to change and waits: again, or the next question
  const tries = {};                                   // place -> the points of the last try
  async function teach(q, feedback, mine, whole) {
    const before = tries[place], step = before === undefined ? "" : feedback.score > before ? `That was better than before: ${before} points, and now ${feedback.score}. ` : feedback.score < before ? "The try before was a little better. " : "The same points as before. ";
    tries[place] = feedback.score;
    state("talking", "is speaking");
    const box = (f) => { if (turn === mine || place === at && ["thinking", "review"].includes(stage.dataset.state)) review.replaceChildren(feedbackBox({ ...q, feedback: f })); }, at = place;
    box(feedback);
    whole.then((data) => box(data.questions[at].feedback)).catch(() => {});
    const tell = `${step}${feedback.score >= 8 ? "Very good!" : feedback.score >= 5 ? "Not bad." : "We can do better."} That's ${feedback.score} out of 10. ${feedback.good[0] || ""} ${feedback.better[0] ? "Now change this. " + feedback.better[0] : ""}`;
    const done = await live(`Tell the candidate this in your own words, warm and honest, and keep the points: "${tell}"`, mine) !== null ? turn === mine : await say(tell, mine);
    if (done) { await saving; if (turn !== mine) return; reviewing = true; line.textContent = q.question; state("review", phone ? "Say “again” to try it again, or “next” to go on" : feedback.score >= 8 ? "Go on to the next question" : "Try it again, or go on"); }
  }
  function fresh() { text.value = ""; ears.spoken = 0; clockTime = 0; }
  function skipOne(before = "", spoken = "") {          // to the next question, or to the end
    if (place + 1 >= run.questions.length) return goodbye(before);
    place++;
    follow = false;
    fresh();
    ask(before || oneOf(["Alright, next one.", "Okay, let's move on.", "So,"]), spoken);
  }
  async function goodbye(before = "") {
    const mine = ++turn;
    phone?.mute();
    stopEars();
    mouth.stop();
    state("talking", "is speaking");
    const name = first ? ", " + first : "", bye = `${before} ${trainer ? `And that was the last one for today. Well done${name}!` : `Alright, that's all from my side. It was really nice talking to you${name}.`} Let's look at how it went.`.trim();
    if (await live(`Say this in your own words, and nothing else: "${bye}"`, mine) !== null ? turn === mine : await say(bye, mine)) await finishTalk();
  }
  function leave() {
    over = true;
    turn++;
    stopEars();
    hangUp();
    mouth.close();
    clearInterval(clock);
    document.body.classList.remove("talking");
  }
  addEventListener("pagehide", () => { if (!over) leave(); });
  document.addEventListener("visibilitychange", () => { if (document.hidden && listening) pause("Paused, because you left this page"); else if (document.hidden) phone?.mute(); });       // never listens in the background

  /* ---------- Genie Coach ---------- */
  let tipSince = 0, clockTime = 0, lastTick = performance.now();       // clockTime: runs evenly from your first word until you have finished
  function showSteps(q) {
    steps.replaceChildren(el("h3", {}, "What to do"), list(follow ? ["This question is about your last answer.", "Answer it directly in your first sentence.", "Add one detail that you have not said yet."] : q.coach, "ol"));
  }
  function showNotes(f) {
    notes.replaceChildren(el("h3", {}, `Your last answer: ${f.score} of 10`), list([f.good[0] && "Good: " + f.good[0], f.better[0] && "Change this: " + f.better[0]].filter(Boolean)));
  }
  function tip() {
    const said = text.value, words = wordsIn(said), seconds = ears.spoken / 1000, speed = seconds >= 12 ? words / seconds * 60 : 0, silent = (Date.now() - ears.lastVoice) / 1000;
    const bad = (said.match(FILLERS) || []).map((w) => w.toLowerCase()), most = bad.sort((a, b) => bad.filter((w) => w === a).length - bad.filter((w) => w === b).length).at(-1);
    meters.replaceChildren(...[["Time", `${Math.floor(clockTime / 60000)}:${String(Math.floor(clockTime / 1000) % 60).padStart(2, "0")}`], ["Words a minute", speed ? Math.round(speed) : "–"], ["Filler words", bad.length]].map(([name, value]) => el("div", {}, el("dt", {}, name), el("dd", {}, value))));
    const mode = stage.dataset.state;
    if (mode === "talking") return "Listen to Genie. Look at the screen and sit straight.";
    if (mode === "thinking") return "Well done. Take a breath.";
    if (mode === "review") return "Read what to change. Then say the answer again, better than before.";
    if (mode === "waiting") return words ? "Press Speak to go on, or “I have finished” to send your answer." : "Press Speak when you are ready.";
    if (!words) return silent < 7 ? "Think for a moment, then start with one short, clear sentence." : "No hurry. Start with the first point of the list below.";
    if (seconds > 100) return "This is long enough. Say one last sentence and press “I have finished”.";
    if (silent > 3 && !handsFree) return words < 40 ? "Go on. Tell more, or give an example." : "Have you said everything? Then press “I have finished”.";
    if (speed > 175) return "You speak fast. Slow down and pause after each sentence.";
    if (bad.length > 2) return `You often say “${most}”. Take a short, silent pause instead.`;
    if (words > 50 && !EXAMPLE.test(said)) return "Now add a real example, if possible with a number.";
    if (speed && speed < 85) return "Speak a little faster, and with a clear voice.";
    return words < 50 ? "Good start. Go on." : "Very good. Finish with the result, or with what you learned.";
  }
  const clock = setInterval(() => {
    const tick = performance.now();
    if (listening && (text.value.trim() || phone?.speaking)) clockTime += tick - lastTick;
    lastTick = tick;
    notice();
    if (!coached || over) return;
    const words = tip();
    if (words !== now.textContent && (Date.now() - tipSince > 3500 || stage.dataset.state !== "listening")) { now.textContent = words; tipSince = Date.now(); }       // a tip stays long enough to be read
  }, 100);

  const hour = new Date().getHours(), hello = `Good ${hour < 12 ? "morning" : hour < 17 ? "afternoon" : "evening"}${first ? ", " + first : ""}.`;
  ask(trainer ? `${hello} I'm Genie, your coach. Here's the first question.`
    : level === "strict" ? `${hello} Let's get straight into it.`
      : `${hello} I'm Genie, I'll be ${isTechnical ? "doing your technical round" : "interviewing you"} today.`);
}

// Sends the answer. first: what Genie says, long before the points are ready. done: the interview with the points.
function liveAnswer(id, body) {
  const reply = fetch(`/api/interviews/${id}/answer`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...body, live: true }) });
  let tell, count, first = new Promise((ok, bad) => { tell = { ok, bad }; }), points = new Promise((ok, bad) => { count = { ok, bad }; });
  first.catch(() => {});
  points.catch(() => {});
  const done = (async () => {
    const response = await reply;
    if (!response.ok) throw new Error((await response.json().catch(() => ({}))).error || "Genie could not answer.");
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let text = "", last = null;
    for (let part = await reader.read(); !part.done; part = await reader.read()) {
      text += part.value;
      for (let end = text.indexOf("\n"); end >= 0; end = text.indexOf("\n")) { last = JSON.parse(text.slice(0, end)); text = text.slice(end + 1); if (last.points) count.ok(last.points); else if (last.say) tell.ok(last); }
    }
    if (!last?.questions) throw new Error("The connection stopped.");
    const q = last.questions[body.place], feedback = body.follow ? q.more.feedback : q.feedback;
    count.ok(feedback);
    tell.ok({ say: feedback.say, next: body.follow ? feedback.bridge : feedback.next });      // no AI: the fixed rules answered
    return last;
  })();
  done.catch((error) => { tell.bad(error); count.bad(error); });
  return { first, points, done };
}

// The advice at the end, from all spoken answers
function coachReport() {
  const answers = run.questions.flatMap((q) => [q, q.more]).filter((a) => a?.feedback), voice = answers.filter((a) => a.speech?.seconds >= 5);
  if (!voice.length) return null;
  const sum = (get) => voice.reduce((total, a) => total + get(a), 0), seconds = sum((a) => a.speech.seconds), speed = Math.round(sum((a) => wordsIn(a.answer)) / seconds * 60), fillers = sum((a) => a.speech.fillers), long = seconds / voice.length;
  const weakest = [...answers].sort((a, b) => a.feedback.score - b.feedback.score)[0];
  return el("section", { className: "sheet" }, el("h2", {}, "What Genie Coach says"), list([
    speed > 175 ? `You speak fast: about ${speed} words a minute. Aim for 110 to 160 and pause after each sentence.` : speed < 85 ? `You speak slowly: about ${speed} words a minute. Aim for 110 to 160.` : `Your speed is good: about ${speed} words a minute.`,
    fillers > voice.length ? `You used ${fillers} filler words, such as “basically” or “actually”. Take a silent pause instead.` : "You used very few filler words. Well done.",
    long < 25 ? `Your answers are short: about ${Math.round(long)} seconds. Aim for 45 to 90 seconds and add an example.` : long > 100 ? `Your answers are long: about ${Math.round(long)} seconds. Stop after 90 seconds.` : `The length is good: about ${Math.round(long)} seconds for each answer.`,
    `Practice this one first: “${weakest.question}”${weakest.feedback.better[0] ? " " + weakest.feedback.better[0] : ""}`]));
}
