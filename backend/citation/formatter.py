import os
import re

class CitationFormatter:
    """
    Utility class for transforming raw file metadata and page paths into standardized citation strings.
    """

    @staticmethod
    def get_citation(filepath: str, page: str) -> str:
        base = os.path.basename(filepath)
        lower_name = base.lower()

        if "laxmikant" in lower_name or "polity" in lower_name:
            return f"[Laxmikanth Indian Polity 7th Edition Page {page}]"
        elif "rs sharma" in lower_name or "ancient" in lower_name:
            return f"[R.S. Sharma Ancient India History Page {page}]"
        elif "satish chandra" in lower_name or "medieval" in lower_name:
            return f"[Satish Chandra Medieval India History Page {page}]"
        elif "bipan chandra" in lower_name or "struggle" in lower_name:
            return f"[Bipan Chandra India's Struggle for Independence Page {page}]"
        elif "survey" in lower_name:
            return f"[Economic Survey Page {page}]"
        elif "budget" in lower_name:
            return f"[Union Budget Page {page}]"
        elif "ncert" in lower_name:
            match = re.search(r'class_(\d+)', lower_name)
            class_num = f"Class {match.group(1)}" if match else "NCERT"
            return f"[{class_num} Textbook Page {page}]"
        elif "pib" in lower_name:
            return "[Press Information Bureau (PIB)]"
        elif "prs" in lower_name:
            return "[PRS Legislative Research]"
        else:
            return f"[{base} Page {page}]"
