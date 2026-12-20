# API Key Storage

Ari reads credential sources in this order: **process environment → runtime `.env` → protected storage → legacy settings file**. General settings and secrets remain separate. Saving through Settings uses `ConfigManager` to update protected storage.

| Legacy setting | Environment variable |
|---|---|
| groq_api_key | ARI_GROQ_API_KEY |
| openai_api_key | ARI_OPENAI_API_KEY |
| anthropic_api_key | ARI_ANTHROPIC_API_KEY |
| mistral_api_key | ARI_MISTRAL_API_KEY |
| gemini_api_key | ARI_GEMINI_API_KEY |
| openrouter_api_key | ARI_OPENROUTER_API_KEY |
| nvidia_nim_api_key | ARI_NVIDIA_NIM_API_KEY |
| google_client_secret | ARI_GOOGLE_CLIENT_SECRET |
| fish_api_key | ARI_FISH_API_KEY |
| fish_reference_id | ARI_FISH_REFERENCE_ID |
| telegram_bot_token | ARI_TELEGRAM_BOT_TOKEN |
| openai_tts_api_key | ARI_OPENAI_TTS_API_KEY |
| openai_compat_tts_api_key | ARI_OPENAI_COMPAT_TTS_API_KEY |
| elevenlabs_api_key | ARI_ELEVENLABS_API_KEY |

These are the 14 entries in `SENSITIVE_SETTINGS_KEYS`. The list also includes `fish_reference_id`, which is not an authentication credential but is treated as sensitive.

Keys for custom OpenAI-compatible providers are stored as `custom_<id>_api_key`, or read from `ARI_CUSTOM_<ID>_API_KEY`. The ID is the entry key in `custom_llm_providers` in `ari_settings.json`. Removing a provider removes its key from protected storage. The provider settings page can also remove orphaned keys.

To pass a key only to an app started from the current PowerShell session:

```powershell
$env:ARI_GROQ_API_KEY = 'your-provider-key'
VoiceCommand/.venv/Scripts/python.exe VoiceCommand/Main.py
```

You can instead create a private `.env` alongside `ari_settings.json`:

```dotenv
ARI_GROQ_API_KEY=your-groq-key
ARI_OPENAI_API_KEY=your-openai-key
```

Runtime defaults are `VoiceCommand/.ari_runtime/` when running from source and `%AppData%/Ari/` for installed builds. `ARI_APP_DATA_DIR` overrides the location. Ari does not search parent or arbitrary working directories. It reads `.env` on the first settings load and again on save, without variable substitution or copying values into the process environment. Blank values fall through to the next source, while environment variables retain precedence at runtime. See the [python-dotenv reference](https://bbc2.github.io/python-dotenv/reference/).

## Connecting Google Calendar and Gmail

Create a **Desktop app** OAuth client in Google Cloud and enable the Calendar and Gmail APIs. Enter the client ID and secret in Ari's **Agent** settings and choose **Connect Google Account**. Review the requested access in the browser. Ari receives the result at a temporary loopback address (`127.0.0.1`). Turn on **Use Google Calendar/Gmail tools** to use the connection.

On Windows Ari stores the OAuth token, client ID, and secret in runtime `google_token.dpapi`, protected under the Windows user account. On first read, it migrates a legacy plaintext `google_token.json` to protected storage and removes it. **Disconnect** requests revocation and deletes the local token. A consent screen in **Testing** mode may require reconnecting after seven days because the refresh token expires.

## Windows Storage and Migration

Runtime `ari_secrets.dpapi` contains only DPAPI-protected data tied to the Windows user, without machine-wide sharing. Typically only the Windows user and machine that protected it can decrypt it, subject to Windows policy. See [Microsoft's DPAPI reference](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata).

1. Ari protects the original settings file in `ari_settings.pre-secrets.<hash>.dpapi`.
2. It checks that the protected data round-trips and writes the credential store atomically.
3. It atomically replaces the settings JSON with a copy that omits all secret entries.

Protected values take precedence over legacy plaintext. Explicit settings edits update protected values, and empty values remove them. Environment values are not copied into storage. If an environment value shadows a saved key, remove the environment override to use the saved value.

If backup or protection fails, Ari keeps the original. If replacing settings fails after secure storage is written, it keeps the original and backup and reports failure. If it cannot unlock the store, it treats those keys as absent and leaves the inaccessible store intact. The settings dialog preserves the user's entries on save failure.

Restore only the needed values under the same Windows account. Do not share the backup; it contains the entire original settings file. If you temporarily decrypt a file for recovery, restrict access and remove it when done. Ari does not restore the backup automatically.

## Non-Windows Systems and Unavailable Protected Storage

Use environment variables or a user-managed private `.env`. Ari does not fall back to writing new plaintext keys. It can save non-sensitive settings, but refuses writes that require protected storage.

Ari can read older plaintext credentials into memory when migration is unavailable, warns, and keeps the existing file without saving over it. Complete migration on Windows, or move keys to environment variables and remove plaintext entries after making a secured backup. Ari does not automatically copy credentials into another plaintext file.

Do not share or commit `.env`, the credential store, or backups. Protection reduces exposure of data at rest. It does not isolate secrets from programs running as the same user or from runtime memory.

## Optional Remote Embeddings

Strategy, skill, and execution episode search uses a local ONNX embedder by default. Its model is downloaded when needed and runs locally. To use OpenAI instead, use Settings → **Agent** → **Strategy Search** → **Use OpenAI embeddings (send strategy text externally)**. `embedding_remote_enabled` defaults to `false`.

The `text-embedding-3-small` request can contain search terms, task or skill goals, episode goals or summaries, target domains, windows, paths, and state or policy context. This embedding path does not include user profile or memory facts. It uses `openai_api_key` from protected storage or `ARI_OPENAI_API_KEY`; it cannot run remotely without a key.

## Backing Up Damaged Settings

`SecretStore.backup()` retains the raw damaged JSON bytes in a protected `ari_settings.pre-secrets.<hash>.dpapi` file. Restore under the same Windows account with `unprotect_bytes()` and write the recovered data to `ari_settings.json`.
