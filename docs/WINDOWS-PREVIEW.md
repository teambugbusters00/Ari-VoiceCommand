# Ari Windows preview packaging

This new workflow builds a Windows x64 preview only on the main branch, on matching file changes or by a manual dispatch specifying the full SHA. Protect the branch to keep preview builds limited to reviewed commits. It is separate from the fork's existing tag-to-public-release workflow. GitHub requires a manually triggered workflow to exist on the default branch before it can be dispatched. The staged files are the restricted preview entry point and its offline command-hint code and model, never the existing VoiceCommand/Main.py, installer, or autonomous/Python workers. This draft intentionally fails closed if the entry point is absent. Do not change the path to make it bundle the legacy app.

The optional cloud flow is chosen from inside the desktop app; downloading an .exe in a browser does not grant desktop permissions. Do not put provider API keys in Actions inputs, repository or release secrets, binary build settings, browser handoff URLs or artifacts. This preview uses masked session-only key inputs; only public service metadata is appropriate for a hosted backend unless separately designed and authorized.

The workflow builds a portable unsigned executable, records the commit and SHA-256, and uploads a short-lived Actions artifact. It creates no GitHub Release. The artifact also includes the repository's MIT license. Validate launch and No/Microphone-denied flows on a clean Windows PC, restrictions on available voice actions, cloud opt-in/out, and no credential or recording leakage before allowing distribution. The PE header and checksum are not a UI smoke test or signer verification. Windows may show SmartScreen because there is no signature; don't turn off SmartScreen to bypass that warning. Check the GitHub Actions run attached to the exact commit. A clean Windows launch remains a separate check.

The original upstream build bundles font, icons, images, an optional reference WAV, and decision assets. This clean preview does not reuse those assets. Verify their respective redistribution terms and notices before bundling any of them or publishing a general installer; MIT for the code is not sufficient evidence for separate assets. Pinning Actions, Python, and PyInstaller plus retaining the dependency resolution report make builds traceable, not bit-for-bit reproducible; a reviewed fully hashed transitive dependency lock and immutable Windows image would be needed for a stronger claim.

### Offline mode and private activity history

Offline is selected on first launch. Enable local actions, then ask to open Calculator, Notepad or an installed Chrome. No provider key or relay is needed. Ari itself makes no network request in offline mode; an app you open (such as Chrome) can still use its own network. To use web searches, provider chat or ElevenLabs, turn off Offline, review the connections, and apply those settings. Offline mode does not include a trained screen model or local transcription.

Activity history is off by default. If enabled, only the time, fixed action name and launch result are written to the current Windows user's local app data. The report does not include prompts, query terms, screenshots, audio or keys, and is never sent to Render. View Today's Activity any time. A report opens once per evening session at or after 18:00 if Ari is running and that day has records. Clear All History deletes this Windows user's records; separate Windows accounts have separate histories.

### Trained offline command suggestions

Ari can suggest a supported exact command for some English, Hindi or Hinglish phrasings. The model never clicks or opens anything; the user must submit the exact suggested command and confirm the local action. The optional model only covers Calculator, Notepad and Chrome; it does not read screens. It trains on 50 original examples and was smoke-tested on 22 separate authored examples. It is not OpenCUA, trained on AgentNet, or a general desktop benchmark.

Reproduce and check the committed artifact with `python VoiceCommand/ari_intent.py --train` and `python VoiceCommand/ari_intent.py --check`. Windows CI validates the existing model without retraining and packages it without third-party screenshots.

### Dry run

The chat's Dry run toggle shows the name of a supported app or the precise browser destination without opening it or sending anything to a provider. It is available before granting local launch permission. Offline dry run previews app launches only. To execute, turn off Dry run, enable local actions, submit the command again, and confirm. This is a command preview, not model-driven screen grounding. The UX is inspired by [Freefall](https://github.com/walidboulanouar/freefall); its code and assets are not bundled.

### Local screenshot inspection

Open Ari, select an already-installed local Ollama vision model, type an optional question, and click **Inspect PNG locally**. Pick one PNG (up to 4 MiB), then review the explicit consent prompt. Ari connects only to `127.0.0.1:11434` without a proxy, sends no keys, and does not upload the image to Render. This feature does not capture the screen, save the chosen image or question to the activity log, or execute anything based on the reply. The model weights, Ollama and any hardware acceleration are not bundled. No large-model training ran for this preview.

### Choose local or hosted text models

- **Ollama (local):** Start Ollama, install a chat-capable model compatible with your PC, select this provider in Ari, then click **Installed models**. Pick a local model such as Gemma. No API key is required. Ari sends chat only to loopback, rejects cloud aliases, requires a listed local model, and disables Render, hosted voice, and web actions in this mode. Apps you open can use their own network. To block any cloud behavior by Ollama itself, configure Ollama with cloud features disabled.
- **Hosted:** Select a provider such as Google Gemini, Hugging Face, or OpenRouter, then enter a supported chat model ID and that provider's API key or token. The provider must actually serve the selected model; merely being listed on Hugging Face does not guarantee inference. Ari does not purchase credits or download hosted weights.
- **Commands only:** No model or provider key is needed for supported app launches. Local vision remains a separate feature with its own model choices.

### Session Quick Open

Enable **Allow apps and browser actions** and **Quick open** once when you want known actions to run without a second prompt. It resets when Ari exits. For example, “open Chrome and open YouTube” opens that fixed homepage in Chrome, not two separate tasks. No API key is needed. Enabling this is an explicit exception for opening known homepages in Commands only mode, since the browser may connect to the internet. Search queries still ask for confirmation in hosted mode; local Ollama mode keeps web actions disabled. No arbitrary URLs, clicks, file deletion, or sending messages are approved by this toggle. Dry run still launches nothing.

Quick Open also supports launching Paint, File Explorer and Windows Settings where available. Launching those apps does not grant Ari permission to read, modify or delete files, adjust settings, or interact inside apps.
