import pandas as pd
import pdfplumber
from typing import List
from settings import logger

class TableExtractor:
    """
    Extracts tabular datasets from digital PDFs and renders them as markdown strings.
    """

    @staticmethod
    def extract_tables_from_pdf(file_path: str) -> str:
        logger.info(f"Extracting tables from: {file_path}")
        markdown_tables = []

        try:
            with pdfplumber.open(file_path) as pdf:
                for idx, page in enumerate(pdf.pages):
                    tables = page.extract_tables()
                    for t_idx, table in enumerate(tables):
                        # Clean empty rows and cells
                        cleaned_table = []
                        for row in table:
                            if any(row):  # Row has at least one cell with value
                                cleaned_table.append([str(cell or "").strip() for cell in row])
                        
                        if not cleaned_table:
                            continue
                            
                        # Use Pandas to convert table to markdown format
                        df = pd.DataFrame(cleaned_table)
                        # Set first row as headers if appropriate
                        if len(df) > 1:
                            df.columns = df.iloc[0]
                            df = df[1:]
                            
                        md_table = df.to_markdown(index=False)
                        markdown_tables.append(f"\n\n#### Extracted Table (Page {idx + 1}, Index {t_idx + 1}):\n{md_table}\n")
                        
            return "\n\n".join(markdown_tables)
        except Exception as e:
            logger.error(f"Error during PDF table extraction: {str(e)}", exc_info=True)
            return ""
