# Plugin Guide

This guide covers writing Ari plugins and the hooks available at runtime.

## 0. Agent Skills and Plugins

Ari also supports **Agent Skills (`SKILL.md`)** as of April 2026.

| | Plugins | Agent Skills |
|---|---|---|
| Format | `.py` or `.zip` | `SKILL.md`, `scripts/`, optional MCP endpoints |
| Execution | Loaded into the app runtime | Instructions supplied to the LLM, with built-in tool calls |
| Use | UI, voice commands, runtime tools | Reusable work instructions and MCP skill connections |
| Directory | `plugins/` | `skills/` |

Choose a plugin for Python hooks, menus, or command classes. Choose an Agent Skill when the model needs reusable instructions with optional scripts or MCP tooling.

## 1. Plugin Locations

The Windows EXE uses `%AppData%/Ari/plugins/`. The source command `VoiceCommand/.venv/Scripts/python.exe VoiceCommand/Main.py` uses `VoiceCommand/.ari_runtime/plugins/`. The repository's `VoiceCommand/plugins/` is for local development and validation; it does not ship default sample or marketplace plugins. Package marketplace plugins separately as ZIP files.

## 2. What Plugins Can Do

| Hook or reference | Purpose |
|---|---|
| `context.register_menu_action(label, callback)` | Add an item to the shared tray/character context menu. |
| `context.register_command(instance)` | Register a `BaseCommand` instance for voice matching. |
| `context.register_tool(schema, handler, intents=None)` | Register a schema and handler for an LLM tool. |
| `context.register_character_pack(name, directory, activate=False)` | Register character images bundled with a plugin. |
| `context.run_sandboxed(code, timeout=15)` | Run trusted code in a separate subprocess. This is not a security boundary. |
| `context.set_character_menu_enabled(bool)` | Show or hide the character context menu; unloading restores the original state. |
| `context.app` | Qt application instance. |
| `context.tray_icon` | Tray icon. |
| `context.character_widget` | Character widget. |
| `context.text_interface` | Text chat interface. |

Agent Skills do not expose these hooks. Only install plugins you trust: they can access everything accessible to the Windows user running Ari.

## 3. Approving and Loading Plugins

- At startup Ari finds plugins and asks before executing an unapproved file. Declining does not stop the app.
- Approval uses the filename and content hash. A change requires approval again; unchanged approved plugins load automatically.
- Hot reload is off by default (`plugin_hot_reload_enabled=false`). Enable it in Settings → **Agent** → **Developer Settings** → **Plugin Hot Reload**. It takes effect at the next app launch.
- With hot reload enabled, changes in `plugins/` trigger loading, reloading, or unloading. Previous tool and menu registrations are removed on reload.
- Plugin loading errors are recorded without shutting down Ari. Settings → **Extensions** shows the API version, load state, and errors.
- Names starting with `_` are ignored. The loader accepts individual `.py` files or marketplace `.zip` packages.

## 4. Getting Started

1. Create a Python plugin file with a descriptive filename.
2. Define `PLUGIN_INFO` with the name, version, and description. Keep `api_version` set to `"1.0"`.
3. Implement `register(context)`.
4. Move the file or ZIP to the runtime plugins directory and review Ari's approval prompt.
5. Marketplace ZIPs installed from Settings activate after installation confirmation.

## 5. Minimal Structure

```python
PLUGIN_INFO = {
    "name": "My Plugin",
    "version": "1.0.0",
    "api_version": "1.0",
    "description": "An example Ari plugin.",
}

def register(context):
    pass
```

Ari refuses to load unsupported API versions. The supported version is currently `"1.0"`.

## 5-1. Marketplace ZIP Format

The entry point does not have to be `main.py`. Put `plugin.json` at the ZIP root, with an `entry` field that names the Python file at the ZIP root. Upload validation checks for both files.

```json
{"entry":"sit_toggle.py"}
```

## 6. Using the Hooks

### 6-1. Adding Tray Menu Items

Call `context.register_menu_action("Run My Plugin", callback)` from `register()`. The entry appears above **Settings** in the tray. Registration runs on Qt's main thread, so normal UI registration is safe.

