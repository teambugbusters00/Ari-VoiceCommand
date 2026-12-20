# Advanced Autonomous Agent Features

- The agent can delegate independent objectives to subagents. The `max_subagents` setting limits how many can run concurrently.
- Google Calendar/Gmail, OpenAPI-based `api_call`, and image generation are available after enabling their tools in Settings.
- To benchmark the agent, change into `VoiceCommand` and run `.venv/Scripts/python.exe -m tests.benchmark_agent`. From another directory, Python cannot find the `core` module.

## Conversation Context and Mood

LLM requests include the current time, time since the last interaction, number of interactions today, session duration, recent praise count, full-screen state, and character mood. App activity context includes only the app category and elapsed time, not window titles or process names.

Conversation, task outcomes, returning after being away, and reactions to proactive speech affect mood. Over time it returns to neutral. The stored mood affects character animations and dialogue selection.

## Memory Suggestions, Search, and Daily Summaries

- `fact_extraction_suggestions_enabled` defaults to `true`. Disable suggestion extraction in Settings → **AI Settings**. A suggestion updates the profile or facts only when approved in text chat's memory panel under **Suggestions**.
- `memory_search` searches facts, conversations, and daily summaries. Relevant facts take precedence in the current context. Deleting a fact also removes its search-index entry, conversations and daily summaries containing its value, and matching preference values. If its value is one character, only the fact is removed. Rebuilding the search index preserves conversations and summaries and rebuilds facts and preferences.
- Scheduled memory cleanup creates a daily summary if the previous day has conversations and the necessary LLM is available.
- Semantic search uses a local ONNX embedder by default. `embedding_remote_enabled` defaults to `false`; enabling it may send goals, skill goals, and episode context to an external embedding API. See [API Key Storage](./CREDENTIALS.md).

## Tool Result Follow-Ups

`tool_followup_policy_enabled` defaults to `true`. Ari can reply directly when a timer, app launch, screenshot, or similar tool result already answers the request and no interpretation was requested. Set it to `false` in the runtime `ari_settings.json` to disable it. The setting has no UI control.

## Network Access Restrictions

- `web_fetch`, remote MCP, and image downloads restrict requests to public destinations. Local, private, link-local, alternate numeric forms, and private addresses carried through NAT64 are blocked. Redirects are checked independently.
- Response caps are 2 MB for `web_fetch`, 10 MB for MCP, and 30 MB for images. Caps apply after decompression. Remote MCP and image downloads require HTTPS.
- Browser automation permits explicitly requested local destinations. If a click or form on a public page navigates to a local address, Ari blanks the page and reports an error after the navigation. This is not a pre-navigation security boundary.
- HTTPS through system proxies verifies the certificate against the original hostname. Some proxies require resolving the hostname themselves; set `ARI_PROXY_NAME_FALLBACK=0` to disable the HTTPS retry in those environments. There is no equivalent HTTP proxy retry.
- Browser downloads are staged under `.ari-browser-*` in the downloads directory, then moved on completion. Duplicate names receive a numeric suffix such as `name (1).ext`.
- OpenAPI `api_call` does not inherit these restrictions. Configure only trusted services and use scoped credentials. Do not expose local tools or delegate sensitive actions without explicit user consent.

## Activity Reactions and Proactive Speech

Settings → **Activity Reactions** controls reactions to leaving and returning, screen lock, Do Not Disturb and full screen, app categories, game mode, and long IDE sessions. App category reactions and automatic game mode are off by default.

The event scheduler can queue short phrases after a return, extended nighttime use, completed tasks, weekly reports, and cleanup. It selects phrases by language and mood, with daily caps and a cooldown. It defers speech while the screen is locked or the user is away, in Do Not Disturb, full screen, or game mode, or while TTS or an agent task is active.

## Learning Contribution Diagnostics

In Settings → **Agent** → **Learning Contribution Diagnostics**, learning components are shown as active, pending because of insufficient samples, or disabled. A lack of samples does not establish that a component is ineffective.
