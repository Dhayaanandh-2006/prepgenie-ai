// Genie's mouth and ears. Both have two ways: the voice AI on this computer (ai/voice.py), or the browser.
// "auto" takes the best one that is quick enough: a slow laptop on battery must not make long pauses.
const Listener = window.SpeechRecognition || window.webkitSpeechRecognition;
const NAMES = { heart: "Warm, woman", michael: "Calm, man", emma: "British, woman", george: "British, man", alpha: "Indian, woman", omega: "Indian, man" };
const OWN_FOR = { hr: "heart", technical: "michael", coach: "emma" };
let ownVoice = { ready: false, speaks: false, hears: false, live: false, live_voices: {} };
const LIVE_FOR = { hr: "clear", technical: "calm", coach: "bright" };       // Gemini Live (ai/live_voice.py): the most natural and the quickest one
const askOwnVoice = async () => { try { ownVoice = await api("/voice/status"); localStorage.setItem("genie-live", ownVoice.live ? JSON.stringify(ownVoice.live_voices) : ""); } catch { /* the browser speaks */ } return ownVoice; };

/* ---------- the voices ---------- */
const isNatural = (v) => /natural|neural/i.test(v.name), langOf = (v) => v.lang.replace("_", "-");
function browserVoices() {                            // the most natural ones first, and Indian English before the others
  const rank = (v) => (isNatural(v) ? 0 : /google/i.test(v.name) ? 10 : 20) + (langOf(v) === "en-IN" ? 0 : langOf(v) === "en-GB" ? 1 : langOf(v) === "en-US" ? 2 : 3);
  return (window.speechSynthesis?.getVoices() || []).filter((v) => v.lang.startsWith("en")).sort((a, b) => rank(a) - rank(b));
}
function voiceChoices() {                             // [[value, name]] for the list in the settings
  const web = browserVoices().map((v) => ["web:" + v.voiceURI, v.name.replace(/^Microsoft /, "").replace(/ Online \(Natural\)/, " (natural)").replace(/ - English \((.*)\)/, ", $1")]);
  return [["auto", "Automatic (the most natural one)"], ...(ownVoice.live ? Object.entries(ownVoice.live_voices).map(([key, name]) => ["live:" + key, name]) : []), ...(ownVoice.speaks && !ownVoice.live ? Object.entries(NAMES).map(([key, name]) => ["own:" + key, `${name} (this computer)`]) : []), ...web.slice(0, 30)];
}
function chosenVoice(role) {                          // {live}, {own} or {web}
  const saved = localStorage.getItem("genie-voice") || "auto", web = browserVoices(), place = Object.keys(OWN_FOR).indexOf(role);
  if (ownVoice.live && !saved.startsWith("web:")) return { live: ownVoice.live_voices[saved.slice(5)] ? saved.slice(5) : LIVE_FOR[role] };
  // The voice of this computer needs seconds for every sentence on a slow laptop. So it speaks only if it is quick enough and Gemini Live does not work.
  if (saved.startsWith("own:") && ownVoice.speaks && NAMES[saved.slice(4)]) return { own: saved.slice(4) };
  const same = web.find((v) => "web:" + v.voiceURI === saved);
  if (same) return { web: same };
  const natural = web.filter(isNatural);
  if (natural.length) return { web: natural[place % Math.min(natural.length, 3)] };         // HR and coach have different voices
  if (ownVoice.speaks) return { own: OWN_FOR[role] };
  return { web: web[place % Math.max(1, Math.min(web.length, 2))] };
}

