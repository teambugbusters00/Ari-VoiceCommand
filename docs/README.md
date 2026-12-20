# Ari documentation

Start here to find the user guide, contributor guidance, and technical references. The desktop preview and the original desktop client have different capabilities; do not assume a legacy feature is present in the preview.

## Getting started

- [User guide](USAGE.md): installation, basic use, speech and model providers, settings, and troubleshooting.
- [Contributing](CONTRIBUTING.md): tests, translation boundaries, and documentation review.
- [Credentials](CREDENTIALS.md): local storage, provider keys, and handling sensitive settings.

## Desktop features and extensions

- [Advanced assistant features](AGENT_ADVANCED.md): conversation context, memory, diagnostics, and controls.
- [Local MCP server](MCP_SERVER.md): scope, authorization, and safe operation.
- [Plugin guide](PLUGIN_GUIDE.md): plugin structure, review, and permissions.
- [Theme customization](THEME_CUSTOMIZATION.md): the palette editor and JSON theme files.
- [Character images](CHARACTER_IMAGES.md): naming, animation, and supported images.

## Original client architecture

The original client can receive text, a wake word, a shortcut, or a character click. Speech goes through Google or Whisper recognition. The request handler can use a fast local path for supported commands or a configured model for other requests. Replies can play through the configured speech engine. Connection choices and tool permissions are separate. The preview uses its own constrained entry point instead.

## Local decision engine

- [Architecture and design](LOCAL_DECISION_ENGINE.md)
- [Dataset and evaluation runbook](../VoiceCommand/scripts/decision_data/README.md)
- [Release acceptance checklist](LOCAL_DECISION_ACCEPTANCE.md)
- [Past deployment decision](LOCAL_DECISION_DEPLOYMENT.md)

The historical held-out classifier check reported 7,407 generated evaluation phrases and 367 parser-confirmed direct selections, with no incorrect direct selections in that set. Reported warm inference on one AMD64 Windows desktop was p50 0.048 ms and p95 0.071 ms across 1,000 runs. These are old classifier-and-parser results, not speech-recognition accuracy, end-to-end success, or preview benchmarks.

## Historical notes

- Releases around v1.3.3 updated stale update notices, local model reload, and consistency of the memory index. Conversation and daily summaries are preserved when rebuilding the index; applicable “forget” operations also clear derived search entries.
- Earlier releases tightened network/download boundaries, made Google connections explicit, improved native microphone recovery, and separated credentials from plain configuration.
- Provider settings can take effect for the next conversation. Optional local speech components and workspaces have separate setup and validation.
- Review the original release notes for exact version-by-version behavior. This index is a summary, not an exhaustive changelog.

## Runtime paths

- Source runs use `VoiceCommand/.ari_runtime/` for runtime data.
- The original packaged client uses `%AppData%/Ari/`.
- A local `reference.wav` is looked up in the runtime location appropriate to the build.
- `VoiceCommand/validate_repo.py` runs compilation, unit tests, clean-runtime smoke checks, and marketplace artifact-contract checks.