### 6-2. Registering Voice Commands

Call `context.register_command(instance)` with an instance of a `BaseCommand` subclass. Give it a specific, non-overlapping `matches()` phrase. Lower `priority` numbers are checked first (`AICommand=100`, `SystemCommand=10`), and Ari keeps registrations sorted.

### 6-3. Registering an LLM Tool

Use a globally unique name such as `my_plugin_greet`. Register a narrow schema and check arguments before use. The handler signature is `(args: dict) -> Optional[str]`. A string is spoken via TTS; `None` produces no speech.

The `intents` argument limits use to selected intents: `conversation`, `memory`, `web`, `file`, `vision`, `automation`, or `schedule`. If omitted, the tool is excluded from `conversation` and otherwise available across the existing intents. Names already in use, including `play_youtube` and `set_timer`, are rejected. Use explicit user consent before any consequential side effect, and never give model output unrestricted execution.

### 6-4. Subprocess Execution

`context.run_sandboxed(code, timeout=15)` runs trusted plugin code in a separate process to isolate the main app from expensive computation or dependency errors.

| Key | Type | Meaning |
|---|---|---|
| `ok` | bool | Whether execution completed successfully. |
| `output` | str | Standard output, up to 4,096 characters. |
| `error` | str | Error message or traceback. |

Timeout returns `ok=False` and a timeout error. This is not OS-level isolation: do not pass untrusted code or generated code to it. Restricted test containers may deny multiprocessing `Queue()` or `Pipe()`; confirm trusted local behavior on Windows before attributing such errors to Ari.

### 6-5. Registering Character Image Packs

Bundle the image directory in the plugin or its ZIP and call `context.register_character_pack(name, directory, activate=False)` from `register()`. Follow the default `images/` naming conventions. With `activate=True`, the pack is selected immediately. Unloading reverts to the default pack.

## 7. The `register()` Return Value

`register()` may return a dictionary. Ari stores it as `exports` for load status and debugging.

## 8. Complete Example

This example is for documentation and is not shipped in the repository.

```python
import logging

PLUGIN_INFO = {
    "name": "Sample Plugin",
    "version": "1.0.0",
    "api_version": "1.0",
    "description": "A simple greeting plugin.",
}

TOOL = {
    "type": "function",
    "function": {
        "name": "my_plugin_greet",
        "description": "Greet the user.",
        "parameters": {
            "type": "object",
            "properties": {"name": {"type": "string", "description": "Name to greet"}},
        },
    },
}

def greet(args):
    return f"Hello, {args.get('name', 'there')}!"

def menu_clicked():
    logging.info("[SamplePlugin] Tray menu clicked")

def register(context):
    if callable(getattr(context, "register_menu_action", None)):
        context.register_menu_action("Run Sample Plugin", menu_clicked)
    if callable(getattr(context, "register_tool", None)):
        context.register_tool(TOOL, greet, intents=["conversation"])
    return {"greet": greet}
```

## 9. Recommended Patterns

### 9-1. Check Hook Availability

Hooks may be unavailable. Use `callable(getattr(context, "hook_name", None))` before calling one.

### 9-2. Keep Initialization Lightweight

`register()` runs on the main thread at launch. Move expensive trusted work to a worker thread or `run_sandboxed()`.

### 9-3. Contain Failures

Handle expected plugin errors locally so the rest of the app stays usable. Do not log credentials, sensitive arguments, or private user content.

## 10. Current Limitations

- **Marketplace:** Plugins install as ZIP packages from the web or in-app marketplace.
- **Isolation:** A separate Python subprocess provides timeout and exception isolation, not an OS security sandbox.
- **Trust model:** Approved plugins run with Ari's permissions and can reach files, settings, and the network. `run_sandboxed` does not sandbox the plugin itself.

## 11. Notes

- Choose a descriptive filename; it provides the default plugin name.
- Prefix global tool names, for example with `myplugin_`, to avoid collisions.
- Split unrelated responsibilities into separate plugins.
- A change that must modify core files generally belongs in the app rather than a plugin.
