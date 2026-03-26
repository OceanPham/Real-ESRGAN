from __future__ import annotations

import os
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import requests


def load_file_from_url(
    url: str,
    model_dir: str,
    progress: bool = True,
    file_name: Optional[str] = None,
    timeout_sec: float = 30.0,
) -> str:
    """
    Minimal replacement for basicsr.utils.download_util.load_file_from_url.
    Downloads a remote file to `model_dir` and returns the local path.
    """
    Path(model_dir).mkdir(parents=True, exist_ok=True)
    if file_name is None:
        parsed = urlparse(url)
        file_name = os.path.basename(parsed.path)
        if not file_name:
            raise ValueError("Cannot infer file name from URL.")

    dst = Path(model_dir) / file_name
    if dst.exists():
        return str(dst)

    with requests.get(url, stream=True, timeout=timeout_sec) as r:
        r.raise_for_status()
        total = int(r.headers.get("Content-Length", "0") or "0")

        if progress:
            try:
                from tqdm import tqdm

                bar = tqdm(total=total if total > 0 else None, unit="B", unit_scale=True)
            except Exception:
                bar = None
        else:
            bar = None

        with open(dst, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                f.write(chunk)
                if bar is not None:
                    bar.update(len(chunk))

        if bar is not None:
            bar.close()

    return str(dst)

