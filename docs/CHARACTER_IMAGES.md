# Character Animation Image Guide

Ari's character widget animates sequences of PNG files using the naming rules below. These rules apply even as the tray menu and settings UI expand.

## 1. Image file rules

- **Format:** PNG with a transparent background.
- **Naming:** `{action}{frameNumber}.png` (for example, `idle1.png`, `idle2.png`).
- **Location:** `VoiceCommand/images/`.

## 2. Required images: basic actions

| Action prefix | Recommended frames | When it appears |
| --- | ---: | --- |
| `idle` | 10 | Standing still (the default) |
| `walk` | 10 | Walking along the floor |
| `drag` | 10 | Being dragged with the mouse |
| `fall` | 10 | Falling through the air |
| `sit` | 10 | Sitting on the floor |

## 3. Recommended images: special actions

If these images are missing, Ari falls back to `idle` or `sit`.

| Action prefix | Recommended frames | When it appears |
| --- | ---: | --- |
| `surprised` | 2 | Surprise or anger |
| `sleep` | 4 | Calm, worry, or nighttime |
| `climb` | 6 | Climbing a wall |
| `ceiling` | 4 | Hanging from the ceiling |

## 4. Emotion animations

Emotion affects the animation and speaking style. The character's speech bubble does not add an emoji overlay or prepend an emotion emoji.

| Emotion | Animation |
| --- | --- |
| Joy | Walk, or idle with a jump |
| Sad | Sit or sleep |
| Angry | Surprised |
| Surprised | Surprised |
| Calm | Idle or sit |
| Shy | Sit or idle |
| Excited | Walk, or idle with a jump |
| Serious | Sit |
| Worried | Sit or idle |

## 5. Drawing tips

- **Direction:** Draw the character facing right. Ari flips the frame when moving left.
- **Size:** Use a 200 × 200 px canvas. Ari displays the source artwork at its original size by default.
- **Alignment:** Put the character's feet or seated base at the bottom of the canvas in every frame. Align shorter poses such as sitting to the same bottom edge.

## 6. Display size and floor position

Open **Settings → Device Settings → Character Display Settings**. The sliders update the character immediately; canceling restores the previous values.

| Setting | Range | Default | Effect |
| --- | --- | --- | --- |
| Size | 30% to 300% | 100% | Move right for a larger character. |
| Floor Position | −200 to +200 px | +4 px | Move left to raise the character, right to lower it. |

When blank space at the bottom of a custom image makes the character appear to float, move the floor slider right. If the character is partly hidden behind the taskbar, move it left. **Reset to Defaults** resets both sliders.
