# integral-lebega-animation

Анимированный ролик об интеграле Лебега (МОТВ, недели 12–14) на
[Manim Community](https://www.manim.community/) с русской озвучкой через
[manim-voiceover](https://github.com/ManimCommunity/manim-voiceover).
Стиль подсмотрен у [3b1b/manim](https://github.com/3b1b/manim).

Ролик идёт около 21 минуты, в нём 24 сцены в трёх частях: интеграл Лебега,
его свойства и связь с Риманом, предельный переход под интегралом.

## Сцены

Все 24 сцены сценария готовы в черновом качестве. Порядок склейки задаёт `scenes.txt`.

| Сцена | Класс | Файл |
|-------|-------|------|
| 0.1 Вступление | `Intro` | `part1.py` |
| 1.1 Два способа посчитать площадь | `TwoWays` | `part1.py` |
| 1.2 Где Риман ломается | `RiemannFails` | `part1.py` |
| 1.3 Простые функции | `SimpleFunctions` | `part1.py` |
| 1.4 Функция Дирихле по Лебегу | `DirichletLebesgue` | `part1.py` |
| 1.5 Интеграл по множеству и свойства | `SetIntegral` | `part1.py` |
| 1.6 Три последовательности | `ThreeSequences` | `part1.py` |
| 1.7 Расстояние в среднем | `MeanDistance` | `part1.py` |
| 1.8 Две леммы | `TwoLemmas` | `part1.py` |
| 1.9 Определение интеграла Лебега | `LebesgueDefinition` | `part1.py` |
| 2.1 Арифметика интегрируемых функций | `Arithmetic` | `part2.py` |
| 2.2 Абсолютная непрерывность | `AbsoluteContinuity` | `part2.py` |
| 2.3 Неравенство Чебышёва | `Chebyshev` | `part2.py` |
| 2.4 Нулевой интеграл | `ZeroIntegral` | `part2.py` |
| 2.5 Интегральное свойство | `IntegralProperty` | `part2.py` |
| 2.6 Риман и Лебег | `RiemannLebesgue` | `part2.py` |
| 3.1 Главный вопрос | `MainQuestion` | `part3.py` |
| 3.2 Сходимость в среднем | `MeanConvergence` | `part3.py` |
| 3.3 Теорема Лебега о мажорируемой сходимости | `Dominated` | `part3.py` |
| 3.4 Следствия теоремы Лебега | `Corollaries` | `part3.py` |
| 3.5 Теорема Леви | `Levi` | `part3.py` |
| 3.6 Почленное интегрирование рядов | `Series` | `part3.py` |
| 3.7 Лемма Фату | `Fatou` | `part3.py` |
| 3.8 Итог | `Summary` | `part3.py` |

Сценарий лежит в `docs/scenario.md`. В исходном документе обрезано около 14 ячеек таблиц (текст пропадал на символе «|»), эти места восстановлены по тексту озвучки.

## Устройство

```
lebesgue/common.py     цвета, LaTeX с кириллицей, оси, ступеньки, башни, счётчики, карточки
lebesgue/narration.py  чтение voiceover.txt, синтезаторы речи, базовый класс NarratedScene
voiceover.txt          текст диктора по сценам и меткам [0], [A], [B], ...
part1.py               сцены 0.1, 1.1–1.9
part2.py               сцены 2.1–2.6
part3.py               сцены 3.1–3.8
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
| `edge` | нейроголоса Microsoft Edge (`edge-tts`), нужен интернет. По умолчанию. Голос задаёт `EDGE_VOICE` (`ru-RU-DmitryNeural` или `ru-RU-SvetlanaNeural`), темп `EDGE_RATE` (по умолчанию `+10%`) |
| `gtts` | Google TTS, нужен интернет |
| `rhvoice` | RHVoice, офлайн. Голос задаёт `RHVOICE_VOICE` (по умолчанию `aleksandr-hq`; есть `anna`, `elena`, `irina`, `mikhail` и др.) |
| `espeak` | eSpeak NG, офлайн, самый роботизированный |
| `silent` | тишина по темпу 2,1 слова в секунду, для проверки картинки |

```bash
VOICE=edge EDGE_VOICE=ru-RU-SvetlanaNeural manim -ql part1.py Intro
```

Свой голос потом подключается через `RecorderService` из manim-voiceover:
сцены и метки менять не придётся.
