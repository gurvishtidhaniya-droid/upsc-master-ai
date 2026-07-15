import os
import fitz
from PIL import Image
try:
    import pytesseract
except ImportError:
    pytesseract = None

from config import settings
from settings import logger

class TesseractOCR:
    """
    Service class for executing Optical Character Recognition (OCR) on scanned documents.
    """
    
    def __init__(self):
        if pytesseract and os.path.exists(settings.TESSERACT_CMD_PATH):
            pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD_PATH
            logger.info(f"Tesseract OCR path set to: {settings.TESSERACT_CMD_PATH}")
        elif pytesseract:
            logger.warning(f"Tesseract CMD not found at: {settings.TESSERACT_CMD_PATH}. OCR will run using environment defaults.")

    def ocr_pdf(self, file_path: str) -> str:
        """
        Converts scanned PDF pages to images and runs OCR text extraction.
        """
        if pytesseract is None:
            logger.error("Tesseract OCR is not installed or pytesseract import failed.")
            return "OCR Service Unavailable: pytesseract package is missing."
            
        ocr_text = []
        try:
            from backend.ocr.image_preprocessor import ImagePreprocessor
            doc = fitz.open(file_path)
            logger.info(f"Running OCR on scanned document: {os.path.basename(file_path)}...")
            for page in doc:
                pix = page.get_pixmap(dpi=150)  # Moderate DPI for faster OCR processing
                img_data = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                
                # Preprocess image to enhance OCR recognition accuracy
                processed_img = ImagePreprocessor.preprocess_for_ocr(img_data)
                
                text = pytesseract.image_to_string(processed_img, lang="eng+hin")
                ocr_text.append(text)
            
            return "\n".join(ocr_text)
        except Exception as e:
            logger.error(f"Error performing OCR on PDF: {str(e)}", exc_info=True)
            raise
