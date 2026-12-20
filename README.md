# 🎙️ Ari: Open-Source Voice Assistant for Windows

<div align="center">
  <img src="docs/assets/ari-idle.gif" width="180" alt="Ari desktop assistant character" />
  <p><strong>Talk to your PC. Ari listens, answers, and gets things done on your desktop.</strong></p>
  <p>
    <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?logo=windows&logoColor=white" alt="Windows 10 and 11" />
    <img src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white" alt="Python 3.11" />
    <img src="https://img.shields.io/badge/Local%20LLM-Ollama-black" alt="Ollama local LLM support" />
    <img src="https://img.shields.io/badge/Protocol-MCP-7C3AED" alt="Model Context Protocol support" />
    <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License" />
  </p>
  <p>
    <a href="./docs/USAGE.md"><img src="https://img.shields.io/badge/Read-Usage%20Guide-20a779?style=for-the-badge" alt="Read the usage guide" /></a>
  </p>
</div>

---

Ari is an **open-source AI voice assistant for Windows**. Call it with a wake word or a hotkey, or click the desktop character, and it listens, answers out loud, and gets things done on your PC. Simple commands run locally right away. Bigger jobs are planned, carried out with tools, and checked step by step.

> [!NOTE]
> Ari runs on **Windows 10/11 (64-bit)** only.

## What Ari can do

| Area | Description |
| :--- | :--- |
| **Voice conversation** | Start talking with a wake word, a hotkey, or a click on the character. Answers are spoken sentence by sentence, and you can interrupt at any time. |
| **PC control** | Handles commands such as volume, screenshots, and launching apps, as well as multi-step desktop tasks. |
| **Fast responses** | Common commands are recognized and run on your PC without waiting for an LLM. |
| **Model choice** | Use local Ollama models, hosted providers, or any OpenAI-compatible server. |
| **Speech engines** | Speech recognition with Google or offline Whisper. Speech synthesis with Edge, local CosyVoice3, OpenAI, ElevenLabs, Fish Audio, and more. |
| **Memory** | Remembers what it learns in conversation and brings it up when relevant. Manage it yourself with "remember" and "forget". |
| **Extensions** | Add features with plugins, `SKILL.md` skills, and MCP servers. |
| **Remote commands** | Send commands from Telegram accounts you allow. Off by default. |
| **Character** | A desktop character shows what Ari is doing and how it feels, and speaks up when something happens. |
| **Language focus** | English and Hindi for the Windows preview. |

## Things you can say

```text
"What time is it?"
"Set the volume to 30%."
"Take a screenshot."
"Which apps are running?"
"Remember that I prefer short answers."
"Forget what I told you about that preference."
```

For more complex requests, the agent makes a plan and works through it step by step. What Ari can actually do depends on the features you enable and the model you choose.

## Install

### Requirements

- Windows 10/11 (64-bit)
- 8 GB RAM recommended
- 4 GB VRAM recommended for running local models on a GPU
- Python 3.11 if you run from source

### Installer

Download `Ari-Setup-<version>.exe` from **[GitHub Releases](https://github.com/DO0OG/Ari-VoiceCommand/releases/latest)** and run it. Ari installs to `Program Files\Ari` by default and keeps settings and history in `%AppData%\Ari`.

### Run from source

```bat
git clone https://github.com/teambugbusters00/Ari-VoiceCommand.git
cd Ari-VoiceCommand\VoiceCommand
setup.bat
Ari.vbs
```

Use `setup.bat --with-tts` to install local CosyVoice3 as well. If Ari does not start, run `Ari.bat` to see the error.

## Privacy and running locally

With Ollama for the LLM, Whisper for speech recognition, CosyVoice3 for speech synthesis, and local embeddings for memory search, all of that processing stays on your PC. What leaves your PC depends on the providers and features you turn on.

- Remote embeddings and the Telegram integration are off by default.
- Only plugins you approve are loaded. Approved plugins run with the app's permissions and are not sandboxed, so approve only the ones you trust.

## Documentation

- [Documentation index](docs/README.md)
- [User guide](docs/USAGE.md)
- [Credentials](docs/CREDENTIALS.md)
- [Contributing](docs/CONTRIBUTING.md)

## License and credits

This repository is based on the open-source Ari project. The original copyright and permission notice is preserved in [LICENSE](LICENSE). The original default character art is credited to [JAraTang](https://www.pixiv.net/users/78194943). Check the [DNFBitBitv2 font terms](https://df.nexon.com/data/font/dnfbitbitv2) before redistributing it.
