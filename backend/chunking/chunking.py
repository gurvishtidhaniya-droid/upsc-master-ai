import re
from typing import List, Dict, Any

class SemanticChunker:
    """
    Service class for splitting text/pages into semantic, contextual chunks (400-1000 words).
    Preserves exact page numbers, heading paths, and overlap logic.
    """
    
    def __init__(self, min_size: int = 400, max_size: int = 1000, overlap: int = 100):
        self.min_size = min_size
        self.max_size = max_size
        self.overlap = overlap

    def split(self, pages: Any, source_metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        # Normalize input to list of pages
        if isinstance(pages, str):
            pages_list = [{"page_number": 1, "text": pages, "headings": [], "tables": "", "has_images": False}]
        elif isinstance(pages, dict) and "pages" in pages:
            pages_list = pages["pages"]
        elif isinstance(pages, list):
            pages_list = pages
        else:
            raise ValueError("Unsupported input format for semantic chunking.")

        chunks = []
        active_headings = []
        
        current_chunk = []
        current_words = 0
        page_num = 1
        chunk_start_page = 1
        has_images = False
        
        for p in pages_list:
            page_num = p.get("page_number", 1)
            text = p.get("text", "")
            tables = p.get("tables", "")
            has_images = has_images or p.get("has_images", False)
            
            # Incorporate tables into text for this page
            if tables:
                text += "\n\n### Extracted Tabular Data (Page " + str(page_num) + "):\n" + tables
                
            lines = text.split('\n')
            for line in lines:
                line_stripped = line.strip()
                if not line_stripped:
                    continue
                
                # Check for heading to maintain path stack
                heading_match = re.match(r'^(#{1,6})\s+(.*)$', line_stripped)
                if heading_match:
                    level = len(heading_match.group(1))
                    heading_text = heading_match.group(2)
                    
                    # Manage heading stack hierarchy
                    active_headings = active_headings[:level - 1]
                    active_headings.append(heading_text)
                    
                    # If heading is found and we have enough words, split chunk
                    if current_words >= self.min_size:
                        chunks.append(self._build_chunk(current_chunk, active_headings[:-1], chunk_start_page, source_metadata, has_images))
                        # Maintain overlap
                        current_chunk = current_chunk[-3:] if len(current_chunk) > 3 else current_chunk
                        current_words = sum(len(l.split()) for l in current_chunk)
                        chunk_start_page = page_num
                        has_images = p.get("has_images", False)  # Reset has_images for new chunk
                
                if not current_chunk:
                    chunk_start_page = page_num
                    
                current_chunk.append(line)
                current_words += len(line_stripped.split())
                
                if current_words >= self.max_size:
                    chunks.append(self._build_chunk(current_chunk, active_headings, chunk_start_page, source_metadata, has_images))
                    current_chunk = current_chunk[-3:] if len(current_chunk) > 3 else current_chunk
                    current_words = sum(len(l.split()) for l in current_chunk)
                    chunk_start_page = page_num
                    has_images = p.get("has_images", False)

        # Write final chunk at end of document
        if current_chunk:
            chunks.append(self._build_chunk(current_chunk, active_headings, chunk_start_page, source_metadata, has_images))

        return chunks

    def split_text(self, text: str, source_metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        return self.split(text, source_metadata=source_metadata)

    def _build_chunk(self, lines: List[str], headings: List[str], page_num: int, source_metadata: Dict[str, Any], has_images: bool) -> Dict[str, Any]:
        body = "\n".join(lines)
        heading_path = " > ".join(headings) if headings else "Root"
        
        # Structure context header
        chunk_text = f"Section Context: {heading_path}\n\n{body}"
        
        # Populate and clean metadata
        meta = {}
        if source_metadata:
            meta.update(source_metadata)
            
        meta["heading_context"] = heading_path
        meta["page"] = page_num
        meta["has_images"] = has_images
        meta["word_count"] = len(body.split())
        
        # Extract basic keywords from body text
        words = re.findall(r'\b[a-zA-Z]{4,15}\b', body)
        word_freq = {}
        stop_words = {"this", "that", "with", "from", "they", "them", "their", "have", "were", "been", "about", "there", "would"}
        for w in words:
            w_lower = w.lower()
            if w_lower not in stop_words:
                word_freq[w_lower] = word_freq.get(w_lower, 0) + 1
        
        sorted_keys = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        keywords_list = [item[0] for item in sorted_keys[:8]]
        meta["keywords"] = ",".join(keywords_list)
        
        # Determine topic and chapter
        meta["chapter"] = headings[0] if headings else "General"
        meta["topic"] = headings[-1] if headings else "General"

        return {
            "text": chunk_text,
            "metadata": meta
        }