/* ---------- the mouth ---------- */
function makeMouth(role, onLevel, manner = role) {
  let sound, stopNow = () => {}, moving = 0, line = null;
  // Other earphones or a sound card that fails: this turn ends, and the next one opens the sound again
  const speaker = () => { if (!sound) { const mine = sound = new AudioContext(); mine.onerror = () => { if (sound === mine) { sound = null; line?.hush(); stopNow(); } }; } return sound; };
  const made = new Map(), speed = () => Number(localStorage.getItem("genie-speed") || 1);
  const sentences = (text) => (text.match(/[^.!?]+[.!?]*/g) || []).map((s) => s.trim()).filter(Boolean).flatMap((s) => s.length < 380 ? [s] : s.match(/.{1,380}(\s|$)/g));

  function fetchSound(sentence, own) {
    const key = [sentence, own, speed()].join("|");
    if (!made.has(key)) made.set(key, fetch("/api/voice/speak", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: sentence, speaker: own, speed: Math.round(speed() * 100) }) })
      .then((reply) => { if (!reply.ok) throw new Error("no voice"); return reply.arrayBuffer(); }).then((data) => speaker().decodeAudioData(data)));
    return made.get(key);
  }
  function move(level) {                              // the mouth follows the sound, 30 times a second
    cancelAnimationFrame(moving);
    let last = 0;
    const step = (now) => { moving = requestAnimationFrame(step); if (now - last > 33) { last = now; onLevel(level(now)); } };
    moving = requestAnimationFrame(step);
  }
  function still() { cancelAnimationFrame(moving); onLevel(0); }

  async function playOwn(sentence, own, goOn) {
    const data = await fetchSound(sentence, own);
    if (!goOn()) return;                              // the student went on while the sound was made
    await sound.resume();
    await new Promise((done) => {
      const source = sound.createBufferSource(), meter = sound.createAnalyser(), wave = new Uint8Array(512);
      meter.fftSize = 512;
      source.buffer = data;
      source.connect(meter).connect(sound.destination);
      source.onended = done;
      stopNow = () => { try { source.stop(); } catch { /* has not started */ } done(); };
      source.start();
      move(() => { meter.getByteTimeDomainData(wave); return Math.min(1, Math.sqrt(wave.reduce((sum, v) => sum + (v - 128) ** 2, 0) / wave.length) / 26); });
    });
  }
  const playWeb = (sentence, voice) => new Promise((done) => {
    if (!window.speechSynthesis || !voice) { const wait = setTimeout(done, 300 + sentence.length * 12); stopNow = () => { clearTimeout(wait); done(); }; return; }      // no voice at all: only the text
    const speech = new SpeechSynthesisUtterance(sentence), late = setTimeout(done, 4000 + sentence.length * 150);        // some browsers never say that they have finished
    const end = () => { clearTimeout(late); done(); };
    Object.assign(speech, { voice, lang: voice.lang, rate: speed(), onend: end, onerror: end });
    speech.onstart = () => move((now) => Math.max(0, .45 + .35 * Math.sin(now / 62) + .25 * Math.sin(now / 23)));       // the browser does not tell how loud it is
    stopNow = () => { speechSynthesis.cancel(); end(); };
    makeMouth.now = speech;                           // keeps it alive until the end
    speechSynthesis.speak(speech);
  });

  return {
    // Gemini Live, if it is chosen and answers. true: tell() works.
    async connect() {
      const { live } = chosenVoice(role);
      if (!live) return false;
      if (!line) {
        const wish = { speaker: live, manner, speed: Math.round(speed() * 100) };
        line = (takeCall(wish) || liveLine(null, wish)).adopt(speaker, move, still);
      }
      const began = Date.now();
      if (await line.open() || Date.now() - began < 3000 && await line.open()) return true;       // a short trouble of the internet: once more
      ownVoice.live = false;                          // the next best voice speaks
      line = null;
      return false;
    },
    // Genie does what the text says. onWords gets the words while they are spoken. Returns all words, or null if it did not work.
    tell: (text, onWords) => line.tell(text, onWords),
    think: (text) => (line?.ready() ? line.think(text) : null),       // the same, but it waits for go()
    line: () => (line?.ready() ? line : null),
    prepare(text) {
      const { own } = chosenVoice(role);
      if (own) for (const s of sentences(text)) fetchSound(s, own).catch(() => {});
    },
    async speak(text, goOn) {                         // goOn() says after each sentence if Genie should still speak
      if (await this.connect()) { const said = await line.tell(`NOW: say this, word for word, in your natural voice: "${text}"`); if (said !== null || !goOn()) return goOn(); }
      const { own, web } = chosenVoice(role), parts = sentences(text);
      for (const [i, sentence] of parts.entries()) {
        if (!goOn()) return false;
        if (own && parts[i + 1]) fetchSound(parts[i + 1], own).catch(() => {});       // the next sentence is made while this one is spoken
        try { if (own) await playOwn(sentence, own, goOn); else await playWeb(sentence, web); } catch { await playWeb(sentence, web || browserVoices()[0]); }
        still();
      }
      return goOn();
    },
    stop() { line?.hush(); stopNow(); stopNow = () => {}; still(); window.speechSynthesis?.cancel(); },
    close() { this.stop(); line?.close(); line = null; sound?.close(); sound = null; made.clear(); },
  };
}

