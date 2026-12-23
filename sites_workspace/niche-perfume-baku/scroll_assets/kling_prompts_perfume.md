# Émeraude Privé Baku | Oud & Fig

Флакон в ролике представляет вымышленную композицию Oud & Fig. В каталоге шесть отдельных ароматов. Слева оставьте место для текста сайта.

## 01 / Start frame · ChatGPT Images

```text
Create a photorealistic luxury fragrance campaign still, landscape 16:9, 1920 x 1080. A single unbranded perfume bottle rests on a rough slab of charcoal basalt. Place its vertical axis at 69% of image width. Its thick glass foot touches the stone at 84% of frame height. The cap top sits at 30%, leaving room above for a later lift. Reserve the left 42% as uninterrupted dark emerald negative space (#061812), free of objects and highlights.

Design a squat rectangular flacon in heavy clear optical glass, softly bevelled corners, broad flat shoulders, an extra-thick polished base and a short neck. Fill it two thirds with transparent amber perfume. A single brushed gold cylindrical cap with a narrow polished lower rim hides the spray pump. Show the front and a sliver of the right side. Camera locked at shoulder height, 85 mm product lens, f/8. A narrow warm strip light behind camera-right traces the glass edges and gold rim. A tall diffused softbox on the left draws one soft vertical reflection. Keep the basalt grain and contact shadow crisp. Deep emerald studio backdrop fading to near-black. No lettering, labels, logos, props, ingredients, smoke, hands or watermarks.
```

## 02 / End frame · ChatGPT Images

Загрузите первый кадр для редактирования. Если доступна маска, выделите крышку, горлышко и зоны будущих деталей. Оставьте контур корпуса и камень вне маски.

```text
Edit the supplied start image into a precise zero-gravity exploded product photograph. Keep the original 16:9 canvas. Preserve the exact lens, perspective, exposure, reflections on the glass, backdrop, basalt texture and left 42% copy space. Keep the original glass body intact. Lift the entire body vertically by 3% of frame height, placing its bottom at 81%. Leave a narrow air gap and a soft shadow directly below. Preserve the amber fill level relative to the glass.

Separate the original brushed gold cap and one complete gold atomizer assembly from the open glass neck. All three components share the original x=69% axis. Position the top of the cap at y=7%, the spray head at y=23%, and the open neck near y=37%. The nozzle faces camera-left. A transparent dip tube runs from the pump straight down into the neck. Show clean air gaps between metal parts. Each component appears exactly once.

Suspend a single cut half of a ripe black fig at x=51%, y=48%, its violet skin framing a ruby seed pattern. Float a few fine crimson saffron threads at x=84%, y=32%, two resinous oud wood chips at x=86%, y=65% and three pinhead drops of amber oil at x=52%, y=68%. Give the oil a sharp gold glint. Keep every ingredient clear of the silhouette. Freeze all motion in sharp focus. No shards, extra bottle, lettering, labels, mist or splashes.
```

## 03 / Kling AI · Start Frame → End Frame

Задайте первый и второй кадры как начало и конец одного клипа. Длительность 5 секунд, формат 16:9. Отключите движение камеры.

```text
One continuous five-second cinematic product shot. Start exactly on the supplied first frame and settle precisely into the supplied last frame. Lock the camera and lighting throughout. Animate the existing bottle as rigid mechanical parts moving in slow weightlessness. Follow a single smooth ease-in and ease-out curve without overshoot.

0.00 to 1.75 s: The gold cap rises vertically on the neck axis. A black fig half drifts gently into view from behind the left shoulder. The glass stays on the basalt.
1.75 to 3.50 s: The atomizer lifts straight out of the neck below the cap. Its clear dip tube stays aligned. Fine saffron threads glide out from behind the right shoulder, unfurling slightly. The cap slows into its final position.
3.50 to 4.85 s: Lift the entire glass body a few centimetres above the stone. Its contact shadow softens. Oud chips slide into view at lower right and amber oil beads emerge at lower left. Keep the liquid surface level. Decelerate every element into its reference position.
4.85 to 5.00 s: Hold the exact end composition.

Preserve the original glass contour, bevels, wall thickness, gold finish and part count in every frame. Keep reflections temporally stable and the left 42% empty. No flicker, camera shake, zoom, cuts, focus breathing, exposure shifts, wobble, stretching, melting, shattering, duplication, sudden appearances, text or motion blur.
```

## Проверка перед нарезкой

Сравните кадры на 0, 1,75, 3,5 и 5 секундах. Проверьте ось распылителя, форму стекла и свободное поле слева. При линейной прокрутке эти точки совпадут с фазами JSON. Для N кадров используйте индекс `Math.round(progress * (N - 1))`, где progress изменяется от 0 до 1. Текст и кнопку выводите поверх canvas средствами HTML.
