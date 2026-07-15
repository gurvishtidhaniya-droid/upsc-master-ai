# Document Index & Sourcing Engine

This module defines the scanning and text extraction workflows for indexing and cataloging all reference materials in the project.

---

## 1. Directory Scanning Protocol (Step 1)

The system automatically crawls the following workspace directories recursively:

*   **`NCERT/`** (Standard basic textbooks)
*   **`book/`** (Reference textbooks, e.g., Laxmikant, RS Sharma, Satish Chandra)
*   **`geography/`**, **`history/`**, **`economy/`**, **`environment/`**, **`ethics/`** (Subject folders)
*   **`disaster management/`**, **`internal security/`**, **`international relation/`** (Syllabus folders)
*   **`revision/`**, **`sunya ias1`** (Revision & current affairs compilations)
*   **`mains 2026/`**, **`mains material/`** (Mains-specific documents)
*   **`MASTER_DATABASE/`** (Welfare schemes, budgets, reports, and mapped facts)

---

## 2. Document Parser & Text Extraction (Step 2)

Extract raw text from files based on extension types:

```
┌────────────────────────────────────────────────────────┐
│ .pdf  ──► PyPDF2 / pdfplumber (Extract text & tables)  │
├────────────────────────────────────────────────────────┤
│ .docx ──► python-docx (Extract text, keeping structure) │
├────────────────────────────────────────────────────────┤
│ .md   ──► Markdown Parser (Extract text & headers)      │
├────────────────────────────────────────────────────────┤
│ .txt  ──► UTF-8 Text Reader                            │
└────────────────────────────────────────────────────────┘
```

*   **Metadata Tagging:** For every parsed document, attach mandatory system metadata:
    *   `Source_Name`: File name.
    *   `Path`: Absolute file path in workspace.
    *   `Last_Modified`: Timestamp.
    *   `Document_Type`: NCERT / Standard Book / Scheme / Report / PYQ.
    *   `Subject_Paper`: GS 1 / GS 2 / GS 3 / GS 4 / CSAT / Optional.