/* ---------- Gemini Live ---------- */
// The call is made before the student presses Start, so that Genie can speak at once. Only one call waits.
const waiting = { key: "", line: null };
function callEarly(role, manner = role) {
  const { live } = chosenVoice(role), wish = live && { speaker: live, manner, speed: Math.round(Number(localStorage.getItem("genie-speed") || 1) * 100) }, key = JSON.stringify(wish);
  if (!wish || document.hidden) return;
  if (waiting.key !== key) { waiting.line?.close(); Object.assign(waiting, { key, line: liveLine(null, wish, () => {}, () => {}) }); }
  waiting.line.open();
}
function takeCall(wish) {
  if (waiting.key !== JSON.stringify(wish)) return null;
  const { line } = waiting;
  Object.assign(waiting, { key: "", line: null });
  return line;
}

// One open line to Google. Sound comes in small pieces and is played at once.
function liveLine(getSound, wish, move, still) {
  let socket = null, opening = null, turn = null, stopped = false, onHeard = null, speaking = false, history = [], fresh = true, closed = false, used = false, forget = false;
  async function connect() {
    try {
      const { address, setup } = await api("/voice/live", wish);
      const ws = new WebSocket(address);
      await new Promise((ok, bad) => {
        const late = setTimeout(() => bad(new Error("too slow")), 7000);
        ws.onopen = () => ws.send(JSON.stringify({ setup }));
        ws.onclose = ws.onerror = () => bad(new Error("closed"));
        ws.onmessage = async ({ data }) => { if (JSON.parse(typeof data === "string" ? data : await data.text()).setupComplete) { clearTimeout(late); ok(); } };
      });
      if (closed) { ws.close(); return false; }
      let queue = Promise.resolve();
      ws.onmessage = ({ data }) => { queue = queue.then(async () => hear(JSON.parse(typeof data === "string" ? data : await data.text()))).catch(() => {}); };       // in the right order
      ws.onclose = () => { if (socket === ws) { socket = null; stopped = speaking = false; turn?.end(turn.heard ? turn.words : null); if (used && !closed && !document.hidden) line.open(); } };        // Google hangs up after two silent minutes: call again at once
      ws.onerror = null;
      socket = ws;
      fresh = true;
      return true;
    } catch { return false; }
  }
  function hear({ serverContent: c }) {
    if (!c) return;
    if (c.inputTranscription?.text) { history.push("Candidate: " + c.inputTranscription.text.trim()); onHeard?.(c.inputTranscription.text.trim()); }
    if (c.interrupted) { stopped = true; turn?.restart(); }                 // all that came until now belongs to the turn that was stopped
    if (turn) {
      for (const part of c.modelTurn?.parts || []) if (part.inlineData) turn.play(Uint8Array.from(atob(part.inlineData.data), (x) => x.charCodeAt(0)));
      if (c.outputTranscription?.text) { turn.words += c.outputTranscription.text; turn.onWords?.(turn.words.trim()); }
    }
    if (c.turnComplete) { if (stopped) stopped = false; else turn?.last(); }
  }
  function send(...parts) { try { for (const part of parts) socket.send(JSON.stringify({ realtimeInput: part })); } catch { turn?.end(null); } }
  const line = {
    open: () => (socket ? Promise.resolve(true) : (opening ||= connect().finally(() => { opening = null; }))),
    tell(text, onWords) { return this.think(text).go(onWords); },
    // Genie prepares the turn, but nobody hears it until go(). drop(): the candidate went on speaking, so this turn never happened.
    think(text) {
      this.hush();
      const answer = text.match(/^CANDIDATE: ([^]*?)\nNOW:/), reply = this.expect(Boolean(answer)), all = this.before() + text;
      if (answer) history.push("Candidate: " + answer[1]);
      send({ activityStart: {} }, { text: all }, { activityEnd: {} });
      return reply;
    },
    // The same with your real voice: begin(), sound() again and again, and finish(order), which works like think()
    begin() { if (!socket) return false; this.hush(); speaking = true; send({ activityStart: {} }); return Boolean(socket); },
    sound(piece) { if (speaking) send({ audio: { data: btoa(String.fromCharCode(...new Uint8Array(piece.buffer, piece.byteOffset, piece.byteLength))), mimeType: "audio/pcm;rate=16000" } }); },
    finish(order) {
      if (!speaking || !socket) return null;
      speaking = false;
      const reply = this.expect(false);
      send({ text: `${this.before()}NOW: ${order}` }, { activityEnd: {} });
      return reply;
    },
    onHeard(tell) { onHeard = tell; },
    // What Genie must know first: what was said before a new call, or that nobody heard its last turn
    before() {
      const words = fresh && history.length ? `EARLIER IN THIS CALL (go on from here, no new greeting):\n${history.slice(-10).join("\n")}\n\n` : forget ? "NOBODY HEARD YOUR LAST TURN, because the candidate was still speaking. Forget it. React to the complete answer:\n\n" : "";
      fresh = forget = false;
      return words;
    },
    expect(typed) {                                   // typed: the words of the candidate are in the message
      const sound = getSound(), meter = sound.createAnalyser(), wave = new Uint8Array(512), playing = new Set(), kept = [];
      let at = 0, over = false, complete = false, held = true, moves = false, finish;
      const born = Date.now();
      const result = new Promise((done) => { finish = done; });
      const slow = setTimeout(() => { if (!mine.heard) { mine.end(null); socket?.close(); } }, 6000);
      meter.fftSize = 512;
      meter.connect(sound.destination);
      const mine = turn = { words: "", heard: false, onWords: null,
        play(bytes) {
          this.heard = true;
          if (held) { kept.push(bytes); return; }
          const numbers = new Int16Array(bytes.buffer, 0, bytes.length >> 1), buffer = sound.createBuffer(1, numbers.length, 24000), out = buffer.getChannelData(0), source = sound.createBufferSource();
          for (let i = 0; i < numbers.length; i++) out[i] = numbers[i] / 32768;
          if (!moves) { moves = true; move(() => { meter.getByteTimeDomainData(wave); return Math.min(1, Math.sqrt(wave.reduce((sum, v) => sum + (v - 128) ** 2, 0) / wave.length) / 26); }); }
          source.buffer = buffer;
          source.connect(meter);
          at = Math.max(at, sound.currentTime + .05);          // a little in advance, so that a slow moment of the internet makes no gap
          source.start(at);
          at += buffer.duration;
          playing.add(source);
          source.onended = () => { playing.delete(source); if (complete && !playing.size) this.end(this.words); };
        },
        restart() { kept.length = 0; this.words = ""; this.heard = false; for (const s of playing) { s.onended = null; s.stop(); } playing.clear(); at = 0; },
        last() { if (!this.heard && Date.now() - born < 350) return; complete = true; if (!held && !playing.size) this.end(this.heard ? this.words : null); },
        hush() { if (held) this.drop(); else this.end(this.words || null); },
        drop() { if (over) return; if (typed) history.pop(); forget = true; this.end(null); },
        end(words) {
          if (over) return;
          over = true;
          clearTimeout(slow);
          for (const s of playing) { s.onended = null; s.stop(); }
          meter.disconnect();
          still();
          if (turn === this) turn = null;
          if (words) history.push("You said: " + words.trim());
          finish(words === null ? null : words.trim());
        },
      };
      sound.resume();
      return {
        drop: () => mine.drop(),
        go(onWords) {
          if (over || !held) return result;
          held = false;
          mine.onWords = onWords;
          if (mine.words) onWords?.(mine.words.trim());
          for (const bytes of kept) mine.play(bytes);
          if (complete && !playing.size) mine.end(mine.heard ? mine.words : null);
          return result;
        },
      };
    },
    // A line that was opened early gets its sound and its face when the talk begins
    adopt(sound, mover, stiller) { getSound = sound; move = mover; still = stiller; used = true; return line; },
    ready: () => Boolean(socket),
    hush() { turn?.hush(); },
    close() { closed = true; this.hush(); const ws = socket; socket = null; ws?.close(); },
  };
  return line;
}

