"""Озвучка: текст из voiceover.txt, синтез речи и базовый класс сцены.

Каждая сцена берёт свои фразы по номеру (например, "1.1") и метке
("0" — фраза до первой метки, затем "A", "B", ...). Фраза между двумя
метками синтезируется отдельным куском, поэтому анимация из строки [B]
начинается ровно тогда, когда диктор доходит до [B]. Таймстемпы слов
не нужны, и синхронизация работает с любым синтезатором.

Синтезатор выбирается переменной окружения VOICE:
    VOICE=edge      нейроголос Microsoft Edge, нужен интернет (по умолчанию),
                    голос задаёт EDGE_VOICE (ru-RU-DmitryNeural или ru-RU-SvetlanaNeural)
    VOICE=gtts      Google TTS, нужен интернет
    VOICE=rhvoice   RHVoice офлайн, голос задаёт RHVOICE_VOICE (по умолчанию aleksandr-hq)
    VOICE=espeak    eSpeak NG офлайн, самый роботизированный
    VOICE=silent    без звука, длительность по темпу 2,1 слова в секунду
"""

from __future__ import annotations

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
VOICEOVER_FILE = ROOT / "voiceover.txt"
WORDS_PER_SECOND = 2.1


# ---------------------------------------------------------------------------
# Текст озвучки
# ---------------------------------------------------------------------------


def load_voiceover(path: Path = VOICEOVER_FILE) -> dict[str, dict]:
    """Читает voiceover.txt в словарь {"1.1": {"title", "lines": {"0": ..., "A": ...}, "pause"}}."""
    scenes: dict[str, dict] = {}
    current = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("## "):
            num, title, timing = (p.strip() for p in line[3:].split("|"))
            current = scenes[num] = {"title": title, "timing": timing, "lines": {}, "pause": 1.0}
            continue
        m = re.fullmatch(r"\(pause (\d+(?:\.\d+)?)\)", line)
        if m and current is not None:
            current["pause"] = float(m[1])
            continue
        m = re.fullmatch(r"\[(\w)\]\s+(\d\d:\d\d)\s*\|\s*(.+)", line)
        if m and current is not None:
            current["lines"][m[1]] = m[3]
            continue
        raise ValueError(f"Не понимаю строку озвучки: {line!r}")
    return scenes


VOICEOVER = load_voiceover()


# ---------------------------------------------------------------------------
# Синтезаторы
# ---------------------------------------------------------------------------


class _CommandTTS(SpeechService):
    """Общая часть офлайн-синтезаторов, которые пишут WAV по команде."""

    name = "command"

    def tts_command(self, text: str, out: str) -> tuple[list[str], str | None]:
        raise NotImplementedError

    def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
        cache_dir = cache_dir or self.cache_dir
        input_text = remove_bookmarks(text)
        input_data = {"input_text": input_text, "service": self.name, **self.settings()}
        cached = self.get_cached_result(input_data, cache_dir)
        if cached is not None:
            return cached
        audio_path = path or self.get_audio_basename(input_data) + ".wav"
        cmd, stdin = self.tts_command(input_text, str(Path(cache_dir) / audio_path))
        subprocess.run(cmd, input=stdin, text=True, check=True, capture_output=True)
        return {"input_text": text, "input_data": input_data, "original_audio": audio_path}

    def settings(self) -> dict:
        return {}


class RHVoiceService(_CommandTTS):
    name = "rhvoice"

    def __init__(self, voice: str | None = None, rate: int = 100, **kwargs):
        self.voice = voice or os.environ.get("RHVOICE_VOICE", "aleksandr-hq")
        self.rate = rate
        super().__init__(**kwargs)

    def settings(self):
        return {"voice": self.voice, "rate": self.rate}

    def tts_command(self, text, out):
        return ["RHVoice-test", "-p", self.voice, "-r", str(self.rate), "-o", out], text


class EspeakService(_CommandTTS):
    name = "espeak"

    def __init__(self, speed: int = 150, **kwargs):
        self.speed = speed
        super().__init__(**kwargs)

    def settings(self):
        return {"speed": self.speed}

    def tts_command(self, text, out):
        return ["espeak-ng", "-v", "ru", "-s", str(self.speed), "-w", out, text], None


