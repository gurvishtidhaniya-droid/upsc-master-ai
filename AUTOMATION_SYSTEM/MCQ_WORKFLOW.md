# Prelims MCQ Generation Automation Workflow

This workflow automates the formulation of exam-standard Multiple Choice Questions (MCQs) for UPSC Prelims and State PCS.

---

## 1. Automated Execution Steps

1.  **Select Core Theme:** Map the target topic from [UPSC_SYLLABUS.md](file:///d:/upsc master project/MASTER_DATABASE/UPSC_SYLLABUS.md).
2.  **Verify Rules:** Load [MCQ_RULES.md](file:///d:/upsc master project/AI_SYSTEM/MCQ_RULES.md) to set difficulty levels and formatting constraints.
3.  **Draft Question:** Call [MCQ_GENERATOR.md](file:///d:/upsc master project/MASTER_AI_BRAIN/MCQ_GENERATOR.md) to draft the prompt, statements, and options.
4.  **Execute Trap Audit:** Run the question statements through the trap checklist in [MCQ_GENERATION_ENGINE.md](file:///d:/upsc master project/KNOWLEDGE_ENGINE/MCQ_GENERATION_ENGINE.md) (e.g., verifying ministry names, constitutional vs. statutory statuses, and extreme words).
5.  **Compile Explanation:** Dissect every single option and statement, providing detailed citations.
6.  **Fact-Check Audit:** Verify all factual claims using [FACT_VALIDATION_ENGINE.md](file:///d:/upsc master project/KNOWLEDGE_ENGINE/FACT_VALIDATION_ENGINE.md).
7.  **Bilingual Verification:** Ensure terms are translated using [TRANSLATION_WORKFLOW.md](file:///d:/upsc master project/AUTOMATION_SYSTEM/TRANSLATION_WORKFLOW.md).
8.  **File Save:** Save the questions in `MASTER_DATABASE/03_PYQ_DATABASE/`.
