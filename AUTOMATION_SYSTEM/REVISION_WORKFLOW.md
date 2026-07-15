# Revision Resource Creation Automation Workflow

This workflow automates the extraction and synthesis of detailed chapters into compact revision cards, mnemonics, and active recall flashcard questions.

---

## 1. Automated Execution Steps

1.  **Load Source Material:** Input detailed chapter notes or study units.
2.  **Core Fact Sourcing:** Execute the fact-sourcing pipeline in [REVISION_ENGINE.md](file:///d:/upsc master project/KNOWLEDGE_ENGINE/REVISION_ENGINE.md) to extract key articles, dates, and numbers.
3.  **Draft Synthesis Card:** Call [REVISION_ENGINE.md](file:///d:/upsc master project/MASTER_AI_BRAIN/REVISION_ENGINE.md) to format the revision card layout.
4.  **Formulate Mnemonics:** Run the list of facts through [MEMORY_ENGINE.md](file:///d:/upsc master project/KNOWLEDGE_ENGINE/MEMORY_ENGINE.md) to generate acronyms, associations, or visual maps.
5.  **Generate Flashcards:** Formulate 5–10 active recall question-and-answer prompts.
6.  **Fact-Check Audit:** Verify all facts using [FACT_VALIDATION_ENGINE.md](file:///d:/upsc master project/KNOWLEDGE_ENGINE/FACT_VALIDATION_ENGINE.md).
7.  **Bilingual Verification:** Ensure terms are translated using [TRANSLATION_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/TRANSLATION_WORKFLOW.md).
8.  **File Save:** Save the finalized revision cards under `MASTER_DATABASE/16_INDEX/` or `MASTER_DATABASE/11_FACTS/`.
9.  **Spaced Repetition Schedule:** Calculate and log the periodic interval drill dates for the user.
