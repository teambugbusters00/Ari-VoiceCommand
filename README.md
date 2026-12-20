# Ari Windows Preview

A restricted Windows desktop preview for Hindi and English. The app opens separate **Setup & Permissions** and **Ari Conversation** windows. It runs as the current Windows user and does not request administrator access.

- Choose OpenAI, Groq, Gemini or Z.ai, enter a model ID available to your account, and supply your own key. Keys are masked and held for this session only.
- Type, or use Windows voice typing (**Win+H**). Optional ElevenLabs playback uses your own key and authorized voice ID; Ari does not create or upload voice clones.
- Calculator and Notepad are the only local actions. They are off by default and still ask before opening. The app does not execute model output or use a shell.
- Direct provider requests are the default. An optional Render HTTPS relay needs a separately authorized relay token. The preview deployment is health-only until an operator enables inference; a free service may sleep when idle.

The preview build is an **unsigned portable Windows executable**, not the upstream installer. It is meant for testing; desktop, microphone and paid-provider validation should be done on a Windows machine before sharing it as a release.

## Documentation

- [Two-window design and implementation phases](docs/ARI_PREVIEW_DESIGN.md)
- [Licenses and credits](docs/ARI_PREVIEW_NOTICE.md)
- [Build and package checks](docs/WINDOWS-PREVIEW.md)
- [Optional Render configuration](backend/README-relay.md)

## Attribution

The original [Ari VoiceCommand](https://github.com/DO0OG/Ari-VoiceCommand) is by DO0OG / MAD_DOGGO. Its [MIT license notice](LICENSE) is preserved. This independent preview branch stages only its dedicated entry point; no upstream character art, fonts, legacy desktop worker or additional language folders are bundled. The original fork branch is unchanged.