/* ---------- the ears ---------- */
// Both kinds have start(text), stop(keep), and the numbers lastVoice, spoken (milliseconds) and waiting (pieces that are still being read)
function usesOwnEars() {
  const saved = localStorage.getItem("genie-ears") || "auto";
  return ownVoice.ready && (saved === "own" || (saved === "auto" && !Listener));
}
const MIC_ERRORS = { "not-allowed": "The microphone is blocked. Click the sign beside the web address, allow the microphone, and press Speak.", "service-not-allowed": "This browser does not allow voice recognition. Use Chrome or Edge, or type your answer.",
  "audio-capture": "No microphone was found. Connect one and press Speak, or type your answer.", network: "Voice recognition needs the internet, and it did not answer. Try again, or type your answer.", none: "This browser cannot listen. Type your answer, or open the page in Chrome or Edge.", bad: "Voice recognition does not start. Use Chrome or Edge, or type your answer." };

function browserEars({ onText, onError }) {
  let ear = null, wanted = false, kept = "", bad = 0;
  const me = { lastVoice: 0, spoken: 0, waiting: 0, start, stop };
  function start(text) {
    if (!Listener) return onError(MIC_ERRORS.none);
    wanted = true;
    kept = text;
    bad = 0;
    me.lastVoice = Date.now();
    open();
  }
  function open() {
    const began = Date.now(), before = kept;
    let heard = "", most = 0;
    ear = new Listener();
    Object.assign(ear, { lang: "en-IN", continuous: true, interimResults: true });
    ear.onresult = (event) => {
      heard = [...event.results].map((r) => r[0].transcript.trim()).join(" ").trim();
      kept = `${before} ${heard}`.trim();
      const now = Date.now(), words = heard ? heard.split(/\s+/).length : 0;
      if (words <= most) return onText(kept);         // the browser only corrects old words: the student is already silent
      most = words;
      me.spoken += Math.min(now - me.lastVoice, 3000);        // long pauses do not count as speaking
      me.lastVoice = now;
      onText(kept);
    };
    ear.onerror = ({ error }) => { if (error !== "no-speech" && error !== "aborted") { stop(); onError(MIC_ERRORS[error] || "Voice recognition stopped. Press Speak, or type your answer."); } };
    ear.onend = () => {                               // browsers stop listening after a while, so it starts again
      bad = !heard && Date.now() - began < 1000 ? bad + 1 : 0;
      if (bad > 4) { stop(); onError(MIC_ERRORS.bad); return; }
      setTimeout(() => { if (wanted) open(); }, 200);
    };
    try { ear.start(); } catch { ear.onerror({ error: "bad" }); }
  }
  async function stop() {
    wanted = false;
    if (ear) { ear.onresult = ear.onend = ear.onerror = null; ear.abort(); ear = null; }
  }
  return me;
}

