"""Gives Genie a natural voice and better ears. Run once in the project folder:  python add_voice.py

It downloads about 350 MB. After that, both work without internet, and no recording leaves this computer.
Without this, the voice of the browser is used."""
import subprocess
import sys
from pathlib import Path

import requests

import config

SOURCE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"


def fetch(name, folder):
    file = folder / name
    if file.exists():
        return print(name, "is already there.")
    print("Loading", name, "…")
    part = file.with_suffix(".part")
    with requests.get(SOURCE + name, stream=True, timeout=60) as reply:
        reply.raise_for_status()
        with part.open("wb") as out:
            for piece in reply.iter_content(1 << 20):
                out.write(piece)
    part.replace(file)                   # only a complete file gets the real name


if __name__ == "__main__":
    print(__doc__)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", str(config.BASE_DIR / "requirements-voice.txt")], check=True)
    from ai import voice
    folder = Path(config.VOICE_FOLDER)
    folder.mkdir(parents=True, exist_ok=True)
    try:
        for name in (voice.MODEL, voice.VOICES):
            fetch(name, folder)
        from faster_whisper import WhisperModel
        print("Loading the ears …")
        WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8", download_root=str(folder / voice.WHISPER))
    except requests.RequestException:
        sys.exit("The download stopped. Check the internet and run it again.")
    print("It works." if len(voice.speak("Hello, I am Genie.", "heart", 1.0)) > 10_000 else "Something is wrong. The voice of the browser is used.")
    print("Restart the website: python app.py")
