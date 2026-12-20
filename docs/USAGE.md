# Ari Usage Guide

This guide covers the original Ari desktop application: installation, voice and text settings, optional local models, and advanced configuration. The standalone Ari Preview is a separate, smaller build and does not include the original application's full automation or plugin features.

## 1. Launching Ari

Install the standard dependencies and start the app from the `VoiceCommand` directory:

```bat
cd VoiceCommand
setup.bat
Ari.vbs
```

For a command-line installation, run `py -3.11 install_dependencies.py` instead of `setup.bat`. Launch with `Ari.vbs` to avoid a console window. Use `Ari.bat` only when diagnosing startup errors. If the VBS launcher fails, its dialog includes the end of `VoiceCommand/.ari_runtime/launcher_error.log`. Starting Ari twice opens the existing character window rather than starting a second instance.

Text chat works without a microphone. Use **Device Settings → Microphone and Speaker Diagnostics** to check the input level and record and play a three-second sample. Speech Recognition, AI Settings, and TTS Settings also provide separate input, provider connection, and output tests. If the microphone is disconnected at startup, Ari retries the saved device at increasing intervals, from 5 to 60 seconds. Reconnecting should not require restarting the app.

### Checking for updates

The bottom of Settings shows the installed version and commit. Release versions check for updates once daily by default. Under **About and Updates**, you can turn off checks (`update_check_enabled`), check manually, or skip a version. Ari links to release details but does not install updates automatically. It announces the installed version once after an update and clears a pending notice when its version is no newer than the running build.

Set `update_channel` to `beta` in `ari_settings.json` to see prereleases. The beta channel still shows newer stable builds and ignores prereleases older than a skipped stable version.

After installation, run the repository validation once if you want to check your setup:

```bat
.venv\Scripts\python.exe validate_repo.py
```

### Optional dependencies

Screen text verification uses OCR. Install EasyOCR, or use pytesseract with a separate Tesseract installation:

```bat
.venv\Scripts\python.exe -m pip install "easyocr>=1.7.0"
.venv\Scripts\python.exe -m pip install "pytesseract>=0.3.10"
```

The project requires `numpy<2`; retain that constraint when installing optional packages. Semantic strategy search uses a local ONNX embedder downloaded the first time you use it. For the optional remote embedding mode and what it sends, see [Credential Storage](./CREDENTIALS.md).

### Virtual environments

- `.venv`: main app and general optional dependencies.
- `.venv-tts`: CosyVoice3 dependencies, including its CUDA-enabled PyTorch.

The two environments prevent dependency version conflicts. Use `setup.bat --with-tts` if you want CosyVoice3 during setup.

## 2. First-time setup

1. Start Ari and right-click its tray icon to open Settings. Long tabs can be scrolled when the window is small.
2. If needed, go to **TTS Settings → Local Install** to install Ollama or CosyVoice3.
3. Choose your AI model, TTS engine, and theme.
4. Activate voice input with your wake word or open **Text Chat** from the tray.
5. For a source run with `.venv\Scripts\python.exe Main.py`, settings, memory, and schedules are in `VoiceCommand/.ari_runtime/`. Builds produced by `build_exe.py` use `%AppData%/Ari/`. Migration from an older launch folder also brings over `fact_suggestions.json`, `mood_state.json`, and `strategy_embeddings.npy`.
6. Source and test runs look first for `VoiceCommand/.ari_runtime/reference.wav` and then `VoiceCommand/reference.wav`. The built app looks in `%AppData%/Ari/reference.wav` before using the bundled file.

### 2-1. Character widget plugins

Marketplace plugins can add affinity indicators, foreground-app reactions, system-monitor overlays, birthday or special-date events, and bubble history or custom messages. Plugins are separate from the main repository. Put trusted ZIP packages in `%AppData%\Ari\plugins` for a built app or `VoiceCommand\.ari_runtime\plugins` for a source run. Installed plugins may add tray or character menu items and voice commands.

### 2-2. Voice input and stopping playback

