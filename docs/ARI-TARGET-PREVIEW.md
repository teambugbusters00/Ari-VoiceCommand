# Local target preview

Inspired by the visible dry-run distinction in [Freefall](https://github.com/walidboulanouar/freefall/tree/67d375713405aab12cea4bc5eadab121d822af71).
This Ari implementation does not copy or run Freefall code.

In Ari, type the name of one UI element, choose **Highlight target**, then choose a PNG and confirm a request to your local Ollama vision model. A separate preview window displays the proposed rectangle; it is not a desktop overlay or a click. Escape closes the preview. Stop clears queued work and discards an in-flight model result; it does not cancel an HTTP request already being processed by Ollama. The image is not sent to Render.

The detector is the selected local vision model and can be mistaken or return no result. This is separate from Ari's synthetic screen-grounding experiment, and does not add live capture, microphone streaming, remote desktop control, or training.
