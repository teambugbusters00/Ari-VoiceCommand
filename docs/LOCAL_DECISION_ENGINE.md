# Ari Local Decision Engine: Design Proposal

> English abridgment of the upstream design dated September 21, 2026, for `DO0OG/Ari-VoiceCommand` at `f7cc6d35d284bea5e6f42bca5076cb7280974b2a`. This is a historical proposal, not a claim about the installed preview, current products, or independently reproduced results. See [Deployment Record](LOCAL_DECISION_DEPLOYMENT.md) for reported results and [Pre-release Acceptance](LOCAL_DECISION_ACCEPTANCE.md) for release checks.

## 1. Summary

Ari needs fast, structured decisions for common voice commands, not another generator. Before calling its usual language model, it can classify a request locally and return a choice, probabilities, confidence, and whether it abstained. Only narrow, approved operations should use a high-confidence fast path; ambiguous, complex, or consequential requests fall back without bypassing safety checks. The working names are Ari MicroJev and AriS1.

## 2. What is Jev?

### 2.1 Overview

The original proposal describes TypeSafe AI's Jev as a hosted System One model announced on September 15, 2026. Rather than generating text token by token and parsing it, Jev takes a state, an instruction, and a defined set of options and returns a typed probabilistic decision. Its provider reported approximately 70–500 ms end to end, including network time; that is a vendor figure, not Ari's local benchmark.

### 2.2 Three primitives

- **Choice** selects among alternatives and can return the distribution over candidates.
- **Noul** provides a probability for a yes/no question. A risk estimate can inform, not authorize, an action.
- **Score** returns probabilities over ordered categories and a weighted score, useful for signals such as complexity or urgency.

### 2.3 Why this matters for Ari

A typed response avoids free-form parsing and makes thresholds and abstention explicit. Ari can use just Choice for initial intent routing and leave all natural-language generation to the existing assistant.

## 3. Why not use Jev directly?

The proposal describes Jev at the time as a paid hosted API without openly released weights. Depending on it would introduce service availability, online operation, and per-call cost. The project goal is to reproduce the useful pattern locally on a deliberately smaller space, not to clone the commercial system or assume its API terms or availability today.

## 4. Open and local alternatives considered

| Candidate | Role in the proposal |
|---|---|
| `vinnylarouge/jevlike` | Research reference for locally implemented typed probabilistic decisions. Useful for interface ideas; benchmark and package size are not substitutes for testing Ari on its own utterances. |
| `olanotolu/jevbetter` | Reference for lightweight one-pass scoring across options; more directly relevant to Ari's option-ranking approach than a large text generator. Treat published benchmark numbers as project self-reports. |
| CUA-S1 / CUA-S1-FORMS | Research context for structured decisions; do not require a general-purpose desktop or vision model merely to route common text intents. |
| `wfzyx/von` and `jaredpalmer/kev` | Community design references for Jev-like interfaces. Evaluate packaging, latency, and adaptation to Ari's candidate set before adopting either. |
| NanoJev, LitJev, systemone-lite, and Qwen-based reproductions | Useful follow-up references; assess the actual model runtime, memory, and local inference costs rather than assuming that a small label implies a small deployment. |
| Multilingual GLiNER2.x family | Possible future entity or argument-assistance baseline; not necessary for the first local Choice model. |

## 5. Goal: a tiny Ari-specific System One layer

Focus on Korean, English, and Japanese commands already understood by Ari. The initial target is a narrow set such as time or volume, not open-world planning or a replacement for the assistant. The classifier reports evidence. The application owns authorization.

## 6. Recommended architecture

```text
Speech recognition or typed request
    -> existing deterministic registry
    -> optional local intent decision
    -> argument parser and existing execution policy
    -> approved direct handling, or ordinary conversation fallback
```

Retain the current flow if the local engine is disabled, missing, uncertain, or unsupported. Avoid double dispatch where a direct action and fallback both run.

## 7. Three decision stages

1. **Deterministic fast rules:** Keep current exact or reliable patterns and established priority.
2. **Ari MicroJev:** Propose an intent from bounded candidates with a calibrated margin and a clear `unknown_or_complex` option.
3. **Existing LLM/Agent:** Handle conversations, questions, multi-step and ambiguous requests, and all abstentions via established safeguards.

## 8. Model design

### Baseline A: character n-grams and a linear classifier

Start with hashed or TF-IDF Unicode character 2–5 grams and logistic regression or linear softmax. Calibrate separately. A small linear model can run using NumPy or ONNX without a GPU or tokenizer vocabulary. Expect weaker generalization on novel paraphrases and new plugin descriptions.

### Baseline B: one-pass option scorer

