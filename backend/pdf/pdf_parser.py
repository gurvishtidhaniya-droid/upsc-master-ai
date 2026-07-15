import re
from typing import Dict, Any, List
import fitz  # PyMuPDF
import pdfplumber
from settings import logger

class PDFParser:
    """
    Parses PDF files to extract raw text, identify headers, and detect
    scanned non-searchable pages.
    """

    def parse(self, file_path: str) -> Dict[str, Any]:
        logger.info(f"Parsing PDF: {file_path}")
        text_content = []
        is_scanned = True
        pages_metadata = []

        try:
            doc = fitz.open(file_path)
            for page_idx, page in enumerate(doc):
                page_text = page.get_text()
                # If any page has digital text, mark document as not purely scanned
                if page_text.strip():
                    is_scanned = False

                blocks = page.get_text("blocks")
                page_lines = []
                for b in blocks:
                    block_text = b[4].strip()
                    if not block_text:
                        continue
                    
                    # Heuristics to detect headings: short line length, capital start, or bold font indicators
                    if len(block_text.split()) < 10 and re.match(r'^[A-Z1-9]', block_text):
                        page_lines.append(f"\n\n### {block_text}\n")
                    else:
                        page_lines.append(block_text)

                combined_text = "\n".join(page_lines)
                text_content.append(combined_text)
                
                pages_metadata.append({
                    "page_number": page_idx + 1,
                    "character_count": len(combined_text),
                    "word_count": len(combined_text.split())
                })

            return {
                "text": "\n\n--- PAGE BREAK ---\n\n".join(text_content),
                "is_scanned": is_scanned,
                "pages_count": len(doc),
                "pages_metadata": pages_metadata
            }
        except Exception as e:
            logger.error(f"Failed parsing PDF {file_path}: {str(e)}", exc_info=True)
            raise