// Opens the microphone. onPiece gets about 30 milliseconds of sound at a time: the numbers, how loud it was, and how long.
async function openMic(onPiece, onLost) {
  const RATE = 16000;
  let stream, context;
  const close = () => { stream?.getTracks().forEach((t) => t.stop()); context?.close().catch(() => {}); stream = context = null; };
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 } });
    context = new AudioContext();
    await context.audioWorklet.addModule("/static/js/mic.js");
    const node = new AudioWorkletNode(context, "mic"), rate = context.sampleRate;
    let part = [], length = 0;
    node.port.onmessage = ({ data }) => { part.push(data); length += data.length; if (stream && length >= rate * .03) { onPiece(...smaller(part, length), length / rate * 1000); part = []; length = 0; } };
    context.createMediaStreamSource(stream).connect(node);
    function smaller(parts, length) {                 // fewer numbers a second: each one is the middle of its neighbours
      const all = new Float32Array(length), step = rate / RATE, small = new Int16Array(Math.floor(length / step));
      let at = 0, power = 0;
      for (const p of parts) { all.set(p, at); at += p.length; }
      for (let i = 0; i < small.length; i++) {
        const from = Math.floor(i * step), to = Math.max(from + 1, Math.floor((i + 1) * step));
        let sum = 0;
        for (let n = from; n < to; n++) sum += all[n];
        const value = Math.max(-1, Math.min(1, sum / (to - from)));
        small[i] = value * 32767;
        power += value * value;
      }
      return [small, Math.sqrt(power / small.length)];
    }
    stream.getTracks()[0].onended = context.onerror = () => { if (!stream) return; close(); onLost?.(); };
    return { close };
  } catch (error) {
    close();
    throw new Error(MIC_ERRORS[error.name === "NotAllowedError" ? "not-allowed" : error.name === "NotFoundError" ? "audio-capture" : ""] || "The microphone does not work. Type your answer.");
  }
}