class SilentService(_CommandTTS):
    """Тишина длиной «как будто диктор прочитал» — для быстрой проверки картинки."""

    name = "silent"

    def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
        cache_dir = cache_dir or self.cache_dir
        input_text = remove_bookmarks(text)
        input_data = {"input_text": input_text, "service": self.name}
        cached = self.get_cached_result(input_data, cache_dir)
        if cached is not None:
            return cached
        audio_path = path or self.get_audio_basename(input_data) + ".wav"
        seconds = max(len(input_text.split()) / WORDS_PER_SECOND, 0.5)
        rate = 22050
        with wave.open(str(Path(cache_dir) / audio_path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(b"\x00\x00" * int(seconds * rate))
        return {"input_text": text, "input_data": input_data, "original_audio": audio_path}


class EdgeTTSService(SpeechService):
    """Нейроголоса Microsoft Edge через библиотеку edge-tts (бесплатно, нужен интернет)."""

    def __init__(self, voice: str | None = None, rate: str | None = None, **kwargs):
        self.voice = voice or os.environ.get("EDGE_VOICE", "ru-RU-DmitryNeural")
        self.rate = rate or os.environ.get("EDGE_RATE", "+10%")
        super().__init__(**kwargs)

    def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
        import asyncio

        import edge_tts

        cache_dir = cache_dir or self.cache_dir
        input_text = remove_bookmarks(text)
        input_data = {"input_text": input_text, "service": "edge", "voice": self.voice, "rate": self.rate}
        cached = self.get_cached_result(input_data, cache_dir)
        if cached is not None:
            return cached
        audio_path = path or self.get_audio_basename(input_data) + ".mp3"
        out = str(Path(cache_dir) / audio_path)
        for attempt in range(4):
            try:
                proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None
                asyncio.run(edge_tts.Communicate(input_text, self.voice, rate=self.rate, proxy=proxy).save(out))
                break
            except Exception as e:  # сеть иногда рвёт соединение
                if attempt == 3:
                    raise
                logger.warning(f"edge-tts: {e}, повтор")
        return {"input_text": text, "input_data": input_data, "original_audio": audio_path}


def make_speech_service(cache_dir: str | None = None) -> SpeechService:
    choice = os.environ.get("VOICE", "auto").lower()
    if choice == "auto":
        choice = "edge"
    kwargs = {"cache_dir": cache_dir} if cache_dir else {}
    if choice == "edge":
        return EdgeTTSService(**kwargs)
    if choice == "rhvoice":
        return RHVoiceService(**kwargs)
    if choice == "espeak":
        return EspeakService(**kwargs)
    if choice == "silent":
        return SilentService(**kwargs)
    if choice == "gtts":
        from manim_voiceover.services.gtts import GTTSService

        return GTTSService(lang="ru", **kwargs)
    raise ValueError(f"Неизвестный синтезатор VOICE={choice}")


# ---------------------------------------------------------------------------
# Базовая сцена
# ---------------------------------------------------------------------------


class NarratedScene(VoiceoverScene):
    """Сцена с озвучкой. В подклассе задать SCENE_ID = "1.1".

    Пример:
        with self.say("A") as t:
            self.play(Create(obj), run_time=t.duration * 0.5)
    """

    SCENE_ID: str = ""

    def setup(self):
        super().setup()
        self.set_speech_service(make_speech_service(cache_dir=str(ROOT / "media" / "voiceovers")))
        self.script = VOICEOVER[self.SCENE_ID]
        logger.info(f"Сцена {self.SCENE_ID}: {self.script['title']}")

    @contextmanager
    def say(self, mark: str = "0"):
        """Проиграть фразу с меткой mark; блок длится, пока звучит фраза."""
        with self.voiceover(text=self.script["lines"][mark]) as tracker:
            yield tracker

    def end_pause(self):
        """Стоп-кадр в конце сцены, длина из озвучки «(пауза N с)»."""
        self.wait(self.script["pause"])
