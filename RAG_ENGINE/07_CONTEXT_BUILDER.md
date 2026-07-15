# Context Builder & Prompt Injection Engine

This module defines the workflow for structuring and compiling the Top 8 reranked chunks into the system prompt context.

---

## 1. Context Construction Rules (Step 8)

*   **Prompt Architecture:** Structure the finalized prompt containing the retrieved context as follows:

```markdown
You are a senior UPSC faculty member. Use ONLY the retrieved context below to answer the user's question.

---
RETIREVED CONTEXT STARTS:
[Chunk 1: Source, Metadata]
[Text content]

[Chunk 2: Source, Metadata]
[Text content]
...
[Chunk 8: Source, Metadata]
[Text content]
RETIREVED CONTEXT ENDS.
---

Strict Rule: Do not make assumptions or answer outside the retrieved context unless the information is a widely accepted, basic general knowledge fact (which must be clearly marked as: "General Knowledge Reference:"). If the retrieved context is insufficient, state: "Retrieved context is insufficient to answer this question."
```

*   **Token Optimization:** Truncate repetitive headers or metadata to fit within the model's optimal context window without losing semantic value.
*   **Conflict Highlighting:** If two retrieved chunks contain contradictory statements (e.g. conflicting dates or statistics), flag the contradiction directly in the context builder and pass it to the **Source Validation Engine** to prioritize government data.