// Like a phone call: the microphone stays open while Genie speaks, and your voice goes straight to Gemini Live (line).
// onBegin: you start to speak, false = not now. onSilence: you made a pause. isTalking: Genie speaks at the moment.
const PAUSE = 450;
function phoneEars({ line, isTalking, onBegin, onSilence, onLevel }) {
  const me = { lastVoice: 0, spoken: 0, waiting: 0, speaking: false, muted: true, async open() { mic = await openMic(piece, () => { if (me.speaking) pause(); if (!closed) setTimeout(() => me.open().catch(() => {}), 500); }); if (closed) mic.close(); },
    start() { me.muted = false; me.lastVoice = Date.now(); }, async stop() { /* it goes on listening, see mute */ },
    mute() { me.muted = true; before = []; loud = 0; onLevel(0); if (me.speaking) pause(); }, pause, close() { closed = true; me.muted = true; mic?.close(); } };
  let mic = null, closed = false, quiet = .004, echo = 0, loud = 0, silent = 0, before = [];
  function piece(small, volume, time) {
    if (me.muted) return;
    const talking = isTalking();
    // While Genie speaks, a little of its own voice comes back from the loudspeaker: only something clearly louder is you
    const voice = volume > (talking ? Math.max(.022, quiet * 5, echo * 2.2) : Math.max(.009, quiet * 3));
    if (talking) echo = voice ? echo * 1.002 : Math.max(echo * .995, volume);
    else quiet = voice ? quiet * 1.0008 : quiet * .97 + volume * .03;        // learns how loud the room is
    if (!talking) onLevel(Math.min(1, volume * 9));
    if (voice) { loud += time; silent = 0; } else silent += time;
    if (!me.speaking) {
      before.push(small);
      if (before.length > 20) before.shift();         // the start of the first word is not lost
      if (silent > 250) loud = 0;                     // only a click or a knock
      if (loud < (talking ? 240 : 100)) return;
      loud = 0;
      if (!onBegin() || !line()?.begin()) return;
      me.speaking = true;
      me.lastVoice = Date.now();
      for (const old of before) line()?.sound(old);
      before = [];
      return;
    }
    line()?.sound(small);
    if (voice) me.lastVoice = Date.now();
    if (silent < 700) me.spoken += time;              // short pauses between words belong to speaking
    if (silent >= PAUSE) pause();
  }
  function pause() { if (!me.speaking) return; me.speaking = false; loud = 0; onSilence(); }
  return me;
}

function ownEars({ onText, onLevel, onError, address }) {
  const me = { lastVoice: 0, spoken: 0, waiting: 0, start, stop };
  let mic = null, session = 0, quiet = .004, piece = [], before = [], loud = 0, silent = 0, texts = [], jobs = [];

  async function start(text) {
    const mine = ++session;
    texts = text ? [text] : [];
    jobs = [];
    piece = [];
    before = [];
    loud = silent = 0;
    me.lastVoice = Date.now();
    try {
      const got = await openMic((...sound) => { if (mine === session) block(...sound); });
      if (mine !== session) return got.close();       // stopped while the browser was asking
      mic = got;
      me.lastVoice = Date.now();
    } catch (error) { if (mine === session) onError(error.message); }
  }

  // Is somebody speaking?
  function block(small, volume, time) {
    const speaking = volume > Math.max(.009, quiet * 3);
    quiet = speaking ? quiet * 1.0008 : quiet * .97 + volume * .03;                 // learns how loud the room is
    onLevel(Math.min(1, volume * 9));
    if (speaking) { loud += time; silent = 0; me.lastVoice = Date.now(); } else silent += time;
    if (loud && silent < 700) me.spoken += time;      // short pauses between words belong to speaking
    if (loud) piece.push(small);
    else { before.push(small); if (before.length > 12) before.shift(); }             // the start of the first word is not lost
    const seconds = piece.length * time / 1000;
    if (loud >= 200 && silent > 650 && (seconds > 3.5 || silent > 1300)) cut();
    else if (seconds > 14) cut();
    else if (loud && loud < 200 && silent > 700) { piece = []; loud = 0; }             // only a click or a knock
  }
  function cut() {
    const parts = [...before, ...piece], enough = loud >= 200, data = new Int16Array(parts.reduce((n, p) => n + p.length, 0));
    let at = 0;
    for (const p of parts) { data.set(p, at); at += p.length; }
    piece = [];
    before = [];
    loud = 0;
    if (!enough) return;
    const mine = session, list = texts, place = list.push("") - 1;
    me.waiting++;
    jobs.push(fetch(address(), { method: "POST", headers: { "Content-Type": "application/octet-stream" }, body: data })
      .then(async (reply) => { if (!reply.ok) throw new Error("not heard"); list[place] = (await reply.json()).text; })
      .catch(() => { if (mine === session) onError("Some of your words were lost. Say them again, or type them."); })
      .finally(() => { me.waiting--; if (list === texts) onText(list.filter(Boolean).join(" ")); }));
  }
  function close() { mic?.close(); mic = null; onLevel(0); }
  async function stop(keep = false) {                 // keep: wait for the last words
    if (keep && loud) cut();
    const last = jobs;
    session++;
    close();
    if (keep) await Promise.all(last);
    else texts = [];                                  // late words do not come into the next answer
  }
  return me;
}