- Change wake words and activation settings under **Device Settings → Speech Recognition Settings**. You can say the wake word and request in the same utterance.
- The default global voice shortcut is `Ctrl+Alt+Space` in push-to-talk mode (`push_to_talk`). Set `voice_activation_hotkey` and `voice_activation_mode` to change the shortcut or switch to press-once activation.
- Click the character briefly to listen for one utterance, or hold the click to keep listening.
- Choose Google STT for online recognition or Whisper for offline recognition. Whisper defaults to `small`; download its model from the same settings screen.
- Ari waits up to 5 seconds for speech to begin and records an utterance for up to 15 seconds. If it recognizes the same phrase again within 2 seconds, it suppresses the duplicate and explains why in a speech bubble.
- Automatic microphone sensitivity is off by default. Try a lower manual sensitivity setting if quiet speech is missed; increase it gradually if background noise prevents Ari from detecting the end of an utterance. Invalid or saved values below 1 reset to 300.
- **Agent → Fast Local Processing** handles basic requests such as asking the time without an AI call. It is enabled by default. The local decision model loads on the first command unless you choose **Reload Model**.
- While listening for the wake word, Ari filters silence and likely non-speech before calling STT. Actual results depend on the selected device and room noise.
- To cancel generation and playback, press **Esc** in text chat, use the tray's stop action, click the speaking character, or press the voice shortcut.

### 2-3. Activity reactions

Under **Settings → Activity Reactions**, configure reactions to leaving or returning, screen locking, Do Not Disturb or fullscreen mode, app category, game mode, and extended IDE use. App-category reactions and automatic game mode are off by default. If activity context goes to the language model, Ari sends the category and elapsed time, not window titles or process names. While game mode is active, Ari uses Edge TTS without changing the saved setting. It can wait up to 30 seconds for the previous local TTS worker to clean up before restoring it.

## 3. Text Chat

- You can chat and request supported tasks without using a microphone.
- The **Memory Status** panel shows recent topics, suggested commands, and a summary of preferences.
- Smart Assistant mode makes Ari more likely to use its available tools for complex requests. It is not a master switch for the agent engine; explicit multi-step requests may still use tools when it is off.
- Answers and execution steps wrap within the chat window. Long suggested commands are shortened and their full text appears in a tooltip.
- The desktop speech bubble stays above the visible character frame and within the screen. It shows up to eight recent lines without Markdown markers or added emotion emojis. The cleanup preserves meaningful trailing punctuation.
- Tool-assisted responses can stream in sequence. Speech may start once a sentence is ready rather than waiting for the complete answer. Stopping the response cancels pending speech too.

## 3-1. Scheduled tasks

The task manager and side panel wrap long task names, schedules, descriptions, and results. If the schedule is full, Ari clears completed one-time tasks, not paused tasks. If the schedule file cannot be read, Ari keeps a copy with a `.corrupt-` suffix and starts with an empty list.

## 4. Agent Skills and MCP

### 4-1. Where to manage skills

Open **Manage Skills** from the tray or go to **Settings → Extensions → Agent Skills**. Both open the same list.

### 4-2. Supported formats

Skills can be installed from a local `SKILL.md`, a GitHub source path, or an HTTPS address for a `SKILL.md` or downloadable ZIP. Ari keeps installed skills, their descriptions, origins, and enabled states in the runtime `skills/` folder. Only use sources you trust.

### 4-3. MCP skills

Ari recognizes a skill with an HTTPS `/mcp` endpoint as an MCP skill. If a request matches its keywords, Ari adds the skill and MCP guidance to the model context and uses its registered MCP connector. The endpoint must be publicly reachable over HTTPS. Private and loopback addresses are rejected, redirects are checked again, and responses are capped at 10 MB. See [Advanced Agent Guide](./AGENT_ADVANCED.md) for network access limits.

### 4-4. Metadata and localization

Set these fields in the skill's `SKILL.md` frontmatter:

- `skill_type`: `prompt_only`, `search`, `script`, or `mcp`.
- `triggers_ko`, `triggers_en`, `triggers_ja`: localized matching keywords.
- `description_ko`, `description_en`, `description_ja`: localized descriptions.
- `search_query_template_ko`, `search_query_template_en`, `search_query_template_ja`: localized templates for live searches.

For example:

```yaml
skill_type: search
triggers_en:
  - match results
  - standings
description_en: Retrieve match results and standings for a league.
search_query_template_en: LCK {date} match results
```

When metadata is absent, Ari can fall back to the skill's name and description. Explicit localized keywords and descriptions improve matching. Search skills prioritize live web search when relevant; script skills can route to the task runner.

