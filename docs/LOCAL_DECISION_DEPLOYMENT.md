# Local Decision Resource Deployment Record

The measurements below are historical results recorded by the original release authors. An English documentation update does not repeat or independently verify them.

## Improved coverage for direct requests (#139)

Eight expression families (two per tool, with Korean, English, and Japanese variants) added target modifiers such as “system output volume” and purpose clauses such as “so I can take meeting notes.” The four tools are current time, running apps, screenshots, and volume. The new family names sort after existing ones within each label. No existing split assignment changed, including when reconstructed from an empty record. Two new families went to test (7,217 to 7,293 rows). Training still used `--augment`, 160 epochs, and 8,192 buckets; the threshold remained 0.92 and the margin 0.30.

| Metric (same 7,293-row test set) | Previous model | Updated model |
|---|---:|---:|
| Direct selections | 343 (ko 121 / en 93 / ja 129) | 362 (ko 124 / en 108 / ja 130) |
| Incorrect selections | 0 | 0 |
| Accuracy | 0.8201 | 0.8180 |
| ECE | 0.0524 | 0.0505 |
| Direct selections in text acceptance (1,137 rows) | 35 | 42 |

The 369-row measurement-only reserve set moved from 0.6206 to 0.6179 accuracy, a one-row difference. Four direct decisions and zero incorrect selections in this comparison were unchanged.

## Previous release assessment

The variant generator was extended from Korean alone to English and Japanese. The authors regenerated the augmented weights in `VoiceCommand/resources/decision/`. Threshold 0.92 and margin 0.30 were unchanged.

### Test partition (n=7,217)

| Gate | Selected | Coverage | Selective accuracy | False direct | Unknown selected incorrectly |
|---|---:|---:|---:|---:|---:|
| None | 3,780 | 0.5238 | 1.0000 | 0 | 0 |
| Existing rules | 3,559 | 0.4931 | 1.0000 | 0 | 0 |
| Direct execution policy | 3,556 | 0.4927 | 1.0000 | 0 | 0 |

Accuracy was 0.8182, ECE 0.0524, and Brier score 0.2438. Language counts changed from 2,748 Korean, 391 English, and 412 Japanese to 2,607 Korean, 2,095 English, and 2,515 Japanese. English and Japanese grew by approximately five to six times and contain generated variants, so per-language comparisons with the preceding release are not like-for-like on this partition. Use the reserve partition instead.

Compared with the preceding release, aggregate accuracy moved from 0.8082 to 0.8182 (+0.99 percentage points) and direct execution coverage from 0.4647 to 0.4927 (+2.80 points). ECE worsened by 0.0054, from 0.0470 to 0.0524. The false-direct count remained zero at every gate.

### Reserve partition (n=369; 123 per language)

| Metric | Previous release | Updated release |
|---|---:|---:|
| Accuracy | 0.5772 | 0.6206 |
| Korean | 0.6423 | 0.6504 |
| English | 0.5772 | 0.6585 |
| Japanese | 0.5122 | 0.5528 |
| Direct execution coverage | 0.1301 | 0.1491 |
| False direct | 3 | 4 |

Accuracy improved for all three languages but there was one additional false-direct prediction.

| Input (translated or glossed where necessary) | Expected | Predicted | Confidence |
|---|---|---|---:|
| Close the Chrome window | close_app | focus_window | 0.989 |
| Open a fresh Chrome window | launch_app | focus_window | 0.979 |
| Close the Chrome window (Japanese source) | close_app | focus_window | 0.998 |
| Open Chrome, find jazz on YouTube, and play it (Korean source) | unknown_or_complex | play_youtube | 0.973 |

The first three errors reflect biased vocabulary: the English word “window” and its Japanese equivalent appeared in the focus label but not in the launch or close labels. Augmentation raised the number of rows with the relevant words from 112 to 1,296, pushing the second prediction over the threshold.

| Attempt (all reverted) | Families added | False direct on test | False direct on reserve |
|---|---:|---:|---:|
| Release baseline | 0 | 0 | 4 |
| Add window expressions to launch | 1 | 111 | 3 |
| Add launch and close seed families | 2 | 118 | 4 |
| Replace existing hard negatives with window phrases | 0 | 12 | 4 |

