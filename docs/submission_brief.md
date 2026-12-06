# AutoSight AI — Submission Brief & Solution Deck Content

## Prototype Brief (Submission-Ready)
**Project Name:** AutoSight AI — AI-Powered Automotive Visual Fault Detection & Benchmarking Platform  
**Tagline:** *See the Fault. Verify the Intelligence.*  
**Challenge:** Innodata AI Hackathon — Challenge 02: Visual Task Factory  

AutoSight AI is a dual-module platform centered on an automated **Synthetic Visual Task Factory**. Rather than relying on static, unverified image datasets, AutoSight AI programmatically synthesizes diverse automotive engine-bay scenes, injects 9 controlled visual defect types (missing bolts/caps/clamps, displaced hoses/connectors, cracked belts, damaged hoses, oil stains, corroded battery terminals) alongside normal negative controls, generates 7 categories of visual reasoning questions across 3 difficulty levels, and computes **independently verified ground-truth answers** directly from generation metadata. Every challenge package is deterministically validated before being sent to an NVIDIA Vision-Language Model for multi-dimensional scoring (detection, classification, component identification, and strict IoU localization). A companion **Automotive Visual Inspection Assistant** applies the same NVIDIA VLM pipeline to user-uploaded engine photographs with explicit preliminary-observation disclaimers.

## Technology Stack Description
- **Language & Core:** Python 3.11, Pydantic v2 (strict schema validation), NumPy, Pandas
- **Synthetic Vision & Rendering:** Pillow, OpenCV (`opencv-python-headless`)
- **AI / VLM Integration:** NVIDIA API Catalog / NIM via OpenAI-compatible Python SDK (`openai`), base64 multimodal payloads, vision-model capability verification, bounded retries
- **Frontend Dashboard:** Streamlit (dark-charcoal & electric-blue technical UI)
- **Testing & Storage:** Pytest automated suite; local JSON task packages, PNG images, and CSV/JSON benchmark exports

## Slide-by-Slide Solution Deck Outline (<= 5 MB PDF)
1. **Title Slide**: AutoSight AI — *See the Fault. Verify the Intelligence.*
2. **Problem Statement**: Why VLM fault-detection claims need deterministic, leak-free visual benchmarks.
3. **Solution Overview**: Product B (Synthetic Visual Task Factory) + Product A (Automotive Inspection Assistant).
4. **Synthetic Engine & Defect Taxonomy**: 9 components, 4 defect categories, 9 defect types + normal controls.
5. **Independent Ground-Truth & Validation**: Zero-AI ground-truth derivation + 6-point deterministic validator.
6. **NVIDIA VLM Evaluation & Strict Metrics**: Vision-capability guardrails, IoU localization, offline vs. live separation.
7. **Live Demo & Architecture**: 6-page Streamlit dashboard + modular 4-team codebase.
8. **Validation & Roadmap**: Automated Pytest verification, Harbor v0.25.x modular readiness, next steps.