If the first baseline is insufficient, compare a `jevbetter`-inspired compact encoder with option-to-option and context-to-option scoring. Start with embedding widths of 48, 64, or 96; one or two layers; two or four heads; 8K, 16K, or 32K hash buckets; and roughly 128–256 context features. Test on the same partitions and pick the smallest model that meets the criteria.

## 9. Resource targets

| Measure | Initial target |
|---|---|
| Default runtime | CPU only, no CUDA initialization |
| Model | Preferred at most 20 MB; hard target 50 MB |
| Additional steady-state RSS | Preferred 50 MB or less; acceptable up to 100 MB |
| Warm p50 | 5 ms or less preferred |
| Warm p95 | 20 ms target |
| Warm p99 | 40 ms acceptable |
| Idle CPU | No polling or continuous inference |

Measure the full runtime overhead and distinguish cold starts from warm requests. Use ONNX Runtime, NumPy, or a compact scorer if a larger ML runtime consumes too much memory.

## 10. Why CPU by default?

Ari may be open during work or gaming. Reserving hundreds of megabytes to a gigabyte or more of VRAM for occasional routing would be a poor default. An optional experimental accelerator can be separately chosen and measured; the basic feature remains CPU-only and idle between requests.

## 11. Input and output API

`choice(state, instruction, choices)` returns a `DecisionResult` containing the selected identifier, candidate probabilities, calibrated confidence, top-two margin, source, and latency in milliseconds. Candidate names must match real registered tools. An illustrative time query might return `get_current_time`, confidence 0.96, margin 0.92, source `ari_s1`, and 3.1 ms; these are example values, not observed performance. Implement Choice first; defer `noul()` and `score()`.

## 12. Confidence and policy

A raw softmax score is not a reliable probability of correctness. Calibrate using held-out data, measure expected calibration error and Brier score, and inspect reliability diagrams. The proposal gives 0.92 calibrated confidence and 0.30 top-two margin as illustrative starting thresholds for narrowly allowed, reversible actions.

Medium-risk classes are routing hints only and remain subject to ordinary safety checks. A high confidence score never authorizes irreversible, privacy-sensitive, external, or unrestricted operations. Keep hard exclusions and the application's confirmation policy in force regardless of model performance.

## 13. Unknown and abstention

Include `unknown_or_complex` as a first-class candidate. Abstain if scores are too close or weak, the selected action is outside policy, multiple intents are present, or validation fails. No action based on a guess is better than choosing a confidently wrong handler.

## 14. Dataset design

Include Korean, English, and Japanese and track quality by language. Collect clear utterances, conversational phrasing, simulated speech-recognition errors, hard negatives, and compound requests. Useful negatives include asking not to disclose the time, asking about the time in another city, or asking to adjust volume and then capture the screen. Avoid private user transcripts unless separately authorized. Keep generated variants identifiable and report them separately from representative held-out examples.

## 15. Prevent data leakage

Split by underlying utterance family, not by row. Keep translations and generated variants with their original family so related phrasing cannot bridge partitions. Preserve split assignments for established families across revisions; keep training, calibration, validation, and measurement-only reserve data separate. Do not optimize against the reserve set.

## 16. Integration with the Ari codebase

The existing `CommandRegistry` performs priority-based matching and falls back to `AICommand`. Integrate a bounded local decision after deterministic matches and before the assistant's ordinary conversation call. A disabled integration must leave the existing behavior unchanged.

Reuse intent/tool mappings in `VoiceCommand/agent/tool_selection.py` and existing Korean, English, and Japanese rule data in `VoiceCommand/agent/llm_router.py`; avoid parallel registries. Translate new user-facing strings into the supported catalogs with a shared msgid, as described in [Contributing](CONTRIBUTING.md).

## 17. Argument extraction is separate

The classifier chooses an intent. Code parses and validates exact numbers, dates, and targets; a conversation model generates text separately. A simple volume utterance can be classified as volume adjustment, then parsed for direction and a bounded amount. Reject missing or ambiguous arguments rather than inventing them. A classifier confidence score does not validate the parsed target.

## 18. Plugin tool support

Keep the first release to known candidates with established permissions. A later opt-in experiment can score trusted plugin descriptions dynamically, but new candidates do not inherit permissions or qualify for immediate execution by default. Unknown and unsupported plugins fall back.

## 19. Suggested file structure

Separate decision code, candidate metadata, argument/policy integration, model artifacts, and evaluation. Keep immutable model resources in `VoiceCommand/resources/decision/`, offline dataset and measurement tools under `VoiceCommand/scripts/decision_data/`, and focused tests in `VoiceCommand/tests/`.

## 20. Why avoid PyTorch in the shipped runtime?

The training framework need not be the Windows runtime. For a small classifier, Python dependencies, disk size, initialization time, and memory can be larger concerns than the model itself. Train offline as appropriate and ship a minimal NumPy or ONNX runtime after benchmarking.

## 21. Model artifact safety

