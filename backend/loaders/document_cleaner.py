import re
from typing import List
from settings import logger

class DocumentCleaner:
    """
    Cleans raw extracted text by normalizing whitespaces, removing duplicate paragraphs/pages,
    and stripping non-printable characters.
    """

    @staticmethod
    def clean_text(text: str) -> str:
        logger.info("Running text cleaning filters...")
        if not text:
            return ""

        # 1. Normalize line endings and double line breaks
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # 2. Filter out non-printable control characters
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\xff]', '', text)

        # 3. Clean consecutive spaces within lines
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            # Replace multiple spaces with a single space
            cleaned_line = re.sub(r' +', ' ', line).strip()
            cleaned_lines.append(cleaned_line)

        # 4. Filter duplicate lines (pages or paragraphs) to avoid indexing redundant text blocks
        final_lines = []
        seen_lines = set()
        
        for line in cleaned_lines:
            if not line:
                final_lines.append(line)
                continue
            
            # Simple deduplication check for longer lines (e.g. footers, repeating headers)
            if len(line) > 30:
                line_norm = re.sub(r'\s+', '', line.lower())
                if line_norm in seen_lines:
                    continue  # skip duplicate line
                seen_lines.add(line_norm)
                
            final_lines.append(line)

        # 5. Compress multiple empty lines to maximum 2 empty lines
        cleaned_text = "\n".join(final_lines)
        cleaned_text = re.sub(r'\n{3,}', '\n\n', cleaned_text)

        return cleaned_text.strip()
