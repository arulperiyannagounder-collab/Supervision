# AutoSight AI — Benchmarking & Ground-Truth Methodology

## 1. Deterministic Synthetic Generation
Every generated challenge is keyed by an integer `random_seed`. Given the same seed, `SceneGenerator`, `DefectInjector`, and `ImageRenderer` produce identical metadata and pixel output, ensuring full reproducibility.

## 2. Independent Ground Truth
Ground truth is never generated or verified by the evaluated VLM. Instead, `GroundTruthEngine` derives answers directly from `SceneMetadata` and `DefectMetadata`:
- **Defect Presence**: `true` iff `defect_metadata is not None`.
- **Localization**: Computed from the exact injected `bounding_box` and its image quadrant (`upper_left`, `upper_right`, `lower_left`, `lower_right`, `center`).
- **Component & Defect Type**: Mapped deterministically from `ComponentType` and `DefectType` enums plus controlled synonym lists.

## 3. Strict Evaluation Rules
- **No Vague Localization Passes**: When a ground-truth bounding box exists, `score_localization` requires a predicted bounding box with Intersection over Union (`IoU >= 0.25`). Mentioning a vague region name alone scores `0.0` IoU and `False`.
- **No Silent Text-Only Fallback**: `is_vision_capable_model()` blocks known text-only models (e.g., `llama-3.1-70b-instruct`) rather than silently substituting a non-vision endpoint.
- **Honest Failure Accounting**: API timeouts, rate limits, and missing-key offline runs are never counted as correct predictions.
- **Heuristic Explanation Label**: Explanation scoring uses transparent token overlap against `ground_truth.visual_evidence` and is reported separately from deterministic metrics.
