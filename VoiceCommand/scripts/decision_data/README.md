# Local classification baseline

This is the original client's local decision-engine runbook, not the restricted Windows preview. It uses Python 3.11, NumPy, and psutil. Run the existing project commands from `VoiceCommand/`.

```powershell
.venv/Scripts/python.exe -m scripts.decision_data.gold_data
.venv/Scripts/python.exe -m scripts.decision_data.build_dataset --output scripts/decision_data/dataset.jsonl
.venv/Scripts/python.exe -m scripts.decision_data.train --output resources/decision --augment
.venv/Scripts/python.exe -m scripts.decision_data.evaluate --gold
.venv/Scripts/python.exe -m scripts.decision_data.benchmark
.venv/Scripts/python.exe -m scripts.decision_data.evaluate
.venv/Scripts/python.exe -m scripts.decision_data.split_dataset --check-manifest
.venv/Scripts/python.exe -m scripts.decision_data.robustness
.venv/Scripts/python.exe -m scripts.decision_data.validate_release
```

## Release checks

`validate_release` evaluates the existing model under `resources/decision/`; it does not retrain. It checks weight and data hashes, label and candidate consistency, split records and leakage, language-specific precision, and result-artifact alignment. A failed check blocks the original executable build.

Development gates require at least 50 direct selections overall and 10 per language. The strict release gate requires 100 overall and 30 per language, no unreviewed rows in the two review sets, and minimum reviewed counts. See the [release acceptance guide](../../../docs/LOCAL_DECISION_ACCEPTANCE.md) for the exact process. Re-run evaluation and benchmark commands after changing a model. Do not treat unreviewed data as final certification.

## Fixed splits

`split_manifest.json` records the split for each example family. Wording variants must not cross train, calibration, or test. `--check-manifest` rejects new or changed assignments; use `--write-manifest` only for reviewed additions and keep existing assignments stable. If a family name changes, migrate its manifest entry explicitly.

## Evaluation data and metrics

- The legacy data contains Korean, English, and Japanese examples. Variations of a template belong to the same family. The generated data is not a measurement of real users' speech.
- `gold.jsonl` is evaluation-only. Reserve its sentences and families from training and calibration. Pending human review is not an approved evaluation label.
- Train on the training split; select temperature on calibration only. Use the fixed test to report results, not tune settings.
- Report metrics by row, family, and label/language. Audit wrong direct selections separately using the policy-gated results. Preserve `evaluation.json`, `benchmark_results.json` and their hashes with a model change.
- `robustness.py` uses alternate seeds 131, 271, and 911 as a check against dependence on one split. It does not replace the official release evaluation.

## Legacy runtime

The deployed weights and configuration are `resources/decision/weights.npz` and `config.json`. Keep hashes and provenance. The original modes are `off`, `shadow`, and `fast`. Shadow evaluates without executing; fast processing remains subject to confidence, parsing and the existing local command policy. Adding a new model does not extend permissions or justify adding an action.

## Historical experiments

The initial baseline used 1,136 phrases in 182 families. Its historical accuracy was 41.25%; selected predictions covered just 0.78%, so that sample did not justify a release. Later feature comparisons held back candidates that improved aggregate accuracy but produced wrong direct selections. Use the current evaluation artifacts rather than comparing numbers from different historical splits.

The generator preserves meaning across pronunciation, formatting and recognition-noise variants. It does not guess a missing object from context, and it rejects transformations that change the meaning. Do not use artificial benchmark accuracy as a claim about microphone recognition or complete assistant behavior.
