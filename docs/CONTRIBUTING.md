# Contributing

Thanks for contributing to Ari. Keep changes reviewable, describe their behavior accurately, and test the entry point affected by the change.

## Issues and changes

- For significant changes, start with an issue describing the goal, constraints, and acceptance criteria. Small documentation fixes can go directly into a pull request.
- Use a clear title such as `Docs: Update credential setup instructions`. Common prefixes are `Feat`, `Fix`, `Docs`, `Style`, `Refactor`, `Test`, and `Chore`.
- Describe what changed, what was verified, what remains untested, and any related issues. Do not include API keys, personal runtime files, or private recordings.
- Follow PEP 8 and choose names and docstrings that explain what the code does.

## Verify changes

From the repository root, the original client can be validated with:

```powershell
VoiceCommand\.venv\Scripts\python.exe VoiceCommand\validate_repo.py
VoiceCommand\.venv\Scripts\python.exe VoiceCommand\validate_repo.py --compile-only
```

The first command is the original unit-and-smoke baseline. The second only checks compilation. Select narrower tests for a focused change, and say when real Windows behavior has not been checked.

- Native Windows changes need `test_native_runtime_smoke` and a real Windows check when available. A mocked test cannot establish that a Windows message loop, hotkey, or permission prompt works.
- The original release workflow uses `ARI_SMOKE_SECONDS` and `ARI_SMOKE_REPORT` to check that the installed GUI starts, remains responsive, and exits cleanly. The independent preview build has a separate test scope.
- For local decision changes, see the [dataset runbook](../VoiceCommand/scripts/decision_data/README.md) and [release acceptance checklist](LOCAL_DECISION_ACCEPTANCE.md).
- Mock third-party API requests and model downloads in unit tests. Do not send real credentials or text to a provider as a side effect of running tests.
- For Qt tests, do cleanup and garbage collection on the main thread.

## Localization

Keep user-facing strings separate from values the program compares. The legacy client still contains locale catalogs and its compatibility tests may expect them. An English documentation change does not authorize removing those runtime assets.

- User-facing strings in the original client use `i18n.translator._`. Run `VoiceCommand/scripts/extract_strings.py` and `VoiceCommand/scripts/compile_po.py` when changing cataloged strings.
- Do not translate matching tokens, result prefixes, schema fields, security labels, or identifiers in code: some are compared literally.
- Translate lookup-table values when shown, not at import time before the locale is initialized. The extraction script only discovers literal calls.
- Avoid using `_` as a local variable in a function that uses the translator. Use `unused` instead.
- Some skill metadata is language-specific rather than gettext-based. Preserve existing machine-facing field names unless the code and tests migrate together.

## Keep the docs aligned

Update [README](../README.md), [the documentation index](README.md) and relevant guides when behavior changes. Preserve license and third-party asset notices. Do not advertise options on a build that does not include them. For a translation-only change, test Markdown links and leave runtime files alone.

## Local files

Do not commit `VoiceCommand/.ari_runtime/`, personal settings, `reference.wav`, keys, logs, memory, plugin caches, or generated marketplace files such as `.env.local`, `node_modules/`, `.next/`, and Supabase temporary data. The tracked settings template is `VoiceCommand/ari_settings.template.json`; use it to seed runtime settings when needed.

## Conduct

Be respectful, keep feedback concrete, and raise questions in an issue. Tell reviewers what you did not verify as clearly as what passed.