Store weights in a non-executable format, such as a NumPy archive read with pickle disabled or a reviewed ONNX model. Validate expected shape, schema, version, finite calibration parameters, and checksum before loading. A digest verifies consistency with trusted metadata; it is not a substitute for authentic release provenance. Missing or invalid files must cause safe fallback.

## 22. Benchmark plan

- **Accuracy:** Report per-language scores and per-intent confusion matrices.
- **Selective accuracy:** Report coverage and incorrect direct decisions beside selective accuracy.
- **Compound requests:** Separate single actions, multiple actions, conversation, questions, ambiguous requests, and tasks requiring ordinary agent handling.
- **Speech noise:** Include spacing errors, dropped particles, phonetically similar phrases, different number renderings, and transliterated app names.
- **Performance:** Measure cold start, warm p50/p95/p99, peak and steady RSS, CPU time, and model load time on low-end laptop and desktop CPUs as well as a typical development machine; include GPU-disabled testing.

## 23. Initial adoption criteria

Target at least 99% selective accuracy on high-confidence eligible requests, not safety bypasses. Covering only 30–60% of simple requests is acceptable if the rest reliably falls back. Aim for model size at most 50 MB, zero default GPU usage, negligible background CPU, and warm p95 of 20–30 ms or better.

## 24. Implementation phases

| Phase | Focus |
|---|---|
| 0 | Benchmark harness and reproducible partitions |
| 1 | Linear CPU-only micro router |
| 2 | Tiny option scorer if justified by measurement |
| 3 | Integrate the optional decision path with current routing |
| 4 | Record decisions in shadow mode, without taking action |
| 5 | Enable a narrow safe fast path only after argument and policy checks |
| 6 | Evaluate trusted plugin candidates without widening permissions by default |

## 25. Fallback

Use the ordinary Ari conversation path when the model is absent, fails validation, cannot load, throws during inference, returns low confidence or unknown, encounters multiple intents or an unsupported plugin, or its argument parser fails. The model is an optional component, not a prerequisite for running Ari.

## 26. Final recommendation

Keep rule-based routing, benchmark a character n-gram model on real task-specific utterances, then consider a tiny option scorer only if the linear model is not enough. Calibrate before enabling any narrowly allowed direct path. Do not ship a 300M–600M model merely to reproduce a design pattern. Preserve ordinary fallback for complicated requests.

## 27. Research references

- [TypeSafe AI: Introducing System One Models & Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev) and [TypeSafe AI](https://typesafe.ai/)
- [jevlike](https://github.com/vinnylarouge/jevlike), [jevbetter](https://github.com/olanotolu/jevbetter), [von](https://github.com/wfzyx/von), [kev](https://github.com/jaredpalmer/kev), and [LitJev](https://github.com/zhengxuyu/litjev)
- [CUA-S1 research family](https://github.com/trycua/cua/tree/main/libs/cua-s1)
- [Community research tracker](https://github.com/AnotiaWang/awesome-jev)

Many community projects are early research; repeat benchmarks on Ari's data before adopting reported results.

## 28. Ari source references

Sources as reviewed at upstream commit `f7cc6d35d284bea5e6f42bca5076cb7280974b2a`:

- [LLM router](https://github.com/DO0OG/Ari-VoiceCommand/blob/f7cc6d35d284bea5e6f42bca5076cb7280974b2a/VoiceCommand/agent/llm_router.py) and [provider](https://github.com/DO0OG/Ari-VoiceCommand/blob/f7cc6d35d284bea5e6f42bca5076cb7280974b2a/VoiceCommand/agent/llm_provider.py).
- [AICommand](https://github.com/DO0OG/Ari-VoiceCommand/blob/f7cc6d35d284bea5e6f42bca5076cb7280974b2a/VoiceCommand/commands/ai_command.py) and [CommandRegistry](https://github.com/DO0OG/Ari-VoiceCommand/blob/f7cc6d35d284bea5e6f42bca5076cb7280974b2a/VoiceCommand/commands/command_registry.py).
- [Tool schemas](https://github.com/DO0OG/Ari-VoiceCommand/blob/f7cc6d35d284bea5e6f42bca5076cb7280974b2a/VoiceCommand/agent/tool_schemas.py), [tool selection](https://github.com/DO0OG/Ari-VoiceCommand/blob/f7cc6d35d284bea5e6f42bca5076cb7280974b2a/VoiceCommand/agent/tool_selection.py), and [SafetyChecker](https://github.com/DO0OG/Ari-VoiceCommand/blob/f7cc6d35d284bea5e6f42bca5076cb7280974b2a/VoiceCommand/agent/safety_checker.py).

## 29. One-sentence summary

Ari needs a small, CPU-only decision layer that classifies familiar local commands, abstains on uncertainty, and makes ordinary requests faster without replacing existing safeguards.