### 4-5. Skills Manager actions

View installed skills and their `SKILL.md` previews, look for the `[MCP]` badge, toggle skills, update from a linked source, or remove entries. The window stays open during updates. If an update is interrupted, Ari restores the previous state on the next launch, preserving enabled settings.

### 4-6. Skills vs. plugins

**Plugins** add runtime code and capabilities. **Skills** give the model reusable instructions and can include scripts or links to MCP tools. Neither should be installed from an untrusted source.

## 5. System controls and timers

### Shutdown, restart, and cancel

`Shut down my computer` or `Restart my computer` starts a 10-second countdown. You can ask for a delay such as five minutes, a compound delay such as one hour and thirty minutes, or a clock time. `Cancel the shutdown` cancels any pending shutdown. Negated or informational phrases such as `Do not restart` or `How do I shut down?` do not trigger a power action. A model response mentioning shutdown does not cause it unless the user requested it.

### Timers and alarms

Examples: `Set a 10-minute timer`, `Set a timer for 1 minute 30 seconds`, `Cancel the timer`, and `How much time is left?`. The parser supports English, Korean, and Japanese time units, including mixed-language durations.

## 6. Scheduling examples

- Remind me in five minutes.
- Open Notepad at 11:00.
- Remind me to organize my report at 11:30.
- Give me the weather every morning at 9:00.
- Show my scheduled tasks.
- Cancel a scheduled task by its ID.

## 7. Everyday automation examples

For your own files and machine, examples include creating a sample folder on the Desktop, opening `https://example.com`, or saving a report from a CSV you provide. For exact matches to supported service names such as Google, YouTube, GitHub, Gmail, or Naver, Ari can open the website in your browser when it cannot find an installed app. If an open action fails, Ari reports the error instead of claiming success.

## 7-1. Execution, recovery, and learning

The original app records step outcomes so it can learn from repetitive tasks and attempt recovery. It can back up files before an overwrite and use recent failures to plan a retry. Approve optional dependencies or capabilities only when you recognize and trust them. Routine file and app tasks may stabilize sooner than GUI workflows; the original learning guide describes 0–50, 50–200, and 200+ run ranges as rough stages, not accuracy guarantees.

## 7-2. What to observe in the improvement loop

After a failed plan, `ReflectionEngine` can produce a lesson and avoidance pattern for a retry. A successful first attempt can move reflection to the background and add lessons to `StrategyMemory`. Skill matching considers triggers, context tags, and semantic similarity; equivalent requests need not use identical words. Failed Python skill compilation is recorded instead of retried indefinitely under the same conditions.

## 7-3. Weekly improvement report

The report lists success rates and recurring failure patterns, component activation counts, success rates when each component ran, new skill counts, completed Python compilations, and estimated tokens spent on the improvement loop. These measurements help you assess whether reuse is improving or adding overhead.

## 7-4. Reviewing a reversible sample task

Try a new folder with a short Markdown report based on sample files you own. Check that the expected folder and report exist, that any verification summary matches what happened, and that a repeat run preserves the prior version before replacing an existing report.

## 8. Local TTS with CosyVoice3

CosyVoice3 initializes in the background and reuses its worker. Stopping a response does not reload the model. Responses of up to 15 characters use three ODE steps, which the original project estimates can save about 200 ms. Change engine settings, not the theme, to tune quality and latency.

