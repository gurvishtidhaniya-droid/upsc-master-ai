# MCQ Generation Engine: Prelims Question Formulation Workflow

This engine defines the professional workflow for drafting, testing, and verifying Multiple Choice Questions (MCQs) for UPSC Prelims and State PCS examinations.

---

## 1. MCQ Formulation Pipeline

Run every MCQ creation task through the following pipeline to ensure publication-readiness:

```
[Topic Sourcing & Mapping] ──► [Statement Drafting] ──► [Option & Distractor Design]
                                                                   │
[Review & Final Verification] ◄── [Explanation Writing]  ◄── [UPSC Trap Audit]
```

### Step 1: Topic Sourcing & Mapping
*   **Action:** Select a core theme from the syllabus (e.g., *GS 3: Ramsar Wetlands*). Map its past PYQ testing density.

### Step 2: Statement Drafting (The Core Content)
*   **Action:** Write 2–4 statements based on standard reference books or current reports.
    *   *Rule of Mix:* Combine 1 basic static fact, 1 analytical deduction, and 1 current affairs detail.

### Step 3: Option & Distractor Design
*   **Action:** Design the answer choices. Implement the targeted exam's option style (e.g., standard UPSC pair matching: *"Only one pair, Only two pairs"* vs. traditional *"1 and 2 only"*).
    *   *Rule of Plausibility:* Ensure incorrect options represent common candidate misconceptions.

### Step 4: UPSC / State PCS Trap Audit
*   **Action:** Audit the questions for classic testing traps:
    *   *Ministry Swap:* (e.g., changing Ministry of Environment to Ministry of Earth Sciences).
    *   *Statutory vs. Constitutional Swap:* (e.g., calling the National Human Rights Commission a constitutional body).
    *   *Extreme Words check:* (e.g., verifying if the use of words like "always", "completely", or "only" is factually justified or serving as a deliberate trap).

### Step 5: Explanation Writing (Statement Dissection)
*   **Action:** Write a comprehensive, step-by-step key explanation:
    *   Confirm the correct answer key.
    *   Dissect every single statement, detailing exactly why it is correct or incorrect.
    *   Add a **"Concept Capsule"** or **"State GK Value Addition"** box for revision.

### Step 6: Review & Final Verification
*   **Action:** Run all statements through the **Fact Validation Engine** to ensure 100% accuracy before saving.
