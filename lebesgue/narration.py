import asyncio
import os
import re
import subprocess
import wave
from contextlib import contextmanager
from pathlib import Path

from manim import logger
from manim_voiceover import VoiceoverScene
from manim_voiceover.helper import remove_bookmarks
from manim_voiceover.services.base import SpeechService

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "media" / "voiceovers"


def read_script(path=ROOT / "voiceover.txt"):
    scenes = {}
    scene = None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            number, title, _ = (part.strip() for part in line[3:].split("|"))
            scene = scenes[number] = {"title": title, "lines": {}, "pause": 1.0}
        elif pause := re.fullmatch(r"\(pause ([\d.]+)\)", line):
            scene["pause"] = float(pause[1])
        elif phrase := re.fullmatch(r"\[(\w)\]\s+\d\d:\d\d\s*\|\s*(.+)", line):
            scene["lines"][phrase[1]] = phrase[2]
        else:
            raise ValueError(f"Не понимаю строку озвучки: {line!r}")
    return scenes


SCRIPT = read_script()


class Voice(SpeechService):
    service = ""
    extension = ".wav"

    def settings(self):
        return {}

    def synthesize(self, text, out):
        raise NotImplementedError

    def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
        cache_dir = cache_dir or self.cache_dir
        spoken = remove_bookmarks(text)
        key = {"input_text": spoken, "service": self.service, **self.settings()}
        cached = self.get_cached_result(key, cache_dir)
        if cached:
            return cached
        audio = path or self.get_audio_basename(key) + self.extension
        self.synthesize(spoken, str(Path(cache_dir) / audio))
        return {"input_text": text, "input_data": key, "original_audio": audio}


class EdgeVoice(Voice):
    service = "edge"
    extension = ".mp3"

    def __init__(self, **kwargs):
        self.voice = os.environ.get("EDGE_VOICE", "ru-RU-DmitryNeural")
        self.rate = os.environ.get("EDGE_RATE", "+10%")
        super().__init__(**kwargs)

    def settings(self):
        return {"voice": self.voice, "rate": self.rate}

    def synthesize(self, text, out):
        import edge_tts

        proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
        for attempt in range(4):
            try:
                asyncio.run(edge_tts.Communicate(text, self.voice, rate=self.rate, proxy=proxy).save(out))
                return
            except Exception as error:
                if attempt == 3:
                    raise
                logger.warning(f"edge-tts не ответил ({error}), пробую ещё раз")


class RHVoice(Voice):
    service = "rhvoice"

    def __init__(self, **kwargs):
        self.voice = os.environ.get("RHVOICE_VOICE", "aleksandr-hq")
        self.rate = 100
        super().__init__(**kwargs)

    def settings(self):
        return {"voice": self.voice, "rate": self.rate}

    def synthesize(self, text, out):
        command = ["RHVoice-test", "-p", self.voice, "-r", str(self.rate), "-o", out]
        subprocess.run(command, input=text, text=True, check=True, capture_output=True)


class Silence(Voice):
    service = "silent"

    def synthesize(self, text, out):
        seconds = max(len(text.split()) / 2.1, 0.5)
        with wave.open(out, "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(22050)
            audio.writeframes(b"\x00\x00" * int(seconds * 22050))


def pick_voice():
    name = os.environ.get("VOICE", "edge").lower()
    if name == "gtts":
        from manim_voiceover.services.gtts import GTTSService

        return GTTSService(lang="ru", cache_dir=str(CACHE))
    voices = {"edge": EdgeVoice, "rhvoice": RHVoice, "silent": Silence}
    if name not in voices:
        raise ValueError(f"Неизвестный голос VOICE={name}, есть edge, gtts, rhvoice и silent")
    return voices[name](cache_dir=str(CACHE))


class NarratedScene(VoiceoverScene):
    SCENE_ID = ""

    def setup(self):
        super().setup()
        self.set_speech_service(pick_voice())
        self.script = SCRIPT[self.SCENE_ID]

    @contextmanager
    def say(self, mark="0"):
        with self.voiceover(text=self.script["lines"][mark]) as tracker:
            yield tracker

    def end_pause(self):
        self.wait(self.script["pause"])
