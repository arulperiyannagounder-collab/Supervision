# AutoSight AI — NVIDIA Model Readiness & Integration Status

**Audit Date:** 2026-12-06

> **Quality audit addendum (2026-12-06):** The default has since been changed to `nvidia/nemotron-3.5-super-vl-120b-a12b`. NVIDIA's current model page lists Text, Image, and Video inputs and a free endpoint; its API reference uses the same OpenAI-compatible chat-completions URL and image content format. The older `meta/llama-3.2-90b-vision-instruct` model supports images, but NVIDIA marks its free endpoint deprecated. Model catalog and API documentation were checked, but live connectivity and image inference remain unverified because no `NVIDIA_API_KEY` environment variable is configured. Local model allowlist readiness is not presented as proof of live service availability.

## 1. Configuration & Endpoint
- **Base URL (`NVIDIA_BASE_URL`):** `https://integrate.api.nvidia.com/v1` (OpenAI-compatible SDK via `openai.OpenAI`).
- **Configured Default Model (`NVIDIA_MODEL`):** `nvidia/nemotron-3.5-super-vl-120b-a12b`.
- **Credential Variable:** `NVIDIA_API_KEY` (loaded via `python-dotenv` / `os.getenv`, never hardcoded, never sent to the browser, and never logged).

## 2. Vision Capability Guardrail (`engine/nvidia_client.py`)
- `is_vision_capable_model()` verifies the configured model against `KNOWN_VISION_MODELS` (e.g., `meta/llama-3.2-90b-vision-instruct`, `meta/llama-3.2-11b-vision-instruct`, `nvidia/neva-22b`, `nvidia/vila`, `nvidia/llama-3.1-nemotron-nano-vl-8b-v1`, `microsoft/phi-3.5-vision-instruct`, `qwen/qwen2.5-vl-72b-instruct`) and rejects `KNOWN_TEXT_ONLY_HINTS` (e.g., `llama-3.1-70b-instruct`) rather than silently substituting a text-only model.
- The current code no longer infers image support from model-name tokens. A locally reviewed model ID still does not prove endpoint reachability or inference success.

## 3. Multimodal Payload, Retries, & Error Handling
- **Encoding:** `encode_image_base64()` reads local PNG/JPG/WEBP files into `data:<mime>;base64,...` URLs.
- **Message Format:** Standard OpenAI multimodal content array (`{"type": "text", ...}` + `{"type": "image_url", "image_url": {"url": data_url}}`).
- **Timeouts & Retries:** `timeout_seconds=45` (configurable), `max_retries=2` with linear backoff (`1.5s`, `3.0s`) on `RateLimitError`, `APITimeoutError`, and `APIConnectionError`.
- **Failure Accounting:** Failed API calls return `NvidiaResponse(success=False, error_message=...)` and are recorded in `EvaluationResult` with `success=False, overall_correct=False`.

## 4. Current Live Inference Status
- **Status:** **BLOCKED (Credentials Not Present in Environment)**.
- `NVIDIA_API_KEY` is not set in the current environment, so no live NVIDIA inference was executed. Offline pipeline validation was executed instead, and no live accuracy scores are fabricated.

## 5. How to Enable Live Inference
1. Copy `.env.example` to `.env`.
2. Set `NVIDIA_API_KEY=<your_nvidia_nim_key>`.
3. Keep `NVIDIA_MODEL=nvidia/nemotron-3.5-super-vl-120b-a12b` or configure a currently verified vision model.
4. Restart FastAPI (`python -m uvicorn api.main:app --reload --port 8000`) and click **Verify NVIDIA Gateway** in the UI.
