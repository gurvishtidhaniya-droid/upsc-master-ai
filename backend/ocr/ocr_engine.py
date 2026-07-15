import os
import fitz
from PIL import Image
from typing import List
try:
    import pytesseract
except ImportError:
    pytesseract = None

from config import settings
from settings import logger

class OCREngine:
    """
    Executes text extraction on image assets and scanned PDFs using Google's Tesseract.
    """

    def __init__(self):
        if pytesseract and os.path.exists(settings.TESSERACT_CMD_PATH):
            pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD_PATH
            logger.info(f"[OCR] Configured tesseract path: {settings.TESSERACT_CMD_PATH}")
        elif pytesseract:
            logger.warning("[OCR] Tesseract executable path not found. Running with environment defaults.")

    def image_to_text(self, img: Image.Image, lang: str = "eng+hin") -> str:
        if not pytesseract:
            logger.error("pytesseract package not installed.")
            return "OCR Error: Tesseract package is missing."
        try:
            from backend.ocr.image_preprocessor import ImagePreprocessor
            # Preprocess to optimize contrast/binarize
            processed_img = ImagePreprocessor.preprocess_for_ocr(img)
            # Run OCR supporting both English and Hindi scripts
            return pytesseract.image_to_string(processed_img, lang=lang)
        except Exception as e:
            logger.error(f"Failed image OCR text extraction: {str(e)}", exc_info=True)
            return ""

    def ocr_scanned_pdf(self, file_path: str, lang: str = "eng+hin") -> List[str]:
        if not pytesseract:
            return ["OCR Error: Tesseract package is missing."]

        ocr_pages = []
        try:
            doc = fitz.open(file_path)
            logger.info(f"Executing OCR pipeline on scanned PDF: {os.path.basename(file_path)}")
            for page in doc:
                pix = page.get_pixmap(dpi=150)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text = self.image_to_text(img, lang=lang)
                ocr_pages.append(text)
            return ocr_pages
        except Exception as e:
            logger.error(f"Error performing OCR on PDF {file_path}: {str(e)}", exc_info=True)
            raise
