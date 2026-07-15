# Answer Writing Engine: Mains Model Answer Generation Workflow

This engine defines the professional workflow for drafting, structuring, and refining Mains model answers and essay frameworks for UPSC CSE and State PCS.

---

## 1. Mains Answer Writing Workflow

Generate publication-ready Mains answers by executing the following step-by-step pipeline:

```
[Question Breakdown] ──► [Directive Decoding] ──► [Brainstorm & Value-Add Link]
                                                                  │
[Peer-Style Evaluation] ◄── [Final Review & Edit]  ◄── [Structured Drafting]
```

### Step 1: Question Breakdown (Micro-Demands)
*   **Action:** Deconstruct the question into its constituent sub-parts. Count the sub-demands.
    *   *Example:* "Describe the role of Panchayati Raj Institutions in local governance. What are the key challenges they face? Suggest solutions." (3 sub-parts: 1. Role, 2. Challenges, 3. Solutions).

### Step 2: Directive Decoding
*   **Action:** Match the directive word with its expected analytical output (as defined in `AI_SYSTEM/PYQ_RULES.md`):
    *   *Discuss:* Debate both sides.
    *   *Critically Analyze:* Microscope evaluation (positive, negative, verdict).
    *   *Evaluate:* Quantitative/qualitative success assessment.

### Step 3: Brainstorming & Value-Add Linkage (GS Paper Mapping)
*   **Action:** Map relevant value additions:
    *   *Constitutional Articles / Supreme Court Judgments (GS 2).*
    *   *Economic stats, committees, or environmental reports (GS 3).*
    *   *Nolan Principles, ethical dilemmas, or quotes (GS 4).*

### Step 4: Structured Drafting (IBC Format)
*   **Action:** Write the answer keeping word limits in mind (150/250 words for UPSC, state-specific micro/short limits for RPSC/MPPSC, long descriptive limits for BPSC/JPSC):
    1.  **Introduction:** Define terms, quote statistics, or provide constitutional context.
    2.  **Body Paragraphs:** Use bold subheadings corresponding to the question's micro-demands. List points using bullet format.
    3.  **Schematic Integration:** Draw a flowchart, map, or hub-and-spoke diagram.
    4.  **Conclusion:** Summarize with a forward-looking, policy-aligned recommendation.

### Step 5: Final Review & Bolding
*   **Action:** Underline or **bold** key terms, articles, judgments, and committee names to ensure high readability.

### Step 6: Evaluator Audit Check
*   **Action:** Assess the final draft against the official marking criteria: *Has every micro-demand been addressed? Is the tone balanced? Are assertions backed by data?*
