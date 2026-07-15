# Fact Validation Engine: Verification & Citation Workflow

This engine defines the professional workflow for conducting fact-checks, validating demographic/economic data, and handling conflicting statistics for UPSC and State PCS.

---

## 1. Fact-Verification Workflow

Every statistic, Article number, historical date, or scheme parameter must be verified using the following pipeline before publication:

```
[Isolate Fact & Source] ──► [Sourcing Hierarchy Check] ──► [State Portal Cross-Check]
                                                                     │
[Review Audit & Log]   ◄── [Flag Unverified Data]  ◄── [Resolve Conflict Index]
```

### Step 1: Isolate Fact & Source
*   **Action:** Identify all quantitative data, historical claims, constitutional articles, and scheme parameters in the text. Locate the claimed source.

### Step 2: Sourcing Hierarchy Check
*   **Action:** Evaluate the source against the **Verification Hierarchy** (defined in `AI_SYSTEM/FACT_CHECK_RULES.md`):
    *   *Level 1:* Official Government Publications (PIB, Gazettes, Acts, Budgets, Supreme Court Judgments).
    *   *Level 2:* Standard Academic Reference Books (Laxmikant, R.S. Sharma, Satish Chandra, Bipan Chandra).
    *   *Level 3:* Secondary reports (reputed think tanks, international rankings, standard news platforms).

### Step 3: State Portal Cross-Check
*   **Action:** For state-specific content, bypass general search engines and verify directly against the **State Planning Commission** or **DESA** portals of the target state.

### Step 4: Resolve Conflict Index
*   **Action:** If Level 1 sources differ (e.g., state-specific GDP growth projections by RBI vs State Economic Survey), cite both with sources. Do not make arbitrary assumptions.

### Step 5: Flag Unverified Data
*   **Action:** If a fact cannot be confirmed via Level 1 or 2 sources, append the `[Verification Needed: Portal Name]` tag to the text.

### Step 6: Review Audit & Log
*   **Action:** Maintain a revision history log for all high-value data points (e.g., changes in IUCN Red List status, Ramsar site additions, state budget updates).

---

## 2. Mandatory Verification Checkpoints

*   **Schedules & Articles:** Check Part, Schedule, and Article numbers.
*   **Forest & Environment Cover:** Cross-verify with the biennial **India State of Forest Report (ISFR)**.
*   **Demographics:** Verify using the official **Census of India 2011** tables.
*   **Indices:** Verify publishing organization, India's rank, and total countries.
