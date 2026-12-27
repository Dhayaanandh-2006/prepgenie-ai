"""Genie's voice and ears. Both run on this computer, free and without internet, so no recording ever leaves it.

"python add_voice.py" installs them. Without them, the browser speaks and listens. Kokoro makes the voice, Whisper writes down the words."""
import io
import logging
import re
import threading
import time
import wave
from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path

import config

MODEL, VOICES, WHISPER = "kokoro-v1.0.fp16.onnx", "voices-v1.0.bin", "whisper"
# key -> (name in Kokoro, what the student sees)
SPEAKERS = {"heart": ("af_heart", "Warm, woman"), "michael": ("am_michael", "Calm, man"), "emma": ("bf_emma", "British, woman"), "george": ("bm_george", "British, man"),
            "alpha": ("hf_alpha", "Indian, woman"), "omega": ("hm_omega", "Indian, man")}
# What Whisper writes for some technical words
HEARD = {"my sql": "MySQL", "my ?sequel": "MySQL", "no sql": "NoSQL", "java script": "JavaScript", "type script": "TypeScript", "mongo ?db": "MongoDB", "node ?js": "Node.js", "react ?js": "React.js", "git hub": "GitHub",
         "link list": "linked list", "a sync": "async", "power b\\.? ?i\\.?": "Power BI", "c plus plus": "C++", "c sharp": "C#", "o\\.? ?o\\.? ?p\\.?s?": "OOP", "sikh well": "SQL", "d\\.? ?s\\.? ?a": "DSA"}
RATE = 16000                             # Whisper listens to 16 000 numbers a second
LONGEST = 400                            # letters in one sentence
_pace = {"speak": 99, "hear": 99, "at": -1e9}        # seconds for one second of sound, seconds for a short piece, time of the measurement
MEASURE_AGAIN = 180
_speaking, _hearing, _loading = threading.Lock(), threading.Lock(), threading.Lock()


def ready():
    folder = Path(config.VOICE_FOLDER)
    return bool(find_spec("kokoro_onnx") and find_spec("faster_whisper")) and (folder / MODEL).exists() and (folder / VOICES).exists() and (folder / WHISPER).exists()


@lru_cache(maxsize=1)
def _mouth():
    from kokoro_onnx import Kokoro
    logging.getLogger("phonemizer").setLevel(logging.ERROR)
    folder = Path(config.VOICE_FOLDER)
    return Kokoro(str(folder / MODEL), str(folder / VOICES))


@lru_cache(maxsize=1)
def _ears():
    from faster_whisper import WhisperModel
    return WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8", cpu_threads=6, download_root=str(Path(config.VOICE_FOLDER) / WHISPER), local_files_only=True)


def status():
    """speaks, hears: is this computer quick enough now? A laptop on battery can be eight times slower."""
    return {"ready": ready(), "speaks": _pace["speak"] < .75, "hears": _pace["hear"] < 2.5}


def warm_up():
    """Loading takes some seconds. It starts when the interview page opens, not when Genie should already speak."""
    if ready() and time.monotonic() - _pace["at"] > MEASURE_AGAIN and _loading.acquire(blocking=False):
        threading.Thread(target=_warm, daemon=True).start()


def _warm():
    try:
        _make("Hello.", "heart", 1.0)
        with _hearing:
            _ears()
        start = time.monotonic()
        sound, rate = _make("Hello, it is nice to meet you today.", "heart", 1.0)
        _pace["speak"] = (time.monotonic() - start) / (len(sound) / rate)
        start = time.monotonic()
        listen(b"\0\0" * RATE * 3, check=False)
        _pace["hear"] = time.monotonic() - start
        _pace["at"] = time.monotonic()
    except Exception as error:           # the browser takes over
        logging.getLogger(__name__).warning("Genie's voice could not start: %s", type(error).__name__)
    finally:
        _loading.release()


def _make(text, speaker, speed):
    with _speaking:
        return _mouth().create(text, voice=SPEAKERS[speaker][0], speed=speed, lang="en-gb" if speaker in ("emma", "george") else "en-us")


@lru_cache(maxsize=300)                  # greetings and questions come again and again
def speak(text, speaker, speed):
    """One sentence as a WAV file."""
    sound, rate = _make(text, speaker, speed)
    file = io.BytesIO()
    with wave.open(file, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes((sound.clip(-1, 1) * 32767).astype("<i2").tobytes())
    return file.getvalue()


def listen(data, topic="", check=True):
    """The words in a piece of sound: 16-bit numbers, 16 000 a second. topic helps with technical words."""
    import numpy
    sound = numpy.frombuffer(data, "<i2").astype("float32") / 32768
    hint = f"Um, so, basically, I am a student in India, and this is my interview. {topic}"
    with _hearing:                       # the voice filter drops parts without speech, where Whisper would invent words
        parts, _ = _ears().transcribe(sound, language="en", beam_size=1, initial_prompt=hint, condition_on_previous_text=False, vad_filter=check)
        words = " ".join(p.text.strip() for p in parts if p.no_speech_prob < .7 and p.avg_logprob > -1.2).strip()
    for wrong, right in HEARD.items():
        words = re.sub(rf"\b{wrong}\b", right, words, flags=re.IGNORECASE)
    return words
