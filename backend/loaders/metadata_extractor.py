import os
import re
from typing import Dict, Any, List
from settings import logger

class MetadataExtractor:
    """
    Extracts publication characteristics, structural parameters,
    and maps syllabus alignments.
    """

    @staticmethod
    def extract_basic_metadata(file_path: str, text: str) -> Dict[str, Any]:
        logger.info(f"Extracting metadata from: {os.path.basename(file_path)}")
        words = text.split()
        word_count = len(words)
        char_count = len(text)

        # Detect potential exam target links by matching keywords
        exam_targets = []
        text_lower = text.lower()
        
        exams_keywords = {
            "UPSC CSE": ["upsc", "ias", "civil services"],
            "HCS": ["hcs", "haryana psc", "haryana civil"],
            "UKPSC": ["ukpsc", "uttarakhand psc", "uttarakhand civil"],
            "HPPSC": ["hppsc", "himachal psc", "himachal civil"],
            "Punjab PCS": ["ppsc", "punjab pcs", "punjab civil"],
            "UPPSC": ["uppsc", "uppcs", "uttar pradesh"],
            "BPSC": ["bpsc", "bihar psc", "bihar civil"],
            "RPSC": ["rpsc", "ras", "rajasthan psc"],
            "MPPSC": ["mppsc", "madhya pradesh psc"],
            "CGPSC": ["cgpsc", "chhattisgarh psc"],
            "JPSC": ["jpsc", "jharkhand psc"],
            "OPSC": ["opsc", "odisha psc"],
            "GPSC": ["gpsc", "gujarat psc"],
            "MPSC": ["mpsc", "maharashtra psc"],
            "KPSC": ["kpsc", "karnataka psc", "kas"],
            "APPSC": ["appsc", "andhra pradesh"],
            "TSPSC": ["tspsc", "telangana psc"],
            "TNPSC": ["tnpsc", "tamil nadu"],
            "Kerala PSC": ["kerala psc", "kerala civil"]
        }

        for exam, keywords in exams_keywords.items():
            if any(k in text_lower for k in keywords):
                exam_targets.append(exam)
        
        # Default target UPSC if no other matches found
        if not exam_targets:
            exam_targets.append("UPSC CSE")

        # Map GS papers based on keywords
        gs_paper = "GS General"
        if any(k in text_lower for k in ["art and culture", "history", "geography", "society", "tsunami"]):
            gs_paper = "GS 1"
        elif any(k in text_lower for k in ["polity", "constitution", "governance", "parliament", "international relations", "judgment"]):
            gs_paper = "GS 2"
        elif any(k in text_lower for k in ["economy", "infrastructure", "agriculture", "environment", "biodiversity", "naxal", "space", "biotech"]):
            gs_paper = "GS 3"
        elif any(k in text_lower for k in ["ethics", "integrity", "aptitude", "dilemma", "nolan"]):
            gs_paper = "GS 4"

        # Detect primary language
        language = "English"
        # Match devanagari script ranges (Hindi detection)
        if re.search(r'[\u0900-\u097F]', text):
            language = "Bilingual (Hindi/English)"

        return {
            "source_file": file_path,
            "file_name": os.path.basename(file_path),
            "file_extension": os.path.splitext(file_path)[1].lower(),
            "word_count": word_count,
            "character_count": char_count,
            "exam_targets": exam_targets,
            "gs_paper": gs_paper,
            "language": language
        }
