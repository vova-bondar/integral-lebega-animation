# integral-lebega-animation

Анимированный ролик об интеграле Лебега (МОТВ, недели 12–14) на
[Manim Community](https://www.manim.community/) с русской озвучкой через
[manim-voiceover](https://github.com/ManimCommunity/manim-voiceover).
Стиль подсмотрен у [3b1b/manim](https://github.com/3b1b/manim).

Ролик идёт около 21 минуты, в нём 24 сцены в трёх частях: интеграл Лебега,
его свойства и связь с Риманом, предельный переход под интегралом.

## Что готово

| Сцена | Класс | Файл |
|-------|-------|------|
| 0.1 Вступление | `Intro` | `part1.py` |
| 1.1 Два способа посчитать площадь | `TwoWays` | `part1.py` |

Остальные сцены добавляются по одной, порядок склейки задаёт `scenes.txt`.

## Устройство

```
lebesgue/common.py     цвета, LaTeX с кириллицей, оси, ступеньки, башни, счётчики, карточки
lebesgue/narration.py  чтение voiceover.txt, синтезаторы речи, базовый класс NarratedScene
voiceover.txt          текст диктора по сценам и меткам [0], [A], [B], ...
part1.py               сцены 0.1, 1.1–1.9
part2.py               сцены 2.1–2.6 (будет)
part3.py               сцены 3.1–3.8 (будет)
scenes.txt             порядок сцен для склейки
render.sh              рендер всех сцен и склейка в один файл
```

**Синхронизация.** Каждая фраза между двумя метками озвучки синтезируется
отдельно, и анимации строки [B] из сценария стоят внутри блока
`with self.say("B")`. Блок длится, пока звучит фраза, поэтому анимация
начинается на нужном слове при любой скорости голоса. Чтобы поправить
текст, достаточно отредактировать `voiceover.txt`: звук пересинтезируется
сам, а старые куски берутся из кэша `media/voiceovers`.

**Цвета.** За каждым цветом закреплён один смысл: синий для f, жёлтый для
множеств, бирюзовый для простых функций, красный для башен и полосок, зелёный
для мажоранты, фиолетовый и оранжевый для нижних и верхних объектов, золотой
для расстояния в среднем. Константы `C_*` лежат в `lebesgue/common.py`.

## Установка

Нужны Python 3.10+, FFmpeg, LaTeX с русским языком и библиотеки Cairo/Pango.

macOS:

```bash
brew install ffmpeg pango pkg-config
brew install --cask mactex-no-gui   # или BasicTeX + пакеты cyrillic, babel-russian, cm-super
```

Ubuntu/Debian:

```bash
sudo apt install ffmpeg libcairo2-dev libpango1.0-dev pkg-config \
  texlive-latex-extra texlive-fonts-recommended texlive-lang-cyrillic cm-super dvisvgm
# офлайн-голос (по желанию):
sudo apt install rhvoice rhvoice-russian
```

Python:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Рендер

```bash
manim -ql part1.py TwoWays     # одна сцена, черновик 480p
./render.sh                    # все сцены из scenes.txt одним файлом, 480p
./render.sh -qh                # 1080p
```

Готовые клипы лежат в `media/videos/<файл>/<качество>/`, склейка в `media/lebesgue_<качество>.mp4`.

## Голос

Синтезатор выбирается переменной `VOICE`:

| `VOICE` | Что это |
|---------|---------|
| `gtts` | Google TTS, нужен интернет. По умолчанию, если не установлен RHVoice |
| `rhvoice` | RHVoice, офлайн. Голос задаёт `RHVOICE_VOICE` (по умолчанию `aleksandr-hq`; есть `anna`, `elena`, `irina`, `mikhail` и др.) |
| `espeak` | eSpeak NG, офлайн, самый роботизированный |
| `silent` | тишина по темпу 2,1 слова в секунду, для проверки картинки |

```bash
VOICE=gtts manim -ql part1.py Intro
```

Свой голос потом подключается через `RecorderService` из manim-voiceover:
сцены и метки менять не придётся.