Adding families shifted the round-robin positions in `assign_family_splits` and moved existing families. The third attempt changed only text in an existing training family, added four training rows, and still raised false directs from zero to twelve. Zero errors on one partition are not guaranteed by design. Stabilize split assignments before revisiting this weakness. Do not train on reserve examples; keep the four findings for Phase 5 argument validation and policy work.

## Language operations in the variant generator

The original generator produced no variants outside Korean. The update introduced language-specific operation tables. Outputs matched the previous version for all 983 clean Korean utterances.

| Operation | Korean | English | Japanese |
|---|---|---|---|
| Omit particle/article | Object particle | Article | Object particle |
| Vary inflection/request style | Formal or informal ending | Placement of request marker | Te-form ending |
| Swap object and predicate | Yes | No | No |
| Insert hesitation | Yes | Yes | Yes |
| Repeat a disfluency | Yes | Yes | Yes |
| Simulate dictation errors | Yes | Yes | Yes |
| Remove whitespace | Yes | Join compounds | Yes |
| Over-segment | Yes | Split compounds | Space after particle or stem |
| Vary letter case | No | Yes | No |
| Change number notation | Hangul or digits | Words or digits | Kanji or digits |
| Remove punctuation | Yes | Yes | Yes |

The dataset grew from 16,523 to 35,591 rows: 12,808 Korean, 12,334 Japanese, and 10,449 English. No generated variant collided with a different candidate.

## Generated artifacts

| Field | Value |
|---|---|
| Dataset version | `decision-dataset-v2` |
| Augmentation | `true` |
| Calibration | `temperature-nll-v1` |
| Temperature | `1.1050137103527577` |
| Training / calibration / test rows | `18661 / 9947 / 7293` |
| Rows used | `20299` |
| Candidates | `41` |
| Training dataset SHA-256 | `7a73072ae4386101fa4a36a4ae6023d2365b424d590430cf0045b1f430f0c9e2` |
| Weights SHA-256 | `21c11b92282b46e7091bd40fb538b82ed064596585b67633098c6f1feb183e03` |

The original authors report that the `config.json` checksum matched `weights.npz`, with 41 candidates, 8,192 buckets, and a positive calibration value. Runtime writes used a temporary directory.

## Phase boundary

Phase 1 was considered complete for policy and call wiring, including the allowlist, permanent exclusions, and `off`, `shadow`, `fast`, and `adaptive` modes. The application default at the time was `fast`, unlike the original proposal's `shadow` default.

Direct action belongs at the Phase 5 boundary. A model decision is held in memory and is not enough to authorize execution without argument validation and safety policy. The update changed decision data and artifacts without bypassing the ordinary safety flow.

## Historical verification

`Ari.exe --ari-whisper-worker-self-test ko <report-file>` checked only the bundled worker and its stdin/stdout communication (`worker_ipc_only`), not transcription, loading a model, or using a microphone. That check cannot replace human review or voice acceptance on a release PC.

The original authors report running the following from the `VoiceCommand` directory:

```text
py -3.11 -m unittest discover -t . -s tests -p "test_*.py"
```

They recorded `Ran 585 tests in 37.339s`, `OK (skipped=1)`, and exit code 0. `ARI_APP_DATA_DIR` was isolated in a temporary directory and removed afterward.

| Language | Passes on 28 previously unseen colloquial or noisy sentences | Previous release |
|---|---:|---:|
| Korean | 11 / 11 | 10 / 11 |
| English | 8 / 9 | 8 / 9 |
| Japanese | 7 / 8 | 6 / 8 |
| Total | 26 / 28 | 24 / 28 |

A colloquial Korean question about the current time and a Japanese volume request with a dictation error passed after previously failing. The remaining misses were “Could you open the Chrom window” (`focus_window`, 0.888) and a Japanese “tell me in thirty minutes” utterance (`get_current_time`, 0.390). Neither reached the 0.92 threshold for direct handling.
