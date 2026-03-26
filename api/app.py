from __future__ import annotations

from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
import requests

from realesrgan.version import __version__

from .config import AppConfig
from .service import RealESRGANService

ALLOWED_CONTENT_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp", "image/bmp", "image/tiff"}


def _validate_upload_size(payload: bytes, max_mb: int) -> None:
    max_bytes = max_mb * 1024 * 1024
    if len(payload) > max_bytes:
        raise HTTPException(status_code=413, detail=f"Image too large. Maximum allowed is {max_mb} MB.")


def _safe_suffix(upload: UploadFile | None, output_format: str) -> str:
    fmt = output_format.lower()
    if fmt == "jpeg":
        return ".jpg"
    if fmt in {"png", "jpg", "webp"}:
        return f".{fmt}"
    if upload and upload.filename:
        return Path(upload.filename).suffix or ".png"
    return ".png"


def create_app() -> FastAPI:
    config = AppConfig.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.config = config
        app.state.realesrgan_service = RealESRGANService(config)
        yield

    app = FastAPI(
        title="Real-ESRGAN API",
        version=__version__,
        description="Production-ready API wrapper for Real-ESRGAN image enhancement.",
        lifespan=lifespan,
    )

    @app.get("/health")
    async def health():
        service: RealESRGANService = app.state.realesrgan_service
        payload = {"status": "ok", "version": __version__}
        payload.update(service.status)
        return payload

    @app.post("/enhance")
    async def enhance(
        file: UploadFile | None = File(default=None),
        image_url: str | None = Form(default=None),
        outscale: float | None = Form(default=None),
        alpha_upsampler: str = Form(default="realesrgan"),
        response_type: str = Form(default="image"),
        output_format: str = Form(default="png"),
    ):
        service: RealESRGANService = app.state.realesrgan_service
        config: AppConfig = app.state.config

        if not file and not image_url:
            raise HTTPException(status_code=400, detail="Provide either `file` or `image_url`.")
        if file and image_url:
            raise HTTPException(status_code=400, detail="Use only one input source: `file` or `image_url`.")
        if file and file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(status_code=400, detail=f"Unsupported content type: {file.content_type}")
        if response_type.lower() not in {"image", "json"}:
            raise HTTPException(status_code=400, detail="response_type must be either `image` or `json`.")

        try:
            if file:
                payload = await file.read()
            else:
                payload = service.fetch_image_from_url(image_url=image_url or "")
            _validate_upload_size(payload, config.max_image_size_mb)
            enhanced = service.enhance(payload, outscale=outscale, alpha_upsampler=alpha_upsampler)
            encoded, media_type = service.encode_image(enhanced, output_format=output_format)
        except requests.RequestException as exc:
            raise HTTPException(status_code=400, detail=f"Failed to fetch image_url: {exc}") from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        except Exception as exc:
            detail = f"Inference failed: {exc}"
            if "CUDA out of memory" in str(exc):
                detail += " Try setting REALESRGAN_TILE to a smaller value (e.g. 200-400)."
            raise HTTPException(status_code=500, detail=detail) from exc

        if response_type.lower() == "json":
            suffix = _safe_suffix(file, output_format)
            filename = f"enhanced_{uuid4().hex}{suffix}"
            output_path = config.output_dir / filename
            output_path.write_bytes(encoded)
            return JSONResponse({"filename": filename, "output_path": str(output_path)})

        return StreamingResponse(BytesIO(encoded), media_type=media_type)

    @app.post("/batch-enhance")
    async def batch_enhance(
        files: list[UploadFile] = File(...),
        outscale: float | None = Form(default=None),
        output_format: str = Form(default="png"),
    ):
        if not files:
            raise HTTPException(status_code=400, detail="Please upload at least one file.")

        service: RealESRGANService = app.state.realesrgan_service
        config: AppConfig = app.state.config
        results: list[dict[str, str]] = []
        for upload in files:
            if upload.content_type and upload.content_type not in ALLOWED_CONTENT_TYPES:
                raise HTTPException(status_code=400, detail=f"Unsupported content type: {upload.content_type}")
            payload = await upload.read()
            _validate_upload_size(payload, config.max_image_size_mb)
            enhanced = service.enhance(payload, outscale=outscale)
            encoded, _ = service.encode_image(enhanced, output_format=output_format)
            suffix = _safe_suffix(upload, output_format)
            filename = f"enhanced_{uuid4().hex}{suffix}"
            output_path = config.output_dir / filename
            output_path.write_bytes(encoded)
            results.append({"input_filename": upload.filename or "unknown", "filename": filename, "output_path": str(output_path)})

        return {"count": len(results), "results": results}

    return app
