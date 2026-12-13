# integral-lebega-animation

Ролик об интеграле Лебега по МОТВ, недели 12–14. Анимация сделана на
[Manim Community](https://www.manim.community/), русская озвучка подключена через
[manim-voiceover](https://github.com/ManimCommunity/manim-voiceover), а стиль я подсматривал у
[3b1b/manim](https://github.com/3b1b/manim).

Ролик идёт около 21 минуты. В нём 24 сцены в трёх частях: сам интеграл Лебега,
его свойства и связь с Риманом, предельный переход под интегралом.

## Сцены

Готовы все 24 сцены сценария, пока в черновом качестве. В каком порядке их склеивать, написано в `scenes.txt`.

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

Сценарий лежит в `docs/scenario.md`. Около 14 ячеек в его таблицах обрываются на символе «|», и эти места я дописал по тексту озвучки.

## Как устроен код

```
lebesgue/common.py     цвета, LaTeX с кириллицей и всё, что повторяется в сценах
lebesgue/narration.py  текст озвучки, голоса и базовая сцена NarratedScene
voiceover.txt          текст диктора по сценам и меткам [0], [A], [B], ...
part1.py               сцены 0.1, 1.1–1.9
part2.py               сцены 2.1–2.6
part3.py               сцены 3.1–3.8
scenes.txt             порядок сцен для склейки
render.sh              рендер всех сцен в один файл
```

Каждая фраза между двумя метками озвучки синтезируется отдельным куском.
Анимации из строки [B] сценария лежат внутри блока `with self.say("B")`, и этот
блок длится ровно столько, сколько звучит фраза. Поэтому анимация начинается на
своей фразе при любой скорости голоса. Если поменять текст в `voiceover.txt`,
изменённые фразы озвучатся заново, остальные возьмутся из кэша `media/voiceovers`.

У каждого цвета один смысл на весь ролик. Синий означает функцию f, жёлтый
множества, бирюзовый простые функции, красный башни и полоски, зелёный
мажоранту. Фиолетовым и оранжевым нарисованы нижние и верхние объекты, золотым
расстояние в среднем. Константы `C_*` лежат в `lebesgue/common.py`.

## Установка

Нужны Python 3.10 или новее, FFmpeg, LaTeX с русским языком и библиотеки Cairo и Pango.

На macOS:

```bash
brew install ffmpeg pango pkg-config
brew install --cask mactex-no-gui
```

Вместо MacTeX подойдёт BasicTeX, если доставить пакеты cyrillic, babel-russian и cm-super.

На Ubuntu или Debian:

```bash
sudo apt install ffmpeg libcairo2-dev libpango1.0-dev pkg-config \
  texlive-latex-extra texlive-fonts-recommended texlive-lang-cyrillic cm-super dvisvgm
```

Для офлайн-голоса можно ещё поставить `rhvoice` и `rhvoice-russian`.

Python-зависимости:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Рендер

Одна сцена в черновом 480p:

```bash
manim -ql part1.py TwoWays
```

Весь ролик одним файлом, в 480p или в 1080p:

```bash
./render.sh
./render.sh -qh
```

Клипы сцен появятся в `media/videos/<файл>/<качество>/`, склеенный ролик в `media/lebesgue_<качество>.mp4`.

## Голос

Голос выбирается переменной `VOICE`:

| `VOICE` | Что это |
|---------|---------|
| `edge` | нейроголоса Microsoft Edge через `edge-tts`, нужен интернет. Стоит по умолчанию. Голос меняется в `EDGE_VOICE` (`ru-RU-DmitryNeural` или `ru-RU-SvetlanaNeural`), темп в `EDGE_RATE` (сейчас `+10%`) |
| `gtts` | Google TTS, тоже через интернет |
| `rhvoice` | RHVoice без интернета. Голос задаёт `RHVOICE_VOICE`, по умолчанию `aleksandr-hq`, ещё есть `anna`, `elena`, `irina`, `mikhail` |
| `silent` | тишина длиной в фразу при темпе 2,1 слова в секунду, чтобы быстро проверить картинку |

```bash
VOICE=edge EDGE_VOICE=ru-RU-SvetlanaNeural manim -ql part1.py Intro
```

Свой голос потом можно записать через `RecorderService` из manim-voiceover, сцены и метки при этом менять не нужно.
