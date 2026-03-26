# Real-ESRGAN API (Clean Runtime Guide)

This repository is now focused on **image enhancement inference + API serving**.

---

## EN

### 1) Requirements

- Python `3.11.x` (recommended)
- Windows PowerShell examples below

### 2) Setup

```powershell
cd D:\WorkSpace\Tool\Real-ESRGAN
py -3.11 -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3) Run API

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

Swagger docs:
- `http://127.0.0.1:8000/docs`

### 4) Test API (curl)

Health:

```powershell
curl http://127.0.0.1:8000/health
```

Enhance by file upload (save image directly):

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "file=@D:\path\to\image.png" `
  -F "outscale=2" `
  -F "output_format=png" `
  --output enhanced.png
```

Enhance and return JSON path:

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "file=@D:\path\to\image.png" `
  -F "response_type=json" `
  -F "outscale=2" `
  -F "output_format=png"
```

Enhance from image URL:

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "image_url=https://raw.githubusercontent.com/xinntao/Real-ESRGAN/master/assets/realesrgan_logo.png" `
  -F "response_type=json" `
  -F "outscale=2" `
  -F "output_format=png"
```

Batch enhance:

```powershell
curl -X POST "http://127.0.0.1:8000/batch-enhance" `
  -F "files=@D:\path\img1.png" `
  -F "files=@D:\path\img2.jpg" `
  -F "outscale=2" `
  -F "output_format=png"
```

### 5) Common issues

- **Port 8000 already in use** (`Errno 10048`):

```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

Or run another port:

```powershell
uvicorn main:app --host 0.0.0.0 --port 8001
```

- **Slow on CPU**: set `REALESRGAN_TILE=200` or `400` in `.env` when needed.

---

## VI

### 1) Yêu cầu

- Python `3.11.x` (khuyến nghị)
- Ví dụ lệnh bên dưới dùng PowerShell trên Windows

### 2) Cài đặt

```powershell
cd D:\WorkSpace\Tool\Real-ESRGAN
py -3.11 -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3) Chạy API

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

Mở tài liệu API:
- `http://127.0.0.1:8000/docs`

### 4) Test API (curl)

Kiểm tra health:

```powershell
curl http://127.0.0.1:8000/health
```

Upload ảnh và nhận file ảnh trực tiếp:

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "file=@D:\path\to\image.png" `
  -F "outscale=2" `
  -F "output_format=png" `
  --output enhanced.png
```

Upload ảnh và nhận JSON đường dẫn output:

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "file=@D:\path\to\image.png" `
  -F "response_type=json" `
  -F "outscale=2" `
  -F "output_format=png"
```

Dùng URL ảnh:

```powershell
curl -X POST "http://127.0.0.1:8000/enhance" `
  -F "image_url=https://raw.githubusercontent.com/xinntao/Real-ESRGAN/master/assets/realesrgan_logo.png" `
  -F "response_type=json" `
  -F "outscale=2" `
  -F "output_format=png"
```

Batch:

```powershell
curl -X POST "http://127.0.0.1:8000/batch-enhance" `
  -F "files=@D:\path\img1.png" `
  -F "files=@D:\path\img2.jpg" `
  -F "outscale=2" `
  -F "output_format=png"
```

### 5) Lỗi thường gặp

- **Port 8000 đang bận** (`Errno 10048`):

```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

Hoặc đổi port:

```powershell
uvicorn main:app --host 0.0.0.0 --port 8001
```

- **CPU chạy chậm**: chỉnh `REALESRGAN_TILE=200` hoặc `400` trong `.env` nếu cần.
