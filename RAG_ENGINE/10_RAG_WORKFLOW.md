# RAG Orchestration Workflow: End-to-End Generation & Self-Audit

This document defines the complete end-to-end execution loop for the RAG architecture, coordinating retrieval, generation, and final quality audit steps for all 19 target exams.

---

## 1. End-to-End RAG Execution Loop

```
[Query Input] ──► [Hybrid Retrieval (Top 20)] ──► [Semantic Rerank (Top 8)]
                                                          │
[Final Output] ◄── [Self-Audit Check]  ◄── [Bilingual Answer Gen (Step 11)]
```

---

## 2. Bilingual Answer Generation Standards (Step 11)

Every generated note, study unit, or answer sheet must automatically contain:

*   **Syllabus Mapping:** Exact GS Paper and micro-theme link from [UPSC_SYLLABUS.md](file:///d:/upsc master project/MASTER_DATABASE/UPSC_SYLLABUS.md) or [STATE_PCS_MAPPING.md](file:///d:/upsc master project/MASTER_DATABASE/STATE_PCS_MAPPING.md).
*   **PYQ Trend Map:** References to relevant past papers (year, theme, directives).
*   **Static-Dynamic Linkage:** Latest news updates, welfare schemes, and committee reports.
*   **Visual Aids:** Mapped flowchart outlines or hand-drawn state map suggestions.
*   **Bilingual Format:** Technical terminology translated using the standard glossaries.

---

## 3. Self-Audit Quality Verification (Step 12)

Before final display, the output must pass these six self-auditing checkboxes:

1.  **✓ Zero Hallucination:** *Are all claims backed entirely by the retrieved context or basic GK?*
2.  **✓ Factual Accuracy:** *Have all dates, Articles, and numbers been cross-verified against high-rank sources?*
3.  **✓ Complete Citation:** *Is every statement of data, judgement, or committee accompanied by an academic citation?*
4.  **✓ Syllabus Coverage:** *Does the output address every micro-demand of the topic?*
5.  **✓ Standard Formatting:** *Are key identifiers bolded? Are clickable links formatted properly?*
6.  **✓ Exam Orientation:** *Are word limits, mark weighting, and state-specific adaptations aligned with the target commission?*

*If any check fails, the failing section is isolated and routed for automatic regeneration.*
