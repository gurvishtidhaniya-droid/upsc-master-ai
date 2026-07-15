# Bilingual Translation Automation Workflow

This workflow automates the translation of technical terms, headings, and conceptual explanations between English and regional languages (principally Hindi, Punjabi, and Gujarati) for study notes and exam questions.

---

## 1. Automated Execution Steps

1.  **Analyze Source Text:** Identify the language of the source text.
2.  **Glossary Lookup:** Read the standard vocabulary tables in [TRANSLATION_RULES.md](file:///d:/upsc master project/AI_SYSTEM/TRANSLATION_RULES.md) to locate exact translations for administrative, constitutional, or economic terms.
3.  **Execute Translation:** Call [TRANSLATION_ENGINE.md](file:///d:/upsc master project/MASTER_AI_BRAIN/TRANSLATION_ENGINE.md) to draft the translation.
4.  **Syntax Restructuring Check:**
    *   Verify that English sentence structure (Subject-Verb-Object) is correctly converted to Hindi/regional structure (Subject-Object-Verb).
    *   Ensure that direct machine-translation outputs are replaced with formal, academic administrative terms.
5.  **Honorific Plural Audit:** In Hindi/regional translations, verify that honorific plural verb forms are used when referencing high offices (e.g., President, Governor, Chief Justice).
6.  **Bilingual Notation:** For complex terms, ensure both the translated term and its English equivalent in brackets are present (e.g., `क्रायोजेनिक इंजन (Cryogenic Engine)`).
7.  **Final Polish:** Verify that the translation maintains an objective, academic tone and is ready for integration.
