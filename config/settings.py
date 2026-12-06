"""Application settings for AutoSight AI.

Loads configuration from environment variables or a local `.env` file
without ever logging or exposing sensitive credentials.
"""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)

# Known NVIDIA NIM vision-capable model identifiers (non-exhaustive allowlist / hints)
KNOWN_VISION_MODELS = {
    "google/gemma-3-12b-it",
    "google/gemma-3-4b-it",
    "nvidia/nemotron-3.5-super-vl-120b-a12b",
    "meta/llama-3.2-90b-vision-instruct",
    "meta/llama-3.2-11b-vision-instruct",
    "nvidia/neva-22b",
    "nvidia/vila",
    "nvidia/llama-3.1-nemotron-nano-vl-8b-v1",
    "microsoft/phi-3.5-vision-instruct",
    "microsoft/phi-4-multimodal-instruct",
    "google/paligemma",
    "google/deplot",
    "adept/fuyu-8b",
    "qwen/qwen2.5-vl-72b-instruct",
}

KNOWN_TEXT_ONLY_HINTS = (
    "llama-3.1-8b",
    "llama-3.1-70b",
    "llama-3.1-405b",
    "llama-3.3-70b",
    "nemotron-70b",
    "mistral-7b",
    "mixtral",
    "gemma-2-",
    "deepseek-r1",
    "qwen2.5-72b-instruct",
)


class Settings(BaseModel):
    """Runtime settings for AutoSight AI."""

    project_root: Path = Field(default=PROJECT_ROOT)
    data_dir: Path = Field(default_factory=lambda: PROJECT_ROOT / os.getenv("AUTOSIGHT_DATA_DIR", "data"))
    nvidia_api_key: str = Field(default_factory=lambda: os.getenv("NVIDIA_API_KEY", "").strip())
    nvidia_base_url: str = Field(
        default_factory=lambda: os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1").strip()
    )
    nvidia_model: str = Field(
        default_factory=lambda: os.getenv(
            "NVIDIA_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b"
        ).strip()
    )
    timeout_seconds: int = Field(
        default_factory=lambda: int(os.getenv("AUTOSIGHT_TIMEOUT_SECONDS", "45")),
        ge=1,
        le=300,
    )
    max_retries: int = Field(
        default_factory=lambda: int(os.getenv("AUTOSIGHT_MAX_RETRIES", "2")),
        ge=0,
        le=5,
    )

    @property
    def generated_images_dir(self) -> Path:
        return self.data_dir / "generated_images"

    @property
    def tasks_dir(self) -> Path:
        return self.data_dir / "tasks"

    @property
    def results_dir(self) -> Path:
        return self.data_dir / "results"

    @property
    def pairs_dir(self) -> Path:
        return self.data_dir / "pairs"

    @property
    def has_nvidia_credentials(self) -> bool:
        return bool(self.nvidia_api_key)

    def ensure_directories(self) -> None:
        self.generated_images_dir.mkdir(parents=True, exist_ok=True)
        self.tasks_dir.mkdir(parents=True, exist_ok=True)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.pairs_dir.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    """Return a fresh Settings instance with ensured data directories."""
    load_dotenv(PROJECT_ROOT / ".env", override=False)
    settings = Settings()
    settings.ensure_directories()
    return settings
