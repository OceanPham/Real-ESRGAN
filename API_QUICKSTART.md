# Real-ESRGAN API Quickstart

## 1) Environment and version requirements

### EN
- OS tested: Windows 10/11 (PowerShell)
- Python: `3.11.x`
- Pip: latest (`python -m pip install --upgrade pip`)
- Core runtime packages (recommended):
  - `numpy>=1.24,<2` (tested: `1.26.4`)
  - `opencv-python<4.11` (tested: `4.10.0.84`)
  - `torch>=1.7` (tested: `2.1.2+cpu`)
  - `torchvision` (tested with torch `2.1.2+cpu`)
  - `basicsr>=1.4.2` (tested: `1.4.2`)
  - `facexlib>=0.2.5`
  - `gfpgan>=1.3.5`
  - `fastapi`
  - `uvicorn[standard]`
  - `python-multipart`
  - `requests`
  - `python-dotenv`
  - `Pillow`, `tqdm`

### VI
- OS đã test: Windows 10/11 (PowerShell)
- Python: `3.11.x`
- Pip: bản mới nhất (`python -m pip install --upgrade pip`)
- Gói runtime chính (khuyến nghị):
  - `numpy>=1.24,<2` (đã test: `1.26.4`)
  - `opencv-python<4.11` (đã test: `4.10.0.84`)
  - `torch>=1.7` (đã test: `2.1.2+cpu`)
  - `torchvision` (đã test cùng torch `2.1.2+cpu`)
  - `basicsr>=1.4.2` (đã test: `1.4.2`)
  - `facexlib>=0.2.5`
  - `gfpgan>=1.3.5`
  - `fastapi`
  - `uvicorn[standard]`
  - `python-multipart`
  - `requests`
  - `python-dotenv`
  - `Pillow`, `tqdm`

---

## 2) Install steps (exact order)

### EN
Run in `D:\WorkSpace\Tool\Real-ESRGAN`:

```powershell
cd D:\WorkSpace\Tool\Real-ESRGAN
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python setup.py develop
```

If your environment already has NumPy 2.x conflict, force compatible versions:

```powershell
python -m pip install "numpy<2" "opencv-python<4.11"
```

### VI
Chạy trong `D:\WorkSpace\Tool\Real-ESRGAN`:

```powershell
cd D:\WorkSpace\Tool\Real-ESRGAN
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python setup.py develop
```

Nếu môi trường bị xung đột NumPy 2.x thì ép về bản tương thích:

```powershell
python -m pip install "numpy<2" "opencv-python<4.11"
```

---

## 3) Optional `.env` config

### EN
Use `.env.example` as template and create/update `.env`:

```env
REALESRGAN_MODEL_NAME=RealESRGAN_x4plus
REALESRGAN_DENOISE_STRENGTH=0.5
REALESRGAN_TILE=0
REALESRGAN_TILE_PAD=10
REALESRGAN_PRE_PAD=0
REALESRGAN_FP32=true
REALESRGAN_OUTPUT_DIR=outputs
REALESRGAN_REQUEST_TIMEOUT_SEC=15
REALESRGAN_MAX_IMAGE_SIZE_MB=20
```

Notes:
- Set `REALESRGAN_FP32=true` on CPU-only machines.
- If OOM occurs, set `REALESRGAN_TILE=200` or `400`.

### VI
Dùng `.env.example` làm mẫu và tạo/chỉnh `.env`:

```env
REALESRGAN_MODEL_NAME=RealESRGAN_x4plus
REALESRGAN_DENOISE_STRENGTH=0.5
REALESRGAN_TILE=0
REALESRGAN_TILE_PAD=10
REALESRGAN_PRE_PAD=0
REALESRGAN_FP32=true
REALESRGAN_OUTPUT_DIR=outputs
REALESRGAN_REQUEST_TIMEOUT_SEC=15
REALESRGAN_MAX_IMAGE_SIZE_MB=20
```

Lưu ý:
- Máy chỉ CPU thì nên đặt `REALESRGAN_FP32=true`.
- Nếu bị OOM thì đặt `REALESRGAN_TILE=200` hoặc `400`.

---

## 4) Run API service

### EN
```powershell
cd D:\WorkSpace\Tool\Real-ESRGAN
.\.venv\Scripts\activate
uvicorn main:app --host 0.0.0.0 --port 8000
```

### VI
```powershell
cd D:\WorkSpace\Tool\Real-ESRGAN
.\.venv\Scripts\activate
uvicorn main:app --host 0.0.0.0 --port 8000
```

First run may auto-download model weights into `weights/`.

---

## 5) API test commands (curl)

### 5.1 Health check

```powershell
curl http://127.0.0.1:8000/health
```

Expected keys:
- `status`
- `model_loaded`
- `model_name`
- `device`

### 5.2 Single image upload, return image file

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "file=@D:\path\to\image.png" `
  -F "outscale=2" `
  -F "output_format=png" `
  --output enhanced.png
```

### 5.3 Single image upload, return JSON path

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "file=@D:\path\to\image.png" `
  -F "response_type=json" `
  -F "output_format=png" `
  -F "outscale=2"
```

Example response:

```json
{
  "filename": "enhanced_xxxxx.png",
  "output_path": "outputs\\enhanced_xxxxx.png"
}
```

### 5.4 Image URL input

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "image_url=https://raw.githubusercontent.com/xinntao/Real-ESRGAN/master/assets/realesrgan_logo.png" `
  -F "response_type=json" `
  -F "output_format=png" `
  -F "outscale=2"
```

### 5.5 Batch enhance

```powershell
curl -X POST "http://127.0.0.1:8000/batch-enhance" `
  -F "files=@D:\path\img1.png" `
  -F "files=@D:\path\img2.jpg" `
  -F "outscale=2" `
  -F "output_format=png"
```

---

## 6) Useful URLs

### EN / VI
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- OpenAPI JSON: [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)

---

## 7) Troubleshooting

### EN
- Error: `A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x`
  - Fix:
    ```powershell
    python -m pip install "numpy<2" "opencv-python<4.11"
    ```
- CUDA OOM:
  - reduce tile size by setting `REALESRGAN_TILE=200` (or lower)
- Very slow inference:
  - expected on CPU; use GPU + CUDA-enabled PyTorch for production speed.

### VI
- Lỗi: `A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x`
  - Cách sửa:
    ```powershell
    python -m pip install "numpy<2" "opencv-python<4.11"
    ```
- CUDA OOM:
  - giảm tile bằng `REALESRGAN_TILE=200` (hoặc thấp hơn)
- Inference chậm:
  - bình thường khi chạy CPU; muốn nhanh nên dùng GPU + bản PyTorch có CUDA.
