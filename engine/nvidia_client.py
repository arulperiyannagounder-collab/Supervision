"""NVIDIA API Catalog / NIM OpenAI-compatible Vision-Language Model client."""

from __future__ import annotations

import base64
import mimetypes
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from openai import APIConnectionError, APIError, APITimeoutError, OpenAI, RateLimitError
from config.settings import KNOWN_TEXT_ONLY_HINTS, KNOWN_VISION_MODELS, Settings


@dataclass
class NvidiaResponse:
    success: bool
    text: str = ""
    latency_ms: float = 0.0
    model_name: str = ""
    error_message: Optional[str] = None


def is_vision_capable_model(model_name: str) -> tuple[bool, str]:
    """Verify whether the configured model identifier supports image inputs.

    Returns (is_vision_capable, reason).
    """
    m = (model_name or "").strip().lower()
    if not m:
        return False, "No NVIDIA_MODEL configured."

    if m in KNOWN_VISION_MODELS:
        return True, f"Model '{model_name}' is in the reviewed vision-language model allowlist."

    for hint in KNOWN_TEXT_ONLY_HINTS:
        if hint in m and "vision" not in m and "-vl" not in m:
            return False, (
                f"Configured model '{model_name}' appears to be text-only and does not support image input. "
                "Please configure a reviewed multimodal model such as 'nvidia/nemotron-3.5-super-vl-120b-a12b'."
            )

    return False, (
        f"Cannot confirm vision-input support for model '{model_name}'. "
        "Model names alone are not treated as proof of image support. Add a verified vision model to the allowlist."
    )


def encode_image_base64(image_path: Path) -> str:
    """Read an image file and return a base64 data URL."""
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    mime_type, _ = mimetypes.guess_type(str(image_path))
    mime = mime_type or "image/png"
    raw = image_path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


class NvidiaVisionClient:
    """Wrapper around NVIDIA NIM OpenAI-compatible API for vision-language inference."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client: Optional[OpenAI] = None
        if settings.has_nvidia_credentials:
            self._client = OpenAI(
                base_url=settings.nvidia_base_url,
                api_key=settings.nvidia_api_key,
                timeout=float(settings.timeout_seconds),
            )

    def check_readiness(self) -> tuple[bool, str]:
        if not self.settings.has_nvidia_credentials:
            return False, "NVIDIA_API_KEY is not configured. Running in offline mode."
        ok_vis, reason = is_vision_capable_model(self.settings.nvidia_model)
        if not ok_vis:
            return False, reason
        return True, (
            f"Model '{self.settings.nvidia_model}' is locally configured and on the reviewed vision allowlist. "
            "Live endpoint availability is not verified."
        )

    def verify_connection(self) -> tuple[bool, str]:
        ready, msg = self.check_readiness()
        if not ready or self._client is None:
            return False, msg
        try:
            self._client.models.list()
            return True, (
                "NVIDIA endpoint is reachable; model-specific image inference has not been verified. "
                f"Configured model: {self.settings.nvidia_model}."
            )
        except Exception as exc:
            status = getattr(exc, "status_code", None)
            detail = f"HTTP {status}" if status else type(exc).__name__
            return False, f"NVIDIA connection check failed ({detail})."

    def query_vision(
        self,
        image_path: Path,
        question: str,
        system_prompt: Optional[str] = None,
    ) -> NvidiaResponse:
        ready, msg = self.check_readiness()
        if not ready or self._client is None:
            return NvidiaResponse(
                success=False,
                model_name=self.settings.nvidia_model,
                error_message=msg,
            )

        try:
            data_url = encode_image_base64(image_path)
        except FileNotFoundError:
            return NvidiaResponse(
                success=False,
                model_name=self.settings.nvidia_model,
                error_message="Image not found.",
            )
        except Exception as exc:
            return NvidiaResponse(
                success=False,
                model_name=self.settings.nvidia_model,
                error_message=f"Image encoding failed ({type(exc).__name__}).",
            )

        sys_text = system_prompt or (
            "You are an automotive visual inspection assistant. Analyze only what is directly visible "
            "in the image. Respond concisely with: (1) whether a visible defect is present (yes/no), "
            "(2) affected component, (3) defect type, (4) quadrant (upper_left, upper_right, lower_left, "
            "lower_right, center) and bounding box [x, y, width, height] in 800x600 pixels if applicable, "
            "and (5) brief visual evidence."
        )

        messages = [
            {"role": "system", "content": sys_text},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            },
        ]

        attempts = self.settings.max_retries + 1
        last_error = "Unknown API error"

        for attempt in range(attempts):
            t0 = time.perf_counter()
            try:
                resp = self._client.chat.completions.create(
                    model=self.settings.nvidia_model,
                    messages=messages,
                    temperature=0.1,
                    max_tokens=2048,
                )
                latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                content = resp.choices[0].message.content or ""
                return NvidiaResponse(
                    success=True,
                    text=content.strip(),
                    latency_ms=latency_ms,
                    model_name=self.settings.nvidia_model,
                )
            except (RateLimitError, APITimeoutError, APIConnectionError) as exc:
                last_error = f"NVIDIA request failed ({type(exc).__name__})."
                if attempt < attempts - 1:
                    time.sleep(1.5 * (attempt + 1))
            except APIError as exc:
                status = getattr(exc, "status_code", None)
                last_error = f"NVIDIA API request failed{f' (HTTP {status})' if status else ''}."
                break
            except Exception as exc:
                last_error = f"NVIDIA request failed ({type(exc).__name__})."
                break

        return NvidiaResponse(
            success=False,
            model_name=self.settings.nvidia_model,
            error_message=last_error,
        )
