# Book Summarization Automation Workflow

This workflow automates the extraction, formatting, and generation of textbook chapters and references into structured notes.

---

## 1. Automated Execution Steps

1.  **Syllabus Lookup:** Scan [UPSC_SYLLABUS.md](file:///d:/upsc master project/MASTER_DATABASE/UPSC_SYLLABUS.md) to identify the target micro-topic.
2.  **Existing Content Check:** Scan [01_UPSC_SYLLABUS](file:///d:/upsc master project/MASTER_DATABASE/01_UPSC_SYLLABUS/) and [02_STATE_PCS_SYLLABUS](file:///d:/upsc master project/MASTER_DATABASE/02_STATE_PCS_SYLLABUS/) to avoid duplicate chapters.
3.  **Read Rules:** Load [BOOK_RULES.md](file:///d:/upsc master project/AI_SYSTEM/BOOK_RULES.md) to configure note-making standards (e.g., conceptual clarity, hierarchy).
4.  **Execute Generation:** Call [BOOK_GENERATOR.md](file:///d:/upsc master project/MASTER_AI_BRAIN/BOOK_GENERATOR.md) to draft the chapter structure.
5.  **Bilingual Formatting:** Translate headings and technical terms using [TRANSLATION_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/TRANSLATION_WORKFLOW.md).
6.  **Fact-Check Audit:** Run all statistics through [FACT_VALIDATION_ENGINE.md](file:///d:/upsc master project/KNOWLEDGE_ENGINE/FACT_VALIDATION_ENGINE.md).
7.  **File Save:** Save the finalized note as `MASTER_DATABASE/[Folder]/Chapter_[Number]_[Name].md`.
8.  **Update Tracker:** Mark the status as `Completed` in [UPSC_SYLLABUS.md](file:///d:/upsc master project/MASTER_DATABASE/UPSC_SYLLABUS.md) or [STATE_PCS_MAPPING.md](file:///d:/upsc master project/MASTER_DATABASE/STATE_PCS_MAPPING.md).
