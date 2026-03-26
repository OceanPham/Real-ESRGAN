from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from realesrgan.archs.srvgg_arch import SRVGGNetCompact
from realesrgan.archs.rrdbnet_arch import RRDBNet


@dataclass(frozen=True)
class ModelSpec:
    name: str
    scale: int
    weight_urls: list[str]
    builder: Callable[[], object]


MODEL_SPECS: dict[str, ModelSpec] = {
    "RealESRGAN_x4plus": ModelSpec(
        name="RealESRGAN_x4plus",
        scale=4,
        weight_urls=["https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth"],
        builder=lambda: RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4),
    ),
    "RealESRNet_x4plus": ModelSpec(
        name="RealESRNet_x4plus",
        scale=4,
        weight_urls=["https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.1/RealESRNet_x4plus.pth"],
        builder=lambda: RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4),
    ),
    "RealESRGAN_x4plus_anime_6B": ModelSpec(
        name="RealESRGAN_x4plus_anime_6B",
        scale=4,
        weight_urls=[
            "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth"
        ],
        builder=lambda: RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=6, num_grow_ch=32, scale=4),
    ),
    "RealESRGAN_x2plus": ModelSpec(
        name="RealESRGAN_x2plus",
        scale=2,
        weight_urls=["https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth"],
        builder=lambda: RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=2),
    ),
    "realesr-animevideov3": ModelSpec(
        name="realesr-animevideov3",
        scale=4,
        weight_urls=["https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth"],
        builder=lambda: SRVGGNetCompact(
            num_in_ch=3, num_out_ch=3, num_feat=64, num_conv=16, upscale=4, act_type="prelu"
        ),
    ),
    "realesr-general-x4v3": ModelSpec(
        name="realesr-general-x4v3",
        scale=4,
        weight_urls=[
            "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-wdn-x4v3.pth",
            "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth",
        ],
        builder=lambda: SRVGGNetCompact(
            num_in_ch=3, num_out_ch=3, num_feat=64, num_conv=32, upscale=4, act_type="prelu"
        ),
    ),
}


def normalize_model_name(model_name: str) -> str:
    return model_name.split(".")[0]
