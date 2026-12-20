# Ari screen model research

- [ShowUI official training recipe](https://github.com/showlab/ShowUI/blob/main/TRAIN.md) provides GPU LoRA training from ShowUI-2B and a separate ScreenSpot grounding evaluation. The published multi-task recipe also uses mobile and browser data. It is not a recipe for a Windows-specific model.
- [ShowUI-desktop](https://huggingface.co/datasets/showlab/ShowUI-desktop) contains desktop screenshots and target locations. The original dataset card does not declare a license and [the redistribution question](https://github.com/showlab/ShowUI/issues/104) is open. Do not bundle new weights made from these data until redistribution terms are verified.
- [Windows Agent Arena](https://github.com/microsoft/WindowsAgentArena) supplies Windows tasks and evaluators, not a second trainable checkpoint. Keep it out of training. Only use ordinary desktop tasks in a separate test environment. Score completed tasks separately from UI target accuracy.
- [OmniACT](https://huggingface.co/datasets/Writer/omniact) lists MIT metadata; if considered as a substitute, verify the scope and rights for individual third-party screenshots before shipping new weights. No legacy action scripts from the dataset should be executed.
- The existing hosted Windows build workflow is a packaging and unit-test pipeline, not a GPU training environment. Use an explicitly authorized GPU runner and independently reviewed dependencies before running the official training recipe. Keep checkpoints separate from user activity history. A screen model may propose a UI target for review; it must not bypass the local action policy or trigger arbitrary execution.

No dataset-derived weights are included in the Windows preview or the Render relay.
