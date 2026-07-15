# Document Chunking Strategy

This module defines the rules for splitting extracted text into optimal, semantic chunks to ensure high-accuracy search results and preserve context.

---

## 1. Semantic Chunking Rules (Step 3)

Avoid raw character-based or page-based splitting. Instead, split text based on semantic boundaries:

*   **Size Limits:** Keep chunk sizes between **500 and 1,000 words** to ensure complete context representation without dilution.
*   **Header Preservation:** Always prepend the parent headers and subheadings to every chunk.
    *   *Example:* If splitting a chapter on *Directive Principles*, every chunk must start with: `[History] > [GS 2 Polity] > [Directive Principles of State Policy]` before the body text.
*   **Logical Boundary Splitting:** Split only at paragraph endings, section boundaries (`---`), or lists. Never split a sentence, bullet point, or table row in half.
*   **Table & Lists Preservation:** If a document contains a table, keep the entire table in a single chunk. If a table exceeds 1,000 words, split it by rows, replicating the column headers in each sub-chunk.
*   **Overlap Window:** Maintain a **100-word overlap** between consecutive chunks to ensure continuity of logical context.
