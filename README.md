# Phenolyzer – multipage split

Your single-file app is now split into a 3-screen guided flow using Streamlit's
native multipage app mechanism (the `pages/` folder).

```
phenolyzer_app/
├── Phenolyzer.py                 ← entry point = Login page
├── common.py                     ← shared data loading + scoring/NLP functions
├── pages/
│   ├── 1_Patient_Details.py      ← patient intake form
│   └── 2_Phenotype_Selection.py  ← Steps 1-4 + results dashboard + PDF export
├── ui.py                         ← (your existing file — copy it in, unchanged)
└── (your data files: final_gene_hpo.xlsx, Structured_Questionnaire.xlsx,
     phenotype.hpoa, mondo-base.json, hp.json)
```

## What changed

- **`Phenolyzer.py`** is now a real login screen (previously disabled behind
  `if False:`). It sets `st.session_state.authenticated = True` on submit and
  calls `st.switch_page("pages/1_Patient_Details.py")`.
- **`pages/1_Patient_Details.py`** contains just the patient demographic/intake
  form. It guards against unauthenticated access (bounces back to the login
  page) and ends with a **"Continue to Phenotype Selection"** button.
- **`pages/2_Phenotype_Selection.py`** contains everything from Step 1
  (Clinical Questionnaire) through Step 4 (Run Analysis), the results
  dashboard, and the PDF export. It guards against unauthenticated access
  *and* against skipping patient details (checks that a patient name/ID was
  entered).
- **`common.py`** holds everything both content pages need: imports, file
  paths, constants (`BODY_ICONS`, etc.), the cached data loaders
  (`load_data`, `load_hpo_ontology`, `load_nlp`), the scoring/IC functions,
  the NCBI/GeneReviews/ClinVar fetchers, and `render_clinical_dashboard`.
  It's imported with `from common import *` in the phenotype page so none of
  your original function/variable names had to change.
- The default Streamlit sidebar page-nav is hidden on every page
  (`[data-testid='stSidebarNav']{display:none}`) so people can't jump ahead
  via the sidebar — navigation is only via the buttons you already have plus
  the new "Continue" button.

## To run it

1. Drop your existing `ui.py` and the 5 data files into this same folder
   (next to `Phenolyzer.py`).
2. From inside `phenolyzer_app/`, run:
   ```
   streamlit run Phenolyzer.py
   ```

## Nothing was rewritten

All of your original logic (HPO matching, NLP extraction, disease scoring,
DAG explorer, PDF generation, etc.) is untouched — it was only relocated into
the file that needs it. I did double check that all four files parse cleanly
with `python -m py_compile`, but since I don't have your data files or `ui.py`
here, I wasn't able to actually launch the app end-to-end — worth doing a
quick click-through on your side to confirm state carries across pages the
way you expect (patient info → phenotype selection → results).