- Streaming replies can begin TTS before the whole answer is ready. Edge TTS synthesizes the next sentence during playback and reuses fixed phrases. Very short sentences may be grouped to avoid repeated requests.
- Fish Audio starts playback from the first 44.1 kHz PCM chunk. The original ElevenLabs integration starts receiving audio from `/stream` with `pcm_24000`; availability depends on the provider and account.
- A common volume setting applies to CosyVoice3, Edge, OpenAI, OpenAI-compatible, ElevenLabs, and Fish Audio.
- Non-audio responses are treated as errors. Ari reports playback failures once until playback next succeeds and redacts API keys in logs.
- Wake-word listening pauses during playback and briefly afterward so Ari does not mistake its own audio for a wake word.
- The reference WAV lookup order is listed under [First-time setup](#2-first-time-setup). If using reference audio you are authorized to use, an explicit **Reference WAV** overrides it. CosyVoice and compatible servers can also use a reference transcript.
- Supported TTS engines can adapt delivery to the response's tone. `tts_emotion_enabled` defaults to `true` and can be turned off in TTS Settings.

### Additional TTS providers

- **OpenAI-compatible TTS:** enter the server's `/v1` URL, model, and voice. Optional extensions depend on the server and model.
- **ElevenLabs:** use your own provider key and a voice you own or are authorized to use. The settings can load available models and voices. `eleven_v3` supports emotion tags. Plan, voice-slot, and verification limits are set by ElevenLabs.
- **OpenAI TTS:** custom voice IDs require an approved organization.

### Installing CosyVoice3

```bat
.venv\Scripts\python.exe install_cosyvoice.py
.venv\Scripts\python.exe install_cosyvoice.py --dir "D:\MyApps\CosyVoice"
```

The default install location is `%USERPROFILE%\CosyVoice`. Windows requires 64-bit Python 3.10 or 3.11 for these dependencies; Python 3.12 or newer does not work for this installer. You can install a compatible version alongside existing Python installations. The installer creates `.venv-tts` and installs dependencies there. The UI installer checks the Python launcher, PATH, and standard installation folders, preferring 3.11 to 3.10.

Alternatively use **TTS Settings → Local Install → Install CosyVoice**. Then pick **Local (CosyVoice3)** as the TTS engine and configure or auto-detect the installation folder.

## 9. Running Ollama locally

1. Install through **TTS Settings → Local Install → Install Ollama / Download Model**, or use the official [Ollama installer](https://ollama.com).
2. If you did not use the app installer, download a model with `ollama pull llama3.2` or `ollama pull qwen2.5`.
3. In **AI Settings**, select **Ollama (Local LLM)** and enter the model ID, such as `qwen2.5`.
4. Leave the default endpoint `http://localhost:11434/v1` unless your installation uses a different one.
5. Save. Model download requires connectivity; local inference does not require a remote API key.

The script also supports `.venv\Scripts\python.exe install_ollama.py --models llama3.2:3b qwen3:4b`. Recommended hardware: at least 8 GB RAM and optionally a GPU with at least 4 GB VRAM.

## 10. NVIDIA NIM

1. Obtain an `nvapi-...` API key from [NVIDIA Build](https://build.nvidia.com).
2. Select **NVIDIA NIM** in AI Settings, enter the key, and save.
3. The default model is `nvidia/nemotron-3-ultra-550b-a55b`. To use another model, enter the exact model ID from the NIM catalog.
4. For models such as the Nemotron 3 family, Ari requests that reasoning traces be disabled so they do not appear in chat or speech.

## 10-1. Adding an OpenAI-compatible provider

Use **AI Settings → Custom OpenAI-Compatible Providers → Add Provider** for servers such as LM Studio, vLLM, or an internal gateway you trust. Enter a label and base URL (for example, `http://localhost:1234/v1`). Use HTTP or HTTPS and omit credentials, query strings, and fragments from the URL. For remote servers, prefer HTTPS.

Set the model and API key and use **Validate** to test the connection. Leave the key blank only for a local server that does not require one. The provider becomes available for the default, planning, and execution roles. Changes apply in the background to the next conversation.

Keys are encrypted rather than written to the settings JSON. Removing a provider removes its key and resets the default provider to Groq or the planning/execution role to **Same as default** where applicable. **Remove unused API keys** deletes orphaned keys after confirmation. See [Credential Storage](./CREDENTIALS.md).

## 11. Voice memory commands

Ask what work you do often, what you said last time, which skills are available, or what Ari knows about you. You can ask to disable a skill, clean up low-confidence memory, explicitly remember a non-sensitive preference, or forget a stored preference. Ari identifies the scope of matching records and asks for confirmation before deleting.

Memory search includes facts, conversations, and daily summaries across supported languages. External tool results do not automatically rewrite saved memory. Forgetting a fact also updates the index and removes matching conversation excerpts, summaries, and preference values. English alphanumeric values are matched on word boundaries, and single-character values remove only the fact. If cleanup fails, Ari retains the original record so you can retry. Rebuilding the index preserves conversations and daily summaries. User statistics are stored in `user_context.json`; the original `user_profile.json` is read for migration.

Fact and preference suggestions are not saved automatically. Review them in **Text Chat → Memory → Suggestions**. `fact_extraction_suggestions_enabled` defaults to `true` and can be turned off under **AI Settings**.

## 12. Language and internationalization

In **Device Settings → Language**, choose a language and save; UI and voice changes take effect on the next start. The original interface's translations include English, Korean, and Japanese. Language selection also affects the system and planning prompts and the default Edge TTS voice. Structured summary templates can still use canonical Korean labels internally. The separate Ari Preview offers Hindi and English.

### Maintaining translations

1. Wrap user-facing strings in `_()` inside functions or methods.
2. Update `VoiceCommand/i18n/locales/ko|en|ja/LC_MESSAGES/ari.po`.
3. Use `VoiceCommand/scripts/extract_strings.py` to check for missing strings.
4. Run `VoiceCommand/scripts/compile_po.py` to rebuild the `.mo` catalogs.

## 13. Plugins

The original app discovers single Python files and ZIP plugins in `%AppData%\Ari\plugins`. It asks for permission before running an unfamiliar file and automatically reloads only an unchanged approved file. View status under **Settings → Extensions**. Plugins run with Ari's permissions and are not sandboxed by default, so approve only code you trust. The marketplace distributes ZIP packages separately from the main repository.

Plugin hot reload is off by default. If you enable it under **Agent → Developer Settings**, it starts on the next launch. Plugins can add menu items, register voice commands, and control menu visibility. `PLUGIN_INFO` must declare `"api_version": "1.0"`. See the [Plugin Guide](./PLUGIN_GUIDE.md) for the original extension API.

## 14. Advanced settings in `ari_settings.json`

Source runs use `VoiceCommand/.ari_runtime/ari_settings.json`; the built executable uses `%AppData%\Ari\ari_settings.json`. See `VoiceCommand/ari_settings.template.json` for defaults.

Unreadable or corrupted settings can fall back to defaults, with an encrypted backup named `ari_settings.pre-secrets.<fingerprint>.dpapi` for corrupt input. Ari retries when access recovers. Writes replace the destination atomically. Symlinks are followed and preserved; replacing a file breaks its hard links. Manage access at the folder level rather than relying on file ACLs surviving replacement.

API keys and bot tokens are kept outside JSON. Enter them via Settings or supported environment variables. Any plaintext credentials in `ari_settings.json` are removed on save. See [Credential Storage](./CREDENTIALS.md).

### LLM response cache

| Key | Default | Meaning |
| --- | --- | --- |
| `agent_response_cache_ttl` | `600` | Maximum cached response age in seconds. |
| `agent_response_cache_max_size` | `50` | Maximum number of entries; the oldest are dropped first. |

A TTL of zero or less resets to 600 seconds. Use a very low value such as 1 if you want to effectively disable reuse.

### LLM request timeouts

Defaults: `llm_timeout_chat_seconds=30`, `llm_timeout_planner_seconds=90`, and `llm_timeout_local_seconds=120`. Edit these directly in runtime settings. If a request times out, Ari can try a configured fallback or report a connection problem.

### Follow-up model calls after tool results

`tool_followup_policy_enabled` defaults to `true`. Ari can respond from a complete result without an additional model call for simple tasks such as setting a timer. Switch the key to `false` to disable this behavior. There is no separate UI control.

### Immediate acknowledgments and connection warm-up

If a tool, agent task, or web search is likely and the first reply takes longer than 0.7 seconds, Ari shows or speaks one short acknowledgment. It stops when the response is canceled. The provider connection can be warmed on the wake word or voice shortcut at most once every five minutes; warm-up failure does not stop the conversation. Both `instant_ack_enabled` and `llm_prewarm_enabled` default to `true`.

### Telegram integration (original app only)

The optional Telegram bridge is disabled by default (`telegram_enabled=false`). The original app ignores chats outside its allowlist (`telegram_allowed_chat_ids=[]`), keeps `telegram_bot_token` in the credential store rather than JSON, and uses a 25-second polling timeout (`telegram_poll_timeout_seconds`). Leave this integration off if you do not need or administer it. Requests permitted by the original integration use the same confirmation, memory, and streaming flow as text chat. It sends only images actually generated by the current request, not arbitrary paths written in a response. Messages longer than 4,096 characters are split and delivered in order.
