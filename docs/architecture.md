# AutoSight AI — System Architecture

## Overview
AutoSight AI separates **synthetic benchmark generation & verification** (Product B) from **real-image preliminary visual inspection** (Product A), sharing only the NVIDIA Vision-Language Model client (`engine/nvidia_client.py`) and configuration layer (`config/settings.py`).

## Core Data Flow (Product B — Visual Task Factory)
1. **Scene Generator (`engine/scene_generator.py`)**: Uses a deterministic `random_seed` to lay out 9 automotive engine-bay component types (`engine_block`, `battery`, `battery_terminal`, `hose`, `belt`, `connector`, `clamp`, `cap`, `bolt`) with varied layouts, backgrounds, lighting modes, camera offsets, and scale factors.
2. **Defect Injector (`engine/defect_injector.py`)**: Deep-copies the scene and injects 1 of 9 controlled defects across 4 categories (missing component, misplaced component, visible damage, abnormal appearance) or leaves the scene normal (`none`). Records exact `original_coordinates`, `modified_coordinates`, `bounding_box`, and `visual_evidence`.
3. **Counterfactual Pair Generation (`engine/factory.py`, `engine/schemas.py`)**: `VisualTaskFactory.generate_counterfactual_pairs()` synthesizes paired normal and faulty `VisualTask` packages (`CounterfactualPair`) from the exact same `base_scene`—preserving identical camera offsets, lighting, background, layout, and non-target components while isolating only the injected defect. Each task stores `pair_id`, `counterfactual_role` (`normal` / `faulty`), `normal_task_id`, and `faulty_task_id`, and pairs are persisted under `data/pairs/PAIR_*.json`. Single-task generation (`generate_batch()`) remains preserved.
4. **Image Renderer (`engine/image_renderer.py`)**: Renders the scene deterministically using Pillow, NumPy, and OpenCV (`800x600` PNG).
4. **Question Generator (`engine/question_generator.py`)**: Generates questions across 7 visual reasoning categories and 3 difficulty levels (`easy`, `medium`, `hard`).
5. **Independent Ground-Truth Engine (`engine/ground_truth.py`)**: Computes canonical answers, accepted aliases, quadrant labels, and bounding boxes **strictly from metadata** without calling any AI model. `verify_task_ground_truth()` recomputes expected answers from `scene_metadata` and `defect_metadata` to detect contradictory or tampered task records.
6. **Task & Visual Defect Validator (`engine/task_validator.py`, `VisualValidationResult`)**:
   - **Structural & Metadata Checks (`validate_task`)**: Verifies image existence, exact dimensions, unique `task_id`, non-empty question/ground-truth, bounding-box containment, normal-vs-defective consistency, and independent ground-truth consistency.
   - **Defect-Specific Pixel Verification (`validate_visual_defect`, `validate_counterfactual_pair`)**: Compares normal and faulty counterfactual PNGs using deterministic NumPy/Pillow pixel checks (no secondary AI model):
     - *Isolation*: Ensures pixels outside the defect region (`bounding_box` / `original_coordinates` / `modified_coordinates` + 32px margin) remain unchanged (`outside_changed_fraction <= 0.005`).
     - *Oil Stain*: Verifies darkened patch (`mean_luma_delta <= -3.5`, `roi_changed_fraction >= 0.06`).
     - *Corroded Terminal*: Verifies cyan/greenish/granular variance increase (`green_delta >= 1.0` or `std_delta >= 2.5`).
     - *Displaced Hose / Misplaced Connector*: Verifies visual change at both `original_coordinates` and `modified_coordinates`.
     - *Cracked Belt / Damaged Hose*: Verifies bright fracture/tear pixels (`bright_diff_px >= 8`).
     - *Missing Bolt / Cap / Clamp*: Verifies `present=False` in metadata and significant pixel change at the vacated seat.
   - **Known Limitations**: Pixel-level verification confirms localized visual change consistent with synthetic rendering rules; it does **not** constitute semantic recognition or real-world mechanical diagnosis.
7. **Evaluation Engine (`engine/evaluator.py`, `engine/answer_normalizer.py`, `engine/metrics.py`)**: Submits only the image and question to NVIDIA NIM (or runs `offline_validation` when credentials are absent), normalizes free-form VLM output, scores detection, classification, component ID, strict IoU localization, and keyword-overlap explanation, and exports JSON/CSV reports.

## Four-Member Team Boundaries
- **Member 1**: `engine/component_library.py`, `engine/scene_generator.py`, `engine/image_renderer.py`
- **Member 2**: `engine/defect_injector.py`, `engine/question_generator.py`, `engine/ground_truth.py`, `engine/task_validator.py`
- **Member 3**: `engine/nvidia_client.py`, `engine/answer_normalizer.py`, `engine/metrics.py`, `engine/evaluator.py`
- **Member 4**: `dashboard/*`, `inspection/*`, `app.py`, `tests/*`, `docs/*`
