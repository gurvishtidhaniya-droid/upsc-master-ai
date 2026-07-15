# Source Validation & Conflict Resolution Engine

This module defines the validation checks applied to resolve contradictions, verify data authenticity, and prioritize primary government sources.

---

## 1. Prioritizing Primary Government Sources (Step 10)

If multiple retrieved chunks provide conflicting statistics or interpretations, prioritize sources using the following hierarchy:

```
┌────────────────────────────────────────────────────────┐
│ Rank 1: Gazette of India / Legislative Acts / Supreme  │
│         Court Judgments / Parliamentary Reports        │
├────────────────────────────────────────────────────────┤
│ Rank 2: PIB releases / NITI Aayog / Economic Survey    │
├────────────────────────────────────────────────────────┤
│ Rank 3: Standard reference textbooks (Laxmikanth,      │
│         R.S. Sharma, Satish Chandra, etc.)             │
├────────────────────────────────────────────────────────┤
│ Rank 4: Reputed secondary news media summaries         │
└────────────────────────────────────────────────────────┘
```

---

## 2. Conflict Resolution Workflow

When a conflict is detected in retrieved data:
1.  **Map Sources:** Check the metadata fields `authority_level` (defined in [02_VECTOR_DATABASE.md](file:///d:/upsc master project/RAG_ENGINE/02_VECTOR_DATABASE.md)) for all conflicting chunks.
2.  **Filter by Rank:** Retain the data point from the higher-ranked source.
3.  **Audit Log:** If the conflict cannot be resolved automatically (e.g. two Rank 2 sources conflict on a projected figure), state the conflict explicitly in the final output.
    *   *Example:* *"While the Ministry of Finance release cites X, the NITI Aayog projection estimates Y."*
4.  **Reject Unofficial Sources:** Never use commercial coaching blogs or unverified secondary files to override Level 1 or Level 2 reference books.
