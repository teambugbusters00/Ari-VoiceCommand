# Theme Customization Guide

Ari themes apply to Settings, the text chat, and the Skills Manager (`SkillsDialog`, introduced in April 2026).

## Option 1: Use the palette editor (recommended)

Open **Settings → Device Settings → Edit Palette**.

- Enter a `#RRGGBB` value next to a swatch or select **Choose** to open the color picker.
- Changes appear immediately in the Settings preview.
- **Save as Theme** writes a custom theme you can select from the preset list later.
- **Reset Preset** restores the selected preset's colors.
- **Edit JSON** lets you edit the entire palette as JSON.

## Option 2: Edit theme JSON directly

### Font attribution

The example uses [DNFBitBitv2 from Nexon](https://df.nexon.com/data/font/dnfbitbitv2). Check its license before sharing or distributing a theme that uses it.

### Theme file locations

After you run the Windows executable once, Ari creates the default theme JSON in `%AppData%\Ari\theme`.

If you run the source with `VoiceCommand\.venv\Scripts\python.exe VoiceCommand\Main.py`, themes are in `VoiceCommand\.ari_runtime\theme`. The repository's defaults are in `VoiceCommand/theme`.

### Editing a theme

1. Open the theme folder for your installation.
2. Copy `default.json` to a new file such as `my_theme.json`.
3. Edit the new file in a text editor.
4. Select the theme in Settings. It takes effect immediately, including in panels that are already open, such as the Skills Manager.

### JSON color keys

```json
{
  "name": "My Theme",
  "font_family": "DNFBitBitv2",
  "font_scale": 1.0,
  "colors": {
    "primary":        "#4a90e2",
    "primary_dark":   "#357abd",
    "accent":         "#ff7b54",
    "success":        "#27ae60",
    "warning":        "#f39c12",
    "danger":         "#e74c3c",
    "muted":          "#95a5a6",
    "text_primary":   "#ecf0f1",
    "text_secondary": "#bdc3c7",
    "text_panel":     "#a0a0a0",
    "bg_main":        "#1a1a2e",
    "bg_panel":       "#16213e",
    "bg_white":       "#0f3460",
    "bg_input":       "#1e2a45",
    "bg_chat_user":   "#2c3e50",
    "bg_chat_aari":   "#1a252f",
    "border_light":   "#2c3e50",
    "border_div":     "#34495e",
    "border_input":   "#3d5166",
    "border_card":    "#2c3e50",
    "titlebar":       "#0d1117",
    "bg_suggestion":  "#1e2a45",
    "bg_chip_primary":"#2c3e50",
    "bg_chip_warn":   "#3d2c1e"
  }
}
```

## Notes

- Invalid JSON causes Ari to fall back to the default theme.
- Use `#RRGGBB` colors. Some widgets do not accept `rgba()`.
- Theme changes affect the UI only. They do not restart the speech engine or TTS workers.
- If a change does not appear immediately, reselect your theme in Settings.
