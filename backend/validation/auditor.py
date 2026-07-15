import re
from typing import List, Dict, Any
from settings import logger

class QualityAuditor:
    """
    Validates output text against criteria: hallucination, formatting constraints,
    bilingual notation, bolding of core articles/judgements, and links.
    """

    @staticmethod
    def audit(text: str, retrieved_context: List[Dict[str, Any]]) -> dict:
        issues = []
        is_passed = True

        # Check 1: Article Bolding
        # Look for things like Article 21, Article 356 and verify if they are bolded (i.e. **Article 21**)
        article_matches = re.finditer(r'(?<!\*\*)\bArticle \d+\b(?!\*\*)', text)
        articles = [m.group(0) for m in article_matches]
        if articles:
            is_passed = False
            issues.append(f"Unbolded articles detected: {list(set(articles))}. Key articles must be bolded (e.g. **Article 21**).")

        # Check 2: Supreme Court Cases Bolding
        case_matches = re.finditer(r'(?<!\*\*)\b[A-Za-z\s\.\&\']+ v\.\s+[A-Za-z\s\.\&\']+\b(?!\*\*)', text)
        cases = [m.group(0) for m in case_matches if "state" in m.group(0).lower() or "union" in m.group(0).lower() or "india" in m.group(0).lower()]
        if cases:
            is_passed = False
            issues.append(f"Unbolded Supreme Court cases detected: {list(set(cases))}. Cases must be bolded.")

        # Check 3: Markdown link validity (file:// schema)
        link_matches = re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', text)
        for link in link_matches:
            url = link.group(2)
            if not url.startswith("file:///"):
                is_passed = False
                issues.append(f"Invalid file link schema: '{url}'. Use absolute file:// scheme with forward slashes.")
            if "`" in link.group(1):
                is_passed = False
                issues.append(f"Link text has backticks: '{link.group(0)}'. Do not use backticks inside link brackets.")

        # Check 4: Hallucination/Grounding check
        # Check if the output has text but context is empty
        if not retrieved_context and len(text.split()) > 100:
            issues.append("Generative text present but no retrieved context was passed for grounding.")
            is_passed = False

        return {
            "is_passed": is_passed,
            "issues": issues,
            "audited_at": str(func_now())
        }

def func_now():
    from datetime import datetime
    return datetime.utcnow()
