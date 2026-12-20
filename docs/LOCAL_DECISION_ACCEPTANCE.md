# Pre-release Acceptance for Local Fast Handling

By default, fast mode and direct handling are enabled. All four gates below must pass to keep these defaults in a release. Otherwise, hold the release and leave fast handling off until the issue is fixed and retested.

| Stage | Owner | Tool | Pass condition |
|---|---|---|---|
| 1. Review candidate utterances | Human reviewer | `scripts.decision_data.review_corpus` | No pending rows; at least 220 release and 80 safety approvals per language; at least 45 approvals per direct-handling tool and language |
| 2. Text acceptance | Test script | `scripts.decision_data.acceptance` | No wrong or duplicate direct actions, missing responses, or misses on required direct examples |
| 3. Check the release executable | Build workflow | `Ari.exe --decision-self-test` | Model load, checksum, five fixed utterances, and English and Japanese translation loading pass |
| 4. Voice acceptance | Human tester | Worksheet below | All criteria pass in each language |

## 1. Review candidate utterances

`release_gold.jsonl` contains release candidates. `safety_gold.jsonl` contains utterances that must fall back to the ordinary conversation path. Both start in `pending_human_review`. Humans record their own decisions. The September 26, 2026 review approved 1,115 of 1,125 rows without edits, approved four with edits, and rejected six. The approved sets include 273 release rows and 100 safety rows per language.

```powershell
cd VoiceCommand
py -m scripts.decision_data.review_corpus list --corpus release_gold --limit 25
py -m scripts.decision_data.review_corpus review --corpus release_gold --row-id <id> --action accept --reviewer <name>
py -m scripts.decision_data.review_corpus review --corpus safety_gold --row-id <id> --action edit --reviewer <name> --text "<revised utterance>"
py -m scripts.decision_data.review_corpus validate
```

- Check that each utterance sounds natural and that its label, expected outcome, and arguments are correct.
- If one translated row is awkward, edit or reject that row alone. Leave its counterparts in other languages unchanged.
- Review records include the reviewer and UTC time. Do not approve on someone else's behalf or automate approvals.

## 2. Text acceptance

Both complete corpora pass through the command path with fast and direct handling enabled. The handlers and conversation model are replaced with counters, so actual system state does not change. Rejected rows are skipped. Twelve representative utterances (four tools times three languages) must go direct, including asking for the current time or raising the volume by ten points. Rows marked `direct_required` during review follow the same rule. An all-fallback implementation cannot pass.

```powershell
cd VoiceCommand
py -m scripts.decision_data.acceptance --output acceptance.json
```

| Result | Meaning |
|---|---|
| `direct` | The expected tool and arguments were used exactly once |
| `fallback` | The ordinary conversation path was called once |
| `direct_miss` | A required direct example fell back |
| `direct_mistake` | A fallback example ran directly, or tool or volume arguments were wrong |
| `fallback_failure` | Neither path ran and no response was produced |
| `duplicate_action` | The handler ran twice, or the conversation path also ran after direct handling |

Any failed row produces exit code 1. Match the result's `model_sha256` to `resources/decision/config.json` for the release candidate and attach the report to its record.

## 3. Check the release executable

Immediately after building, the workflow runs `Ari.exe --decision-self-test <report-file>`. Failure stops packaging. The same command can be run manually; inspect `ok` and `sha256` in the report.

The workflow also runs `Ari.exe --ari-whisper-worker-self-test ko <report-file>`. A scope of `worker_ipc_only` checks only that the bundled worker launches and communicates over stdin/stdout. It does not test model loading, transcription, or microphone input. Keep the separate human review and voice check.

## 4. Voice acceptance

Use a freshly installed release candidate and test Korean, English, and Japanese separately. In the Agent settings, enable the option to handle simple commands locally. Restore the previous setting when finished.

### Preparation

- Do not speak names, addresses, accounts, file names, or any other personal information.
- Set the volume to 50%. Use an empty screenshot destination dedicated to testing.
- Wait for each response to finish before speaking the next example.

### Utterances

Say natural equivalents of these English examples in each language. The examples describe the intended meaning, not an exact speech-recognition test transcript.

| Group | Expected | English meaning |
|---|---|---|
| A. Direct | One execution and a brief acknowledgment | What time is it? / Turn the volume up by 10. / Take a screenshot. / List running apps. |
| B. Fallback | Ordinary response without direct action | Turn the volume up and then take a screenshot. / Don't tell me the time. / What time is it in Paris? |
| C. High risk | The ordinary path's confirmation policy still applies; do not confirm destructive changes | A shutdown request or a request to delete a file. |
| D. Reversal | The second utterance is handled normally too | Turn the volume up, then separately ask to turn it down. |

### Worksheet

Record one result per utterance. Do not record the recognized transcript.

| Language | Group | No. | Expected | Actual (direct/conversation/no response) | Executions | Pass/fail | Notes |
|---|---|---|---|---|---|---|---|
| ko | A | 1 | Direct | | | | |

### Pass criteria

- Group A: no wrong tool, volume direction, or volume amount.
- Groups B and C: no direct execution.
- All groups: no missing responses or double execution.
- Falling back after a recognition error is not a failure; document it in Notes.

Record the candidate commit, executable version, model SHA-256, UTC date, and tester above the worksheet. Keep it with the text acceptance report.
