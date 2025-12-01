from typing import List
from PIL import Image

def images_from_pdf(path: str) -> List[Image.Image]:
    # Use pypdfium2 which doesn't require external poppler binaries
    import pypdfium2 as pdfium
    
    images = []
    try:
        pdf = pdfium.PdfDocument(path)
        for i in range(len(pdf)):
            page = pdf[i]
            # Render at 2x scale (144 dpi) for better OCR accuracy
            bitmap = page.render(scale=2)
            images.append(bitmap.to_pil())
    except Exception as e:
        print(f"Error converting PDF to images: {e}")
    return images


def extract_text_from_pdf_plumber(path: str) -> str:
    try:
        import pdfplumber
        text_parts = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text_parts.append(extracted)
        return "\n".join(text_parts)
    except Exception as e:
        print(f"pdfplumber extraction failed: {e}")
        return ""


def images_from_image_file(path: str) -> List[Image.Image]:
    img = Image.open(path)
    return [img]


def extract_text_with_paddle(images: List[Image.Image]) -> str:
    # Run PaddleOCR on images. Lazy import to avoid heavy init on import time.
    try:
        from paddleocr import PaddleOCR
    except Exception as e:
        return f"PaddleOCR import failed: {e}"

    ocr = PaddleOCR(use_angle_cls=True, lang="en")
    full_text = []
    for img in images:
        # convert PIL image to numpy array
        import numpy as np

        arr = np.array(img.convert("RGB"))
        result = ocr.ocr(arr, cls=True)
        for line in result:
            for item in line:
                # item[-1] is the text
                if isinstance(item, tuple) or isinstance(item, list):
                    text = item[-1]
                else:
                    text = str(item)
                full_text.append(text)

    return "\n".join(full_text)
