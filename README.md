# Autofill OCR Demo (FastAPI + PaddleOCR + Playwright)

This is a small demo that shows how to upload a file (PDF, image, or DOCX) to a FastAPI backend, run OCR using PaddleOCR, and autofill a frontend form. A Playwright script demonstrates automating the autofill in the browser.

Important: PaddleOCR depends on paddlepaddle which often requires platform-specific installation. See https://www.paddlepaddle.org.cn/install/quick

Quick steps (Windows PowerShell):

1. Create and activate a virtual environment

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install packages (you may need to install paddlepaddle first following official instructions)

```powershell
pip install -r requirements.txt
# If paddlepaddle is not available via the above, follow the platform instructions from https://www.paddlepaddle.org.cn/install/quick
```

Note: FastAPI requires the `python-multipart` package to parse file uploads. The `requirements.txt` in this repo now includes `python-multipart`, so installing the requirements will install it. If you prefer to install only that package, run:

```powershell
pip install python-multipart
```

3. Run the backend

```powershell
python -m app.main
```

The app serves the frontend at http://127.0.0.1:8000/ and exposes `/upload` for OCR.

4. (Optional) Run the Playwright autofill demo

```powershell
python playwright_fill.py sample_files/sample.pdf
```

Notes and caveats
- For PDFs we convert pages to images using `pdf2image` which requires Poppler (install separately on Windows).
- For DOCX we extract text with `python-docx` (no OCR) and include it in the response.
- PaddleOCR initialization may take a few seconds on first run.
