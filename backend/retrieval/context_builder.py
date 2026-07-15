from typing import List, Dict, Any
from backend.citation.formatter import CitationFormatter

class ContextBuilder:
    """
    Compiles context frames from reranked chunks, enforces grounding rules,
    prioritizes government references, and inserts citation keys.
    """

    @staticmethod
    def build(chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Prioritize government sources (Rank 1: Budget, Survey, PIB, Acts, Supreme Court)
        def get_rank(c):
            src = c["metadata"].get("source_file", "").lower()
            gov_tags = ["survey", "budget", "pib", "prs", "niti", "act", "judgment", "constitution"]
            return 1 if any(t in src for t in gov_tags) else 2

        # Sort: higher priority sources first, then by rerank score descending
        prioritized = sorted(chunks, key=lambda x: (get_rank(x), -x.get("rerank_score", 0)))
        
        context_blocks = []
        sources = []
        
        for idx, chunk in enumerate(prioritized):
            meta = chunk["metadata"]
            file_path = meta.get("source_file", "Unknown")
            page = meta.get("page", "N/A")
            citation = CitationFormatter.get_citation(file_path, str(page))
            
            block_str = (
                f"--- CONTEXT BLOCK {idx + 1} | Reference: {citation} ---\n"
                f"Content:\n{chunk['text']}\n"
            )
            context_blocks.append(block_str)
            sources.append({
                "citation": citation,
                "file": file_path,
                "page": page,
                "score": chunk.get("rerank_score", 0.0)
            })

        system_prompt_context = (
            "SYSTEM CONTEXT PROMPT:\n"
            "Analyze the user query based ONLY on the following grounded reference blocks.\n"
            "Cite all claims using the citation keys (e.g. [Laxmikanth Indian Polity 7th Edition Page 45]).\n\n"
            "RETRIEVED REFERENCE BLOCKS:\n" + "\n".join(context_blocks)
        )

        return {
            "context_prompt": system_prompt_context,
            "sources": sources
        }
