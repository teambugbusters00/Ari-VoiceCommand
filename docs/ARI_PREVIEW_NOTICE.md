# Ari preview: code and asset provenance

- **Original Ari project:** [DO0OG / MAD_DOGGO](https://github.com/DO0OG/Ari-VoiceCommand). The repository's original [MIT LICENSE](../LICENSE), including its copyright and permission notice, stays intact. The MIT grant allows modification and distribution subject to retaining those notices where required. This preview is not an upstream release.
- **Preview additions:** The separate setup/character interface, optional relay and preview build workflow are maintained in this fork. This distinction does not claim ownership of upstream Ari.
- **Character and fonts:** The preview reuses the ten original Ari idle animation frames from the repository’s upstream assets, with the original MIT notice retained. It uses system fonts and does not bundle the DNF BitBit font or original audio recordings.
- **Packaging:** Windows bundles Python, Tcl/Tk and PyInstaller runtime components. Their terms and notices are separate from Ari's MIT notice; record the exact build versions and include the notices that apply to the distributed artifact. Do not call the package license-audited or signed until distribution contents are verified.
- **Hosted services:** OpenAI, Groq, Gemini, Z.ai and ElevenLabs accounts, models and voices are not included with Ari. Provider terms and charges apply to the account the user chooses. Neither the Windows artifact nor Render should contain shared production API credentials.

- **Connections:** A remembered direct provider profile is encrypted using Windows DPAPI for the current user. Render relay and ElevenLabs credentials remain session-only. A selected photo goes to Google Gemini only after the user confirms; the local PNG tools still use Ollama.
