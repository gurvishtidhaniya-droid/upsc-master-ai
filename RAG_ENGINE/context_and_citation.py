import re

class ContextAndCitation:
    """
    Builds context prompts from retrieved chunks, prioritizes government documents,
    resolves conflicts, and formats structured citations (NCERT, Laxmikanth, economic survey).
    """

    @staticmethod
    def resolve_conflicts_and_prioritize(chunks):
        # Prioritize government sources (Rank 1 & 2) over standard textbooks
        # Rank 1: Budget, Survey, PIB, Acts, Supreme Court judgments.
        # Rank 2: Standard texts (Laxmikanth, RS Sharma, Satish Chandra).
        
        def get_priority(chunk):
            source = chunk.get("metadata", {}).get("source_file", "").lower()
            # Identify government keywords
            gov_keywords = ["budget", "survey", "pib", "prs", "niti", "census", "act", "judgment", "constitution"]
            if any(k in source for k in gov_keywords):
                return 1
            return 2

        # Sort chunks by priority ascending (1 is higher priority than 2), then by rerank score descending
        sorted_chunks = sorted(chunks, key=lambda x: (get_priority(x), -x.get("rerank_score", 0)))
        return sorted_chunks

    def build_context(self, chunks):
        prioritized_chunks = self.resolve_conflicts_and_prioritize(chunks)
        context_blocks = []
        
        for idx, chunk in enumerate(prioritized_chunks):
            meta = chunk.get("metadata", {})
            source = meta.get("source_file", "Unknown Source")
            heading = meta.get("heading_context", "Root")
            page = meta.get("page", "N/A")
            
            # Format clean citation key for this block
            citation_key = self.generate_citation_key(source, page)
            
            block = (
                f"--- CONTEXT BLOCK {idx + 1} | Source: {citation_key} ---\n"
                f"Metadata: Page: {page} | Hierarchy: {heading}\n"
                f"Content:\n{chunk['text']}\n"
            )
            context_blocks.append(block)
            
        full_context = "\n".join(context_blocks)
        
        system_instructions = (
            "You are the UPSC Master AI Operating System (a team of senior faculty, paper setters, and academic editors).\n"
            "Use ONLY the retrieved context blocks below to formulate your response.\n\n"
            "RETRIEVED CONTEXT:\n"
            f"{full_context}\n"
            "--- SYSTEM CONSTRAINTS ---\n"
            "1. CITE your sources directly using the Source keys (e.g. [Laxmikanth Indian Polity Chapter 12 Page 231]).\n"
            "2. If the context is insufficient, state: 'Retrieved context is insufficient to answer this query.'\n"
            "3. If referencing general knowledge outside the context is absolutely necessary, explicitly tag the sentence with 'General Knowledge Reference:'.\n"
            "4. Prefer government values and official statistics if there is a conflict in the context.\n"
        )
        return system_instructions

    def generate_citation_key(self, filepath, page):
        base_name = os.path.basename(filepath)
        name_lower = base_name.lower()
        
        # Mapping rules based on standard filenames
        if "laxmikant" in name_lower or "polity" in name_lower:
            return f"Laxmikanth Indian Polity 7th Edition Page {page}"
        elif "rs sharma" in name_lower or "ancient" in name_lower:
            return f"R.S. Sharma Ancient India History Page {page}"
        elif "satish chandra" in name_lower or "medieval" in name_lower:
            return f"Satish Chandra Medieval India History Page {page}"
        elif "bipan chandra" in name_lower or "struggle" in name_lower:
            return f"Bipan Chandra India's Struggle for Independence Page {page}"
        elif "survey" in name_lower:
            return f"Economic Survey Page {page}"
        elif "budget" in name_lower:
            return f"Union Budget Page {page}"
        elif "ncert" in name_lower:
            # Extract class and subject if possible
            match = re.search(r'class_(\d+)', name_lower)
            class_num = f"Class {match.group(1)}" if match else "NCERT"
            return f"{class_num} Textbook Page {page}"
        elif "pib" in name_lower:
            return "Press Information Bureau (PIB)"
        else:
            return f"{base_name} Page {page}"
            
import os
