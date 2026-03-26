from __future__ import annotations

import threading
from pathlib import Path

import cv2
import numpy as np
import requests
import torch
from basicsr.utils.download_util import load_file_from_url

from realesrgan import RealESRGANer

from .config import AppConfig
from .model_zoo import MODEL_SPECS, normalize_model_name


class RealESRGANService:
    def __init__(self, config: AppConfig):
        self.config = config
        self.model_name = normalize_model_name(config.model_name)
        if self.model_name not in MODEL_SPECS:
            supported = ", ".join(sorted(MODEL_SPECS.keys()))
            raise ValueError(f"Unsupported model '{self.model_name}'. Supported models: {supported}")

        self._lock = threading.Lock()
        self._upsampler, self._device, self._half = self._build_upsampler()

    def _build_upsampler(self):
        spec = MODEL_SPECS[self.model_name]
        model = spec.builder()
        model_path: str | list[str]
        dni_weight = None

        if self.config.model_path:
            model_path = self.config.model_path
        else:
            resolved_paths = [self._resolve_weight(url) for url in spec.weight_urls]
            if self.model_name == "realesr-general-x4v3":
                model_path = [resolved_paths[-1], resolved_paths[0]]
                dni_weight = [self.config.denoise_strength, 1 - self.config.denoise_strength]
            else:
                model_path = resolved_paths[-1]

        device = "cuda" if torch.cuda.is_available() else "cpu"
        use_half = (not self.config.fp32) and device == "cuda"
        upsampler = RealESRGANer(
            scale=spec.scale,
            model_path=model_path,
            dni_weight=dni_weight,
            model=model,
            tile=self.config.tile,
            tile_pad=self.config.tile_pad,
            pre_pad=self.config.pre_pad,
            half=use_half,
        )
        return upsampler, device, use_half

    def _resolve_weight(self, url: str) -> str:
        weights_dir = Path(__file__).resolve().parent.parent / "weights"
        weights_dir.mkdir(parents=True, exist_ok=True)
        filename = Path(url).name
        candidate = weights_dir / filename
        if candidate.exists():
            return str(candidate)
        return load_file_from_url(url=url, model_dir=str(weights_dir), progress=True, file_name=None)

    @property
    def status(self) -> dict[str, object]:
        return {
            "model_loaded": self._upsampler is not None,
            "model_name": self.model_name,
            "device": self._device,
            "half_precision": self._half,
        }

    def fetch_image_from_url(self, image_url: str) -> bytes:
        response = requests.get(image_url, timeout=self.config.request_timeout_sec)
        response.raise_for_status()
        return response.content

    def enhance(self, image_bytes: bytes, outscale: float | None, alpha_upsampler: str = "realesrgan") -> np.ndarray:
        img_array = np.frombuffer(image_bytes, dtype=np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_UNCHANGED)
        if img is None:
            raise ValueError("Invalid or unsupported image data.")

        # RealESRGANer keeps mutable state (self.img/self.output), so serialize access.
        with self._lock:
            output, _ = self._upsampler.enhance(img, outscale=outscale, alpha_upsampler=alpha_upsampler)
        return output

    @staticmethod
    def encode_image(output: np.ndarray, output_format: str = "png") -> tuple[bytes, str]:
        format_name = output_format.lower()
        if format_name not in {"png", "jpg", "jpeg", "webp"}:
            raise ValueError("output_format must be one of: png, jpg, jpeg, webp.")
        ext = ".jpg" if format_name == "jpeg" else f".{format_name}"
        ok, buf = cv2.imencode(ext, output)
        if not ok:
            raise RuntimeError("Failed to encode enhanced image.")
        media_type = "image/jpeg" if format_name in {"jpg", "jpeg"} else f"image/{format_name}"
        return buf.tobytes(), media_type
