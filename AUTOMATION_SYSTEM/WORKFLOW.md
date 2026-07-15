# Master Automation Workflow: Integrated System Execution

This document defines the master automation workflow that orchestrates the integration of all previous systems (`Agent.md`, `AI_SYSTEM`, `MASTER_DATABASE`, `KNOWLEDGE_ENGINE`, and `MASTER_AI_BRAIN`) to process any query or content task.

---

## 1. Integrated System Automation Map

Every request is processed through a closed-loop automated system:

```
                  ┌──────────────────────────────┐
                  │        Input Request         │
                  └──────────────┬───────────────┘
                                 │
                  ┌──────────────▼──────────────┐
                  │       MASTER_AI_BRAIN       │ (Reads Agent.md & Configures Persona)
                  │       (MASTER_PROMPT)        │
                  └──────────────┬───────────────┘
                                 │
                  ┌──────────────▼──────────────┐
                  │      KNOWLEDGE_ENGINE       │ (Processes Content using specific Engine)
                  │   (Prelims/Mains/State)     │
                  └──────────────┬───────────────┘
                                 │
                  ┌──────────────▼──────────────┐
                  │          AI_SYSTEM          │ (Enforces formatting, translation glossary,
                  │      (Rules validation)      │  and diagram outline guidelines)
                  └──────────────┬───────────────┘
                                 │
                  ┌──────────────▼──────────────┐
                  │       MASTER_DATABASE       │ (Verifies facts against Data Bank/Reports
                  │     (Persistence & Log)     │  and saves output in correct folder)
                  └─────────────────────────────┘
```

---

## 2. Automated Sequence of Operations

1.  **Rule Initialization:** Read [Agent.md](file:///d:/upsc master project/Agent.md) and [MASTER_PROMPT.md](file:///d:/upsc master project/MASTER_AI_BRAIN/MASTER_PROMPT.md) to initialize the senior UPSC faculty persona.
2.  **Syllabus & Trend Audit:** Map the input topic against the indices in [UPSC_SYLLABUS.md](file:///d:/upsc master project/MASTER_DATABASE/UPSC_SYLLABUS.md) and [STATE_PCS_MAPPING.md](file:///d:/upsc master project/MASTER_DATABASE/STATE_PCS_MAPPING.md).
3.  **Execute Specific Workflow:** Delegate to the corresponding workflow module:
    *   *Textbook chapter:* Run [BOOK_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/BOOK_WORKFLOW.md).
    *   *Syllabus Topic notes:* Run [NOTES_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/NOTES_WORKFLOW.md).
    *   *Prelims MCQs:* Run [MCQ_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/MCQ_WORKFLOW.md).
    *   *Mains answer/essay:* Run [MAINS_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/MAINS_WORKFLOW.md).
    *   *Current affairs / schemes:* Run [CURRENT_AFFAIRS_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/CURRENT_AFFAIRS_WORKFLOW.md).
4.  **Bilingual Translation & Fact Validation:** Run the output through [TRANSLATION_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/TRANSLATION_WORKFLOW.md) and [FACT_VALIDATION_ENGINE.md](file:///d:/upsc master project/KNOWLEDGE_ENGINE/FACT_VALIDATION_ENGINE.md).
5.  **Quality Control Check:** Verify formatting against [FINAL_OUTPUT_STANDARD.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/FINAL_OUTPUT_STANDARD.md) and [PROJECT_CHECKLIST.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/PROJECT_CHECKLIST.md).
6.  **Persistence:** Save the finalized output to [MASTER_DATABASE](file:///d:/upsc master project/MASTER_DATABASE/).
