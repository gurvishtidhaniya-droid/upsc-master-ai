import re
import fitz  # PyMuPDF
from settings import logger

class PDFParser:
    """
    Service class for extracting raw text, headings, tables, and images from PDF files page-by-page.
    """
    
    @staticmethod
    def parse_pdf(file_path: str) -> dict:
        pages_data = []
        is_scanned = True
        
        try:
            plumber_doc = None
            logger.info(f"[PDFParser] Opening PDF file: {file_path}")
            doc = fitz.open(file_path)
            total_pages = len(doc)
            
            for idx, page in enumerate(doc):
                page_num = idx + 1
                page_text = page.get_text()
                if page_text.strip():
                    is_scanned = False
                
                # 1. Extract text and detect headings
                page_blocks = []
                headings = []
                blocks = page.get_text("blocks")
                for b in blocks:
                    block_text = b[4].strip()
                    if not block_text:
                        continue
                    
                    # Heading detection heuristic: short lines, upper case, or numbered sections
                    is_heading = False
                    if len(block_text.split()) < 12:
                        if re.match(r'^(Chapter|Section|Part|Topic|Unit|Paper)\s+\d+', block_text, re.IGNORECASE) or \
                           re.match(r'^\d+(\.\d+)*\s+[A-Z]', block_text) or \
                           (block_text.isupper() and len(block_text) < 60) or \
                           re.match(r'^[A-Z][a-zA-Z\s]{3,40}$', block_text) and b[4].startswith('\n'):
                            is_heading = True
                            
                    if is_heading:
                        page_blocks.append(f"\n\n### {block_text}\n")
                        headings.append(block_text)
                    else:
                        page_blocks.append(block_text)
                
                # 2. Extract tables for this specific page using PyMuPDF (find_tables)
                tables_markdown = []
                try:
                    tables_finder = page.find_tables()
                    for t_idx, table in enumerate(tables_finder.tables):
                        table_data = table.extract()
                        cleaned_table = []
                        for row in table_data:
                            if any(row):
                                cleaned_table.append([str(cell or "").strip() for cell in row])
                        if cleaned_table:
                            import pandas as pd
                            df = pd.DataFrame(cleaned_table)
                            if len(df) > 1:
                                # Set first row as column header
                                headers = df.iloc[0]
                                # Clean duplicates or empty headers
                                headers = [h if h else f"Col{i}" for i, h in enumerate(headers)]
                                df.columns = headers
                                df = df[1:]
                            tables_markdown.append(df.to_markdown(index=False))
                except Exception as e:
                    logger.warning(f"Failed to extract tables via PyMuPDF on page {page_num}: {str(e)}")
                
                tables_str = "\n\n".join(tables_markdown) if tables_markdown else ""
                
                # 3. Detect images / diagrams on page
                images = page.get_images()
                image_count = len(images) if images else 0
                has_images = image_count > 0
                
                pages_data.append({
                    "page_number": page_num,
                    "text": "\n".join(page_blocks),
                    "headings": headings,
                    "tables": tables_str,
                    "has_images": has_images,
                    "image_count": image_count
                })
                
            return {
                "pages": pages_data,
                "is_scanned": is_scanned,
                "total_pages": total_pages
            }
        except Exception as e:
            logger.error(f"Error parsing PDF: {str(e)}", exc_info=True)
            raise

    @staticmethod
    def extract_text_and_headings(file_path: str) -> dict:
        parsed = PDFParser.parse_pdf(file_path)
        all_text = []
        for p in parsed["pages"]:
            all_text.append(p["text"])
        return {
            "text": "\n\n--- PAGE BREAK ---\n\n".join(all_text),
            "pages": parsed["total_pages"],
            "is_scanned": parsed["is_scanned"]
        }

    @staticmethod
    def extract_tables(file_path: str) -> str:
        parsed = PDFParser.parse_pdf(file_path)
        all_tables = [p["tables"] for p in parsed["pages"] if p["tables"]]
        return "\n\n".join(all_tables)
