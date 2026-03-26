from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    # Keep env loading optional to avoid breaking existing setups.
    pass


@dataclass(frozen=True)
class AppConfig:
    model_name: str
    model_path: str | None
    denoise_strength: float
    tile: int
    tile_pad: int
    pre_pad: int
    fp32: bool
    output_dir: Path
    request_timeout_sec: float
    max_image_size_mb: int

    @classmethod
    def from_env(cls) -> "AppConfig":
        output_dir = Path(os.getenv("REALESRGAN_OUTPUT_DIR", "outputs"))
        output_dir.mkdir(parents=True, exist_ok=True)
        return cls(
            model_name=os.getenv("REALESRGAN_MODEL_NAME", "RealESRGAN_x4plus"),
            model_path=os.getenv("REALESRGAN_MODEL_PATH"),
            denoise_strength=float(os.getenv("REALESRGAN_DENOISE_STRENGTH", "0.5")),
            tile=int(os.getenv("REALESRGAN_TILE", "0")),
            tile_pad=int(os.getenv("REALESRGAN_TILE_PAD", "10")),
            pre_pad=int(os.getenv("REALESRGAN_PRE_PAD", "0")),
            fp32=os.getenv("REALESRGAN_FP32", "false").lower() in {"1", "true", "yes"},
            output_dir=output_dir,
            request_timeout_sec=float(os.getenv("REALESRGAN_REQUEST_TIMEOUT_SEC", "15")),
            max_image_size_mb=int(os.getenv("REALESRGAN_MAX_IMAGE_SIZE_MB", "20")),
        )
