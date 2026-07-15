# Current Affairs Engine: Dynamic Content Sourcing & Integration

This engine defines the professional workflow for sourcing daily current affairs, mapping them to static GS concepts, and integrating them into publication-ready study notes and question banks.

---

## 1. Sourcing & Categorization Workflow

Run all daily current developments through the following pipeline:

```
[Authoritative Sourcing] ──► [Static GS Mapping] ──► [Mains Issue Analysis]
                                                                │
[State-GK Adaptation]   ◄── [Bilingual Lexicon]  ◄── [Prelims Fact Check]
```

### Step 1: Authoritative Sourcing
*   **Action:** Extract news items from verified sources:
    *   *National:* PIB releases, Rajya Sabha TV summaries, *The Hindu*, *Indian Express* (Explained), *Livemint* (Economy).
    *   *State-Specific:* State PR bulletins, official regional newspapers, and state planning board updates.

### Step 2: Static GS Mapping
*   **Action:** Align the news event with a specific GS Paper and syllabus keyword.
    *   *Example:* A news report on "Vaporized Hydrogen Peroxide use in space" maps to *GS 3: Space & Biotechnology*.

### Step 3: Mains Issue Analysis (360-Degree View)
*   **Action:** Analyze the development for Mains answers:
    *   *Why in news:* Immediate context.
    *   *Core issues:* Legal, financial, or ethical bottlenecks.
    *   *Pros & Cons:* Arguments for and against the policy/technology.
    *   *Way Forward:* Recommendations of standard committees or panels.

### Step 4: Prelims Fact Extraction (High-Yield Data)
*   **Action:** Isolate factual information for Prelims MCQs:
    *   *Nodal ministries & departments.*
    *   *Regulatory bodies, commissions, and their structures.*
    *   *Geographical coordinates, maps, and protected boundaries.*

### Step 5: Bilingual Lexicon Mapping
*   **Action:** Translate new terminology bilingually (e.g., *Sovereign Green Bonds* -> *संप्रभु हरित बॉण्ड*, *Carbon Border Adjustment Mechanism* -> *कार्बन सीमा समायोजन तंत्र*).

### Step 6: State-GK Adaptation
*   **Action:** Cross-verify how national policy impacts different states, or extract unique state current events (e.g., state budget releases, local indices).

---

## 2. Integration Output Layout

Every current affairs entry must be structured using the **Dynamic Bulletin Template** defined in `AI_SYSTEM/CURRENT_AFFAIRS_RULES.md`, ensuring all information is structured, verified, and mapped bilingually.
