from PIL import Image, ImageOps, ImageFilter
from settings import logger

class ImagePreprocessor:
    """
    Applies image enhancement algorithms (binarization, contrast optimization,
    noise filtering, grayscaling) to improve Tesseract OCR recognition rates.
    """

    @staticmethod
    def preprocess_for_ocr(img: Image.Image) -> Image.Image:
        try:
            logger.info("Preprocessing image for OCR optimization...")
            # 1. Convert image to grayscale (mode L)
            gray_img = ImageOps.grayscale(img)
            
            # 2. Enhance contrast using autoconstricting hist
            enhanced_img = ImageOps.autocontrast(gray_img)
            
            # 3. Blur slightly on mode L to eliminate high-frequency salt-and-pepper noise
            smoothed_img = enhanced_img.filter(ImageFilter.SMOOTH_MORE)
            
            # 4. Apply threshold binarization as the final step (returns mode '1')
            threshold = 127
            binarized_img = smoothed_img.point(lambda p: 255 if p > threshold else 0, mode='1')
            
            return binarized_img
        except Exception as e:
            logger.error(f"Failed preprocessing image: {str(e)}", exc_info=True)
            # Fallback return original image in case of failure
            return img
