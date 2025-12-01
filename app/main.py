from fastapi import FastAPI, File, UploadFile, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import shutil
import os
import tempfile

# Import from new utils modules
from app.utils.pdf import (
    images_from_pdf, 
    extract_text_from_pdf_plumber, 
    images_from_image_file, 
    extract_text_with_paddle
)
from app.utils.doc import (
    extract_text_from_docx, 
    extract_text_from_doc
)
from app.utils.parser import (
    simple_field_parse, 
    parse_real_estate_fields
)

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")


def save_upload_tmp(upload: UploadFile) -> str:
    suffix = os.path.splitext(upload.filename)[1]
    fd, path = tempfile.mkstemp(suffix=suffix)
    with os.fdopen(fd, "wb") as out:
        shutil.copyfileobj(upload.file, out)
    return path


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/real-estate", response_class=HTMLResponse)
def real_estate(request: Request):
    return templates.TemplateResponse("real_estate.html", {"request": request})


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    tmp = save_upload_tmp(file)
    try:
        suffix = os.path.splitext(file.filename)[1].lower()
        images = []
        raw_text = ""
        if suffix in [".pdf"]:
            # Try direct extraction first
            raw_text = extract_text_from_pdf_plumber(tmp)
            # If text is sparse (scanned PDF), fallback to OCR
            if len(raw_text.strip()) < 50:
                images = images_from_pdf(tmp)
                raw_text = extract_text_with_paddle(images)
        elif suffix in [".png", ".jpg", ".jpeg", ".tiff", ".bmp"]:
            images = images_from_image_file(tmp)
            raw_text = extract_text_with_paddle(images)
        elif suffix in [".docx"]:
            raw_text = extract_text_from_docx(tmp)
        elif suffix in [".doc"]:
            raw_text = extract_text_from_doc(tmp)
        else:
            return JSONResponse({"error": "Unsupported file type"}, status_code=400)

        res = simple_field_parse(raw_text)
        fields = res.get('fields', {})
        debug = res.get('debug', {})
        return {"text": raw_text, "fields": fields, "debug": debug}
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass


@app.post("/upload/real-estate")
async def upload_real_estate(file: UploadFile = File(...)):
    tmp = save_upload_tmp(file)
    try:
        suffix = os.path.splitext(file.filename)[1].lower()
        raw_text = ""
        if suffix in [".pdf"]:
            # Try direct extraction first
            raw_text = extract_text_from_pdf_plumber(tmp)
            # If text is sparse (scanned PDF), fallback to OCR
            if len(raw_text.strip()) < 50:
                images = images_from_pdf(tmp)
                raw_text = extract_text_with_paddle(images)
        elif suffix in [".png", ".jpg", ".jpeg", ".tiff", ".bmp"]:
            images = images_from_image_file(tmp)
            raw_text = extract_text_with_paddle(images)
        elif suffix in [".docx"]:
            raw_text = extract_text_from_docx(tmp)
        elif suffix in [".doc"]:
            raw_text = extract_text_from_doc(tmp)
        else:
            return JSONResponse({"error": "Unsupported file type"}, status_code=400)

        fields = parse_real_estate_fields(raw_text)
        return {"text": raw_text, "fields": fields}
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
