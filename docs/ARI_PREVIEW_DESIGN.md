# Ari Windows preview: implementation design

## The experience

The preview is a Windows desktop application, not a webpage with control of the computer. It opens two separate windows:

1. **Setup & Permissions.** Select Hindi or English, choose a supported model provider, type a model available on that account, and add a user-owned API key. Direct provider connection is the default. An optional Render relay is off unless the user explicitly configures a trusted relay and a separate access token. A test connection should explain which service receives requests and show errors without exposing credentials.
2. **Ari.** A small character window showing whether Ari is idle, listening, thinking, or speaking. It includes a typed fallback, a mute/stop control, and a path back to Setup. The preview uses its own simple character art. Appearance preferences may change the character without changing permissions.

Launching the preview should not ask for administrator rights, silently enable the microphone, or enable startup at login. Windows microphone permission and the app's own mic setting are independent. Browser-based sign-in is only used for official provider pages when a provider requires it; it never grants desktop-wide permissions.

## How a request flows

```text
User text or push-to-talk
          |
 Windows audio permission / local input
          |
 STT (Hindi or English) --> conversation request
          |
 Direct provider (default) OR authorized Render relay
          |
 Answer text --> chosen TTS --> Ari character and speech output
          |
 Optional typed, local action --> allowlist --> user confirmation when needed
```

The Render relay forwards bounded chat requests only. It cannot read the desktop, listen to the microphone, execute commands, request credentials from Windows, or return executable instructions. Provider keys are never built into the installer or committed to Git. Use Windows credential storage or a masked session-only field; don't persist keys to ordinary app preferences. In direct mode, requests go from Ari to the configured provider. In optional relay mode, the operator can see transmitted content and credentials in transit if they control the server; therefore use direct mode unless the relay is trusted.

Supported inference providers are explicitly allowed. Model names are configurable within each provider account; a key does not automatically unlock every vendor or model. Z.ai/GLM is a provider choice, not a promise that every GLM version is available. ElevenLabs playback is optional with the user's own key and a voice they own or are explicitly authorized to use. Voice cloning enrollment happens with the provider, not inside the relay. No synchronization of voice samples or mic recordings through Ari's relay.

## PC permissions

- Screen, clipboard, filesystem, browser, and microphone capabilities are separate. Default to off unless the preview needs and the user enables a capability.
- Local commands must be a small explicit allowlist. Start with reversible actions such as opening Calculator, Notepad or Chrome on systems where those apps are installed. Do not let model output invoke a shell, arbitrary Python, scripts, arbitrary URLs, remote device control, or silent background automation.
- Confirm each consequential operation, including any external send or destructive operation, if it is ever added. Those operations are not a preview feature. Never use speech alone as proof of identity.
- Reject or ignore tool requests carried in a provider response. The Windows package must not bundle the upstream arbitrary-code worker or unrestricted orchestrator.

## Voice quality and live connection

The first milestone is a dependable request–response loop. Low-volume speech depends on microphone quality, distance, gain and background noise. A dedicated live-voice milestone should add explicit push-to-talk, local input-level feedback, streaming recognition, and interruptible speech output. Test across different microphones and both languages before making any whisper or realtime performance claim.

A free Render service can sleep after 15 minutes without traffic. Present connecting, ready, and retry states honestly. Use backoff after failures. Do not configure always-on pings by default: an always-running service can consume 720–744 of the workspace's 750 free instance hours in a month. An always-on paid instance is a separate choice. A successful health check confirms the service is running, not that a user has authorized inference.

## Build and acceptance

1. Branch the preview without changing or removing the upstream license. Keep upstream software and asset notices where applicable. Attribute the original Ari project to DO0OG/MAD_DOGGO; identify these preview changes separately.
2. Check Hindi and English selectors, missing/invalid credential paths, and unconfigured relay behavior using mock calls. Verify the relay never receives any desktop actions, microphone input or uploaded voices.
3. Build a Windows artifact in GitHub Actions from the restricted preview entry point, not the stock installer entry. Include license notices and a SHA-256 checksum. Do not publish a signed-looking release: preview builds are unsigned unless signing is configured.
4. Run real Windows package checks: start with no credentials, open both windows, test microphone permission, configure a provider with a test key, verify spoken replies and disconnect, and verify only allowed desktop actions run. Mark any untested milestone as such.

A clean CI build is not a claim that every Windows device, speech provider or whisper works. Ship those as verified capabilities only after the corresponding checks pass.
