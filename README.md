# motion-promo

30-секундный проморолик команды, которая делает видео на заказ. В проекте есть оригинальные исходники по сценам и упрощённый аниматик для проверки композиции и ритма.

- [Смотреть черновой ролик](preview/motion-promo-blockout.mp4)
- [Посмотреть кадры шести сцен](preview/shot-board.png)
- [Карта проекта на 1 800 кадров с текстом озвучки](timeline.json)
- [Покадровый разбор референса](reference/reference-35s-breakdown.md)

## Blocking cut

- [Watch the 30-second blocking cut](preview/motion-promo-blocking-cut.mp4)
- [View the 16 edited beats](preview/blocking-cut-contact.png)
- [Clean studio plates and Blender scene](fragments/04-studio/blocking)
- [Clean product plates and Blender scene](fragments/03-visual/blocking)
- [Timing and plate references](timeline-blocking-cut.json)

The motion graphics use cobalt, periwinkle, and peach on a warm off-white background. The studio and product use plain gray primitive geometry for camera and staging. The four studio angles and two product angles are exported separately as clean 720×1280 PNGs. Use those as generation inputs and keep the colored graphics as edit layers.

To rebuild the current version, use Blender, Python with Pillow and NumPy, Inkscape, and FFmpeg.

```sh
blender -b --factory-startup -t 6 --python-exit-code 1 -P scripts/build_blocking_plates.py
python scripts/build_vectors.py
python scripts/render_reference_cut.py
```

## Предыдущая версия по референсу

- [Смотреть 30-секундный монтаж](preview/motion-promo-reference-cut.mp4)
- [Кадры шестнадцати монтажных блоков](preview/reference-cut-contact.png)
- [Монтаж по кадрам и ракурсам](timeline-reference-cut.json)
- [Схема камеры, света и цвета для вашей съёмки](fragments/04-studio/reference-cut/camera-and-light.md)
- [Редактируемая постановка света и ракурсов в Blender](fragments/04-studio/reference-cut/camera-light-rig.blend)
- [Творческий LUT для студии, Rec.709](fragments/04-studio/reference-cut/studio-rec709.cube)
- [Синтезированный музыкальный и шумовой слой WAV, 48 кГц](fragments/reference-cut-fx.wav)

Светлое вступление собрано из радиального подлёта, шкалы, прокрутки цифр, пролёта через сетку, циферблата и набора текста. Маски открывают студийный план. После парной перебивки с предметными карточками монтаж возвращается к разным крупностям студии. Последние секунды отданы цветовому сравнению и контакту.

Для оценки крупности и света использованы четыре сгенерированных фото двух условных участников. В черновике камера движется внутри этих изображений, а смены ракурсов заданы монтажом. Для финала снимите живые планы A, B и C и подставьте свою озвучку и контакт. Черновой таймлайн заменяется захватом DaVinci. В [предыдущем аниматике](preview/motion-promo-blockout.mp4) остаётся простой блокинг.

Пересборка этой версии требует Pillow, NumPy и FFmpeg. Рабочая геометрия кадров имеет размер 540×960, выходной MP4 масштабируется до 1080×1920. Рендер этой версии сохранён по ссылке выше. Сцена Blender пересобирается через `blender -b --factory-startup --python-exit-code 1 -P scripts/build_studio_rig.py`.

## Исходники

| Фрагмент | Время | Папка |
| --- | --- | --- |
| Оффер | 0–3 с | [Редактируемые титры и маркер](fragments/01-offer) |
| Идея и сценарий | 3–8 с | [Карточки с эскизом и курсор](fragments/02-idea) |
| ИИ-визуал | 8–12,5 с | [Blender, модель GLB и два предметных плана](fragments/03-visual) |
| Студия | 12,5–18,5 с | [Подписи, B-roll-рамки, таймлайн, плашка DaVinci и матт](fragments/04-studio) |
| Цвет и результат | 18,5–26 с | [Графика сравнения до/после](fragments/05-finish) |
| Контакт | 26–30 с | [Финальный титр и контактная плашка](fragments/06-contact) |

Монтаж вести на **1080×1920, 60.000 FPS**. Начальные кадры включены, конечные исключены. Черновой MP4 сделан в 540×960 при 60 FPS. В нём временный студийный план из Blender, условный таймлайн и плейсхолдер контакта. Озвучка и запись экрана добавляются при монтаже. Исходники графики и модели созданы для этого проекта.

Для студийной сцены положите вашу съёмку и захват экрана в локальную папку `local-footage/`. В публичный репозиторий они по умолчанию не попадут. Карта размещения [лежит рядом с графикой студии](fragments/04-studio/overlay-cues.json).

## Пересборка

Требуются Python 3 с Pillow, Blender 4.x, Inkscape, FFmpeg и шрифт Noto Sans. В Linux шрифт обычно входит в пакет `fonts-noto-core`. `MOTION_FONT_DIR` позволяет указать папку с файлами Noto Sans.

```sh
python scripts/build_vectors.py
blender -b --factory-startup --threads 5 --python-exit-code 1 -P scripts/build_clay.py
python scripts/render_animatic.py
```

SVG-слои можно использовать в браузере и Manim. Для переноса надписей в Manim преобразуйте текст в кривые либо возьмите готовые PNG. Для Three.js импортируйте `headphones.glb` через GLTFLoader, а для работы в Resolve используйте готовые прозрачные PNG. Векторные слои и 3D-модели можно редактировать независимо.
