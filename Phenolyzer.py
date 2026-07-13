import pandas as pd
import streamlit as st
import json
import os
import re
import math
import urllib.request
import urllib.parse
import urllib.error
import spacy
from typing import Any
from itertools import combinations
from collections import defaultdict
from negspacy.negation import Negex
from negspacy.termsets import termset
import plotly.express as px
import plotly.graph_objects as go

from collections import Counter

from streamlit_agraph import (
    agraph,
    Node,
    Edge,
    Config
)
from ui import (
    get_global_css,
    get_login_css,
    get_login_canvas_html,
    get_login_header_html,
    get_login_card_html,
    get_login_script_html,
    get_login_footer_html,
)

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NeoScreen",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Login removed: always authenticated ───────────────────────────────────────
if False:
    # ── Full-page CSS: hide Streamlit chrome, set background ──────────────
    st.markdown(get_login_css(), unsafe_allow_html=True)

    # ── Animated fullscreen canvas background ─────────────────────────────
    import streamlit.components.v1 as _components
    _components.html(get_login_canvas_html(), height=0, scrolling=False)

    # ── Header bar ─────────────────────────────────────────────────────────
    st.markdown(get_login_header_html(), unsafe_allow_html=True)

    # ── Login card (static HTML – branding + disclaimer) ───────────────────
    st.markdown(get_login_card_html(), unsafe_allow_html=True)

    # ── Streamlit form fields, centered to card width ──────────────────────
    _, center, _ = st.columns([1, 1.4, 1])
    with center:
        username = st.text_input("Patient / User ID", placeholder="e.g. CLI-8829-01", key="login_username_input")
        password = st.text_input("Password", placeholder="••••••••", type="password", key="login_password_input")
        if st.button("Login  ›", key="login_btn"):
            if username.strip() and password.strip():
                st.session_state.authenticated = True
                st.session_state.login_user = username.strip()
                st.rerun()
            else:
                st.error("Please enter both Clinician ID and password.")

        # ── Seamless login: auto-focus username, Enter key submits ────────
        import streamlit.components.v1 as _login_comp
        _login_comp.html(get_login_script_html(), height=0)

    # ── Below-form disclaimer + warning ────────────────────────────────────
    st.markdown(get_login_footer_html(), unsafe_allow_html=True)

    st.stop()

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown(get_global_css(), unsafe_allow_html=True)

# ── Page Title ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="page-header" style="margin-bottom:24px;padding:28px 36px 22px;text-align:center;">
    <h1 class="ph-title" style="font-size:1.7rem;margin-bottom:6px;text-align:center;">
        Phenotype-Based Disease Prioritisation
    </h1>
    <p class="ph-sub" style="font-size:0.88rem;margin:0 auto;text-align:center;max-width:640px;">
        Select clinical phenotypes from the structured questionnaire, upload a report, or paste
        clinical notes to identify candidate genes and associated disorders.
    </p>
</div>
""", unsafe_allow_html=True)

# ── Patient Information Banner ─────────────────────────────────────────────────
st.markdown("""
<div class="step-label" style="margin-top:4px">
    <div class="step-label-dot"></div>Patient Information
</div>
""", unsafe_allow_html=True)

# ── Row 1: Name / ID / DOB / Sex ──────────────────────────────────────────────
_pi_r1c1, _pi_r1c2, _pi_r1c3, _pi_r1c4 = st.columns([2, 2, 2, 1.5])
with _pi_r1c1:
    patient_name = st.text_input(
        "Patient Name",
        placeholder="e.g. John Doe",
        key="patient_name_input",
        help="Full name of the patient for the report header"
    )
with _pi_r1c2:
    patient_number = st.text_input(
        "Patient ID / Case Number",
        placeholder="e.g. PT-2024-00123",
        key="patient_number_input",
        help="Hospital or case ID that will appear on the exported report"
    )
with _pi_r1c3:
    patient_dob = st.text_input(
        "Date of Birth",
        placeholder="e.g. 01 Jan 2024",
        key="patient_dob_input",
        help="Patient date of birth for the report"
    )
with _pi_r1c4:
    _sex_options = ["Male", "Female"]
    _sex_current = st.session_state.get("_patient_sex", "Male")
    _sex_default = _sex_options.index(_sex_current) if _sex_current in _sex_options else 0
    patient_sex = st.radio(
        "Sex",
        options=_sex_options,
        index=_sex_default,
        horizontal=True,
        key="patient_sex_radio",
    )
    st.session_state["_patient_sex"] = patient_sex

# ── Row 2: Age at presentation / Gestational age / Birth weight / Referral date ─
_pi_r2c1, _pi_r2c2, _pi_r2c3, _pi_r2c4 = st.columns([2, 2, 2, 2])
with _pi_r2c1:
    patient_age_presentation = st.text_input(
        "Age at Presentation",
        placeholder="e.g. 3 days / 2 months",
        key="patient_age_pres_input",
        help="Age of the patient at time of referral or presentation"
    )
with _pi_r2c2:
    patient_gestational_age = st.text_input(
        "Gestational Age",
        placeholder="e.g. 36+2 weeks",
        key="patient_gest_age_input",
        help="Gestational age at birth (weeks+days)"
    )
with _pi_r2c3:
    patient_birth_weight = st.text_input(
        "Birth Weight (grams)",
        placeholder="e.g. 2850",
        key="patient_bw_input",
        help="Birth weight in grams"
    )
with _pi_r2c4:
    patient_referral_date = st.text_input(
        "Referral / Sample Date",
        placeholder="e.g. 15 Jun 2025",
        key="patient_referral_date_input",
        help="Date of referral or sample collection"
    )

# ── Row 3: Referring clinician / Hospital / Ward ───────────────────────────────
_pi_r3c1, _pi_r3c2, _pi_r3c3 = st.columns([2, 2, 2])
with _pi_r3c1:
    patient_clinician = st.text_input(
        "Referring Clinician",
        placeholder="e.g. Dr. A. Sharma",
        key="patient_clinician_input",
        help="Name of the referring doctor or clinician"
    )
with _pi_r3c2:
    patient_hospital = st.text_input(
        "Hospital / Institution",
        placeholder="e.g. AIIMS New Delhi",
        key="patient_hospital_input",
        help="Name of the referring hospital or institution"
    )
with _pi_r3c3:
    patient_ward = st.text_input(
        "Ward / Department",
        placeholder="e.g. NICU / Paediatrics",
        key="patient_ward_input",
        help="Ward or department from which the patient is referred"
    )

# ── Row 4: Clinical flags + Medications ───────────────────────────────────────
_pi_r4c1, _pi_r4c2, _pi_r4c3 = st.columns([1.5, 1.5, 3])
with _pi_r4c1:
    patient_consanguinity = st.selectbox(
        "Consanguinity",
        options=["Unknown", "Yes", "No"],
        key="patient_consanguinity_input",
        help="Are the parents consanguineous (related)?"
    )
with _pi_r4c2:
    patient_family_history = st.selectbox(
        "Family History of Similar Condition",
        options=["Unknown", "Yes", "No"],
        key="patient_family_hx_input",
        help="Is there a known family history of a similar condition?"
    )
with _pi_r4c3:
    patient_medications = st.text_input(
        "Current Medications (if any)",
        placeholder="e.g. Phenobarbitone 5mg/kg/day, Vitamin D",
        key="patient_medications_input",
        help="List medications the patient is currently taking"
    )

# ── Row 5: Contact Details ───────────────────────────────────────────────────
st.markdown("""
<div class="step-label" style="margin-top:16px;margin-bottom:4px">
    <div class="step-label-dot"></div>Contact Details
</div>
""", unsafe_allow_html=True)
_pi_r5c1, _pi_r5c2, _pi_r5c3 = st.columns([2, 2, 2])
with _pi_r5c1:
    patient_contact_name = st.text_input(
        "Contact Person Name",
        placeholder="e.g. Parent / Guardian name",
        key="patient_contact_name_input",
        help="Name of parent, guardian, or primary contact"
    )
with _pi_r5c2:
    patient_contact_phone = st.text_input(
        "Contact Phone Number",
        placeholder="e.g. +91 98765 43210",
        key="patient_contact_phone_input",
        help="Phone number of the contact person"
    )
with _pi_r5c3:
    patient_contact_email = st.text_input(
        "Contact Email",
        placeholder="e.g. contact@example.com",
        key="patient_contact_email_input",
        help="Email address of the contact person"
    )

# ── Store all fields in session state ─────────────────────────────────────────
_proforma_fields = {
    "_patient_name":            patient_name,
    "_patient_number":          patient_number,
    "_patient_dob":             patient_dob,
    "_patient_sex":             st.session_state.get("_patient_sex", ""),
    "_patient_age_presentation": patient_age_presentation,
    "_patient_gestational_age": patient_gestational_age,
    "_patient_birth_weight":    patient_birth_weight,
    "_patient_referral_date":   patient_referral_date,
    "_patient_clinician":       patient_clinician,
    "_patient_hospital":        patient_hospital,
    "_patient_ward":            patient_ward,
    "_patient_consanguinity":   patient_consanguinity,
    "_patient_family_history":  patient_family_history,
    "_patient_medications":     patient_medications,
    "_patient_contact_name":    patient_contact_name,
    "_patient_contact_phone":   patient_contact_phone,
    "_patient_contact_email":   patient_contact_email,
}
for _k, _v in _proforma_fields.items():
    if _v:
        st.session_state[_k] = _v

st.markdown('<hr class="nbs-hr" style="margin-top:12px">', unsafe_allow_html=True)

# ==========================================================
# FILE PATHS
# ==========================================================
BASE_DIR           = os.path.dirname(__file__)
GENE_FILE          = os.path.join(BASE_DIR, "final_gene_hpo.xlsx")
QUESTIONNAIRE_FILE = os.path.join(BASE_DIR, "Structured_Questionnaire.xlsx")
HPO_FILE           = os.path.join(BASE_DIR, "phenotype.hpoa")
MONDO_FILE         = os.path.join(BASE_DIR, "mondo-base.json")

# ==========================================================
# CONSTANTS
# ==========================================================
GENERIC_SINGLES = {
    "delay", "abnormality", "abnormal", "dysfunction",
    "disorder", "syndrome", "disease", "deficiency",
    "failure", "loss", "reduced", "increased", "impaired"
}
STOPWORDS = {"the", "a", "an", "of", "in", "with", "and", "or"}

# Body part → icon mapping for UI
BODY_ICONS = {
    "Neurological": "🧠",
    "Cardiovascular": "❤️",
    "Metabolic": "⚗️",
    "Hepatic": "🫀",
    "Musculoskeletal": "🦴",
    "Ophthalmological": "👁️",
    "Dermatological": "🩹",
    "Renal": "🫘",
    "Endocrine": "🔬",
    "Respiratory": "🫁",
    "Hematological": "🩸",
    "Gastrointestinal": "🫃",
    "Immunological": "🛡️",
    "Developmental": "📈",
    "Auditory": "👂",
}

# ==========================================================
# LOAD DATA - SILENT + UTF-8 FIX
# ==========================================================
@st.cache_data(show_spinner=False)
def load_data():
    """Load all clinical databases - silent loading with UTF-8 encoding"""
    for f in [GENE_FILE, QUESTIONNAIRE_FILE, HPO_FILE, MONDO_FILE]:
        if not os.path.exists(f):
            st.error(f"Missing file: {f}")
            try:
                st.stop()
            except Exception:
                raise FileNotFoundError(f"Missing required data file: {f}")

    gene_df          = pd.read_excel(GENE_FILE)
    questionnaire_df = pd.read_excel(QUESTIONNAIRE_FILE)

    hpo_df = pd.read_csv(
        HPO_FILE, sep="\t", comment="#",
        header=0, dtype=str, encoding='utf-8'  # ← UTF-8 encoding
    )
    hpo_df.columns = hpo_df.columns.str.strip().str.lower()

    rename_map = {
        "database_id": "disease_id",
        "diseaseid":   "disease_id",
        "hpo_id":      "hpo_id",
        "phenotype_id":"hpo_id",
        "disease_name":"disease_name",
        "qualifier":   "qualifier",
        "aspect":      "aspect",
    }
    hpo_df.rename(columns={k: v for k, v in rename_map.items() if k in hpo_df.columns}, inplace=True)

    for needed in ["disease_id", "hpo_id"]:
        if needed not in hpo_df.columns:
            st.error(f"phenotype.hpoa is missing column '{needed}'. Found: {list(hpo_df.columns)}")
            try:
                st.stop()
            except Exception:
                raise ValueError(f"phenotype.hpoa is missing required column: {needed}")

    if "aspect" in hpo_df.columns:
        hpo_df = hpo_df[hpo_df["aspect"] == "P"]
    if "qualifier" in hpo_df.columns:
        hpo_df = hpo_df[hpo_df["qualifier"].isna() | (hpo_df["qualifier"].str.upper() != "NOT")]

    # ← FIX: Specify UTF-8 encoding for JSON file
    with open(MONDO_FILE, encoding='utf-8') as f:
        mondo_data = json.load(f)

    mondo_name_map = {}
    mondo_desc_map = {}
    id_to_mondo    = {}

    for node in mondo_data["graphs"][0]["nodes"]:  # Fixed: [0] instead of [1]
        raw_id = node.get("id", "")
        if "MONDO_" not in raw_id:
            continue
        mondo_id = "MONDO:" + raw_id.split("MONDO_")[1]  # Fixed: [1] instead of [2]
        mondo_name_map[mondo_id] = node.get("lbl", "")
        desc = ""
        if "meta" in node and "definition" in node["meta"]:
            desc = node["meta"]["definition"].get("val", "")
        mondo_desc_map[mondo_id] = desc
        if "meta" in node and "xrefs" in node["meta"]:
            for x in node["meta"]["xrefs"]:
                x_val = x.get("val", "") if isinstance(x, dict) else x
                if isinstance(x_val, str) and x_val.startswith(("OMIM:", "ORPHA:")):
                    id_to_mondo[x_val] = mondo_id

    gene_df.columns          = gene_df.columns.str.strip().str.lower()
    questionnaire_df.columns = questionnaire_df.columns.str.strip().str.lower()

    def normalize_hpo(hpo):
        if pd.isna(hpo):
            return None
        hpo = str(hpo).strip()
        if not hpo.startswith("HP:"):
            return hpo
        digits = hpo.replace("HP:", "")
        return f"HP:{digits.zfill(7)}"

    gene_df["hpo_id"] = gene_df["hpo_id"].apply(normalize_hpo)
    hpo_df["hpo_id"]  = hpo_df["hpo_id"].apply(normalize_hpo)

    def norm_disease_id(d):
        if pd.isna(d):
            return None
        d = str(d).strip()
        if ":" in d:
            return d
        return f"OMIM:{d}"

    gene_df["disease_id"] = gene_df["disease_id"].apply(norm_disease_id)
    gene_df["mondo_id"] = gene_df["disease_id"].map(id_to_mondo)
    hpo_df["mondo_id"]  = hpo_df["disease_id"].map(id_to_mondo)

    hpo_name_map = {}
    if "disease_name" in hpo_df.columns:
        hpo_name_map = dict(zip(hpo_df["disease_id"], hpo_df["disease_name"]))

    return gene_df, questionnaire_df, hpo_df, mondo_name_map, mondo_desc_map, hpo_name_map, id_to_mondo


# Load data silently - NO SPINNER
gene_df, questionnaire_df, hpo_df, mondo_name_map, mondo_desc_map, hpo_name_map, id_to_mondo = load_data()

# ==========================================================
# HPO ONTOLOGY – synonyms, definitions, DAG hierarchy
# Loaded once from hp.json (JAX release) placed next to app,
# OR fetched from the official GitHub release as a fallback.
# ==========================================================
HPO_JSON_FILE = os.path.join(BASE_DIR, "hp.json")

@st.cache_data(show_spinner=False)
def load_hpo_ontology():
    """
    Returns:
        hpo_meta
 : dict  HP:xxxxxxx -> {name, definition, synonyms: [...], parents: [...]}
        hpo_children : dict  HP:xxxxxxx -> [child_HP_ids]
    """
    raw = None

    # 1. Try local file first - UTF-8 encoding
    if os.path.exists(HPO_JSON_FILE):
        try:
            with open(HPO_JSON_FILE, encoding="utf-8") as fh:  # ← UTF-8 encoding
                raw = json.load(fh)
        except Exception:
            raw = None

    # 2. Fallback: fetch from GitHub (obophenotype/human-phenotype-ontology)
    if raw is None:
        try:
            url = "https://github.com/obophenotype/human-phenotype-ontology/releases/latest/download/hp.json"
            req = urllib.request.Request(url, headers={"User-Agent": "NeoScreen/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = json.loads(resp.read().decode('utf-8'))  # ← UTF-8 decode
        except Exception:
            return {}, {}

    hpo_meta     = {}   # HP:id -> {name, definition, synonyms, parents}
    hpo_children = {}   # HP:id -> [child ids]

    graph = raw.get("graphs", [{}])[0]  # Fixed: [0] instead of [1]
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    def _uri_to_hp(uri):
        """Convert OBO URI  http://purl.obolibrary.org/obo/HP_0001234  ->  HP:0001234"""
        if not isinstance(uri, str):
            return None
        if uri.startswith("http") and "HP_" in uri:
            return "HP:" + uri.split("HP_")[1]  # Fixed: [1] instead of [2]
        if uri.startswith("HP:"):
            return uri
        return None

    for node in nodes:
        hp_id = _uri_to_hp(node.get("id", ""))
        if hp_id is None:
            continue
        lbl  = node.get("lbl", "")
        meta = node.get("meta", {})

        # Definition
        defn = ""
        if "definition" in meta:
            defn = meta["definition"].get("val", "")

        # Synonyms – keep exact + related, skip ABBREVIATION scope
        syns = []
        for s in meta.get("synonyms", []):
            val   = s.get("val", "").strip()
            scope = s.get("pred", "").lower()   # hasExactSynonym / hasBroadSynonym …
            typ   = (s.get("synonymType") or "").upper()
            if val and typ != "ABBREVIATION" and scope in (
                "hasexactsynonym", "hasrelatedsynonym", "hasnarrowsynonym", "hasbroadsynonym"
            ):
                syns.append(val)

        hpo_meta[hp_id] = {
            "name":       lbl,
            "definition": defn,
            "synonyms":   syns,
            "parents":    [],   # filled below
        }

    # Build parent/child links from edges (pred = is_a)
    for edge in edges:
        if edge.get("pred") != "is_a":
            continue
        child_id  = _uri_to_hp(edge.get("sub"))
        parent_id = _uri_to_hp(edge.get("obj"))
        if child_id and parent_id:
            if child_id in hpo_meta:
                hpo_meta[child_id]["parents"].append(parent_id)
            hpo_children.setdefault(parent_id, [])
            hpo_children[parent_id].append(child_id)

    return hpo_meta, hpo_children


def get_ancestors_chain(hp_id, hpo_meta, max_depth=8):
    """
    Walk is_a parents up to root. Returns ordered list from root → hp_id.
    """
    chain = []
    visited = set()
    current = hp_id
    while current and current not in visited:
        visited.add(current)
        chain.append(current)
        parents = hpo_meta.get(current, {}).get("parents", [])
        if not parents:
            break
        current = parents[0]   # Fixed: [0] instead of [1]
        if len(chain) >= max_depth:
            break
    chain.reverse()
    return chain


# Lazy load HPO ontology (only when needed)
hpo_meta, hpo_children = {}, {}

def get_hpo_ontology():
    """Load HPO ontology on-demand"""
    global hpo_meta, hpo_children
    if not hpo_meta:
        hpo_meta, hpo_children = load_hpo_ontology()
    return hpo_meta, hpo_children

# ==========================================================
# PATTERN BUILDER
# ==========================================================
def parse_hpo_terms_from_df(df):
    hpo_terms = {}
    for _, row in df[["hpo_id", "hpo_name"]].drop_duplicates().iterrows():
        hpo_id   = str(row["hpo_id"]).strip()
        hpo_name = str(row["hpo_name"]).strip()
        if hpo_id.startswith("HP:"):
            hpo_terms.setdefault(hpo_id, set()).add(hpo_name)
    return hpo_terms


def build_patterns(hpo_terms):
    seen, patterns = set(), []
    pattern_limit = 1500  # ← Limit patterns for faster loading
    
    for hpo_id, labels in hpo_terms.items():
        if len(patterns) >= pattern_limit:
            break
            
        for label_text in labels:
            text   = label_text.lower().strip()
            tokens = re.split(r"[\s\-/]+", text)
            tokens = [t.strip("().,;") for t in tokens
                      if t and t not in STOPWORDS and len(t) > 1]
            if not tokens:
                continue
            if len(tokens) == 1 and tokens[0] in GENERIC_SINGLES:  # Fixed: [0] instead of [1]
                continue
            if len(tokens) > 6:
                continue
            key = " ".join(tokens)
            if key in seen:
                continue
            seen.add(key)
            patterns.append({
                "label":   "PHENOTYPE",
                "pattern": [{"LOWER": t} for t in tokens],
                "id":      hpo_id
            })
    return patterns

# ==========================================================
# NLP MODEL - SILENT LOADING
# ==========================================================
@st.cache_resource(show_spinner=False)
def load_nlp(_gene_df):
    try:
        nlp = spacy.load("en_core_sci_md")
    except OSError:
        nlp = spacy.load("en_core_web_sm")

    nlp.add_pipe("sentencizer", before="ner")

    hpo_terms = parse_hpo_terms_from_df(_gene_df)
    patterns  = build_patterns(hpo_terms)
    
    # Add or get entity ruler and add patterns
    if "entity_ruler" not in nlp.pipe_names:
        nlp.add_pipe("entity_ruler", before="ner", config={"overwrite_ents": True})
    
    # get entity_ruler and treat as Any to satisfy type checkers
    entity_ruler: Any = nlp.get_pipe("entity_ruler")
    try:
        entity_ruler.add_patterns(patterns)
    except (AttributeError, TypeError):
        # Fallback if add_patterns is not available
        pass

    ts = termset("en_clinical")
    neg_patterns = ts.get_patterns()
    neg_patterns["termination"].extend(["and", ","])
    nlp.add_pipe("negex", last=True,
                 config={"neg_termset": neg_patterns})
    return nlp


nlp = load_nlp(gene_df)

# ==========================================================
# HELPERS
# ==========================================================
def get_disease_name(mondo_id, disease_id):
    try:
        if mondo_id and pd.notna(mondo_id) and str(mondo_id) not in ("nan","None","") and mondo_id in mondo_name_map:
            return mondo_name_map[mondo_id]
        if disease_id and pd.notna(disease_id) and str(disease_id) not in ("nan","None","") and disease_id in hpo_name_map:
            return hpo_name_map[disease_id]
        return str(disease_id) if disease_id else "Unknown"
    except Exception:
        return str(disease_id) if disease_id else "Unknown"


def get_disease_desc(mondo_id):
    try:
        if mondo_id and pd.notna(mondo_id) and str(mondo_id) not in ("nan","None","") and mondo_id in mondo_desc_map:
            return mondo_desc_map[mondo_id]
    except Exception:
        pass
    return ""


def normalize_hpo(hpo):
    if pd.isna(hpo):
        return None
    hpo = str(hpo).strip()
    if not hpo.startswith("HP:"):
        return hpo
    return f"HP:{hpo.replace('HP:', '').zfill(7)}"

# ==========================================================
# NLP EXTRACTION
# ==========================================================
def extract_hpo_from_text(text):
    doc           = nlp(text)
    matched_hpos  = set()
    debug_matches = []
    for ent in doc.ents:
        if ent.label_ != "PHENOTYPE" or ent._.negex:
            continue
        hpo_id = ent.ent_id_
        if hpo_id:
            matched_hpos.add(hpo_id)
            debug_matches.append({
                "extracted_text": ent.text,
                "hpo_id":         hpo_id,
                "negated":        False,
            })
    return matched_hpos, debug_matches

# ==========================================================
# SCORING FUNCTIONS
# ==========================================================
def build_disease_to_hpo(hpo_df):
    d2h = defaultdict(set)
    for _, row in hpo_df[["disease_id", "hpo_id"]].dropna().iterrows():
        d2h[row["disease_id"]].add(row["hpo_id"])
    return d2h


def compute_ic(disease_to_hpo):
    hpo_to_diseases = defaultdict(set)
    for disease, hpos in disease_to_hpo.items():
        for h in hpos:
            hpo_to_diseases[h].add(disease)
    total = len(disease_to_hpo) or 1
    return {hpo: -math.log(len(diseases) / total)
            for hpo, diseases in hpo_to_diseases.items()}


def get_core_hpos(disease_to_hpo, ic, top_k=5):
    return {
        disease: set(sorted(hpos, key=lambda h: ic.get(h, 0), reverse=True)[:top_k])
        for disease, hpos in disease_to_hpo.items()
    }


def build_pair_ic(disease_to_hpo):
    pair_counts = defaultdict(set)
    for disease, hpos in disease_to_hpo.items():
        for pair in combinations(sorted(hpos),
 2):
            pair_counts[pair].add(disease)
    total = len(disease_to_hpo) or 1
    return {pair: -math.log(len(d) / total) for pair, d in pair_counts.items()}


# ==========================================================
# LIVE CLINICAL DATA FETCHERS  (NCBI E-utilities · free, no key)
# ==========================================================
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def _ncbi_get(url, timeout=12):
    """GET url → parsed JSON, or {} on error."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode('utf-8'))  # ← UTF-8 decode
    except Exception:
        return {}


def _ncbi_xml(url, timeout=12):
    """GET url → raw text (XML/HTML), or '' on error."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.read().decode('utf-8', errors="replace")  # ← UTF-8 decode
    except Exception:
        return ""


def fetch_gtr_tests(disease_name: str, omim_id: str = "") -> list[dict]:
    """
    Search NCBI GTR for genetic tests matching this disease.
    Returns list of dicts: {lab, test_name, method, conditions, gtr_id}
    """
    disease_name = str(disease_name) if disease_name and str(disease_name) not in ("nan","None") else "unknown"
    omim_id = str(omim_id) if omim_id and str(omim_id) not in ("nan","None") else ""
    query = disease_name
    if omim_id:
        query = f"{disease_name} OR {omim_id}"
    q = urllib.parse.quote(query)

    # Step 1: esearch to get test IDs
    search_url = f"{EUTILS}/esearch.fcgi?db=gtr&term={q}&retmax=10&retmode=json"
    search = _ncbi_get(search_url)
    ids = search.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []

    # Step 2: esummary to get test details
    ids_str = ",".join(ids[:8])
    summ_url = f"{EUTILS}/esummary.fcgi?db=gtr&id={ids_str}&retmode=json"
    summ = _ncbi_get(summ_url)
    result = summ.get("result", {})
    uids = result.get("uids", [])

    tests = []
    for uid in uids:
        doc = result.get(uid, {})
        test_name = doc.get("test_name") or doc.get("name") or doc.get("title", "")
        lab       = doc.get("laboratory_name") or doc.get("lab_name", "")
        methods   = doc.get("methodcategory") or doc.get("method_category") or ""
        if isinstance(methods, list):
            methods = ", ".join(methods)
        conditions = doc.get("condition_name") or doc.get("condition", "")
        if isinstance(conditions, list):
            conditions = ", ".join(c if isinstance(c, str) else c.get("name", "") for c in conditions)
        gtr_id = doc.get("uid") or uid
        if test_name:
            tests.append({"GTR ID":    f"GTR{gtr_id}",
                "Test Name": test_name,
                "Lab":       lab or "—",
                "Method":    methods or "—",
                "Condition": conditions or disease_name,
            })
    return tests


def fetch_medgen_synopsis(disease_name: str, omim_id: str = "") -> str:
    """
    Fetch MedGen clinical synopsis for the disease.
    Returns a summary string.
    """
    disease_name = str(disease_name) if disease_name and str(disease_name) not in ("nan","None") else "unknown"
    omim_id = str(omim_id) if omim_id and str(omim_id) not in ("nan","None") else ""
    query = omim_id if isinstance(omim_id, str) and omim_id.startswith("OMIM:") else disease_name
    q = urllib.parse.quote(str(query).replace("OMIM:", ""))

    # esearch in medgen
    search_url = f"{EUTILS}/esearch.fcgi?db=medgen&term={q}&retmax=1&retmode=json"
    search = _ncbi_get(search_url)
    ids = search.get("esearchresult", {}).get("idlist", [])
    if not ids:
        # fallback: search by name
        q2 = urllib.parse.quote(disease_name)
        search2 = _ncbi_get(f"{EUTILS}/esearch.fcgi?db=medgen&term={q2}&retmax=1&retmode=json")
        ids = search2.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return ""

    summ_url = f"{EUTILS}/esummary.fcgi?db=medgen&id={ids[0]}&retmode=json"  # Fixed: [0] instead of [1]
    summ = _ncbi_get(summ_url)
    result = summ.get("result", {})
    uid = result.get("uids", [None])[0]  # Fixed: [0] instead of [1]
    if not uid:
        return ""
    doc = result.get(uid, {})
    # MedGen summary has conceptmeta, definition, etc.
    definition = doc.get("definition") or ""
    title      = doc.get("title") or doc.get("conceptmeta", {}).get("title", "")
    if definition:
        return f"**{title}**\n\n{definition}"
    return title


def fetch_genereview_summary(disease_name: str) -> dict:
    """
    Search NCBI Bookshelf for the GeneReview article on this disease.
    Returns {title, bookid, url, abstract_snippet}
    """
    disease_name = str(disease_name) if disease_name and str(disease_name) not in ("nan","None") else "unknown"
    q = urllib.parse.quote(f"{disease_name} GeneReview")
    search_url = f"{EUTILS}/esearch.fcgi?db=books&term={q}&retmax=3&retmode=json"
    search = _ncbi_get(search_url)
    ids = search.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return {}

    summ_url = f"{EUTILS}/esummary.fcgi?db=books&id={ids[0]}&retmode=json"  # Fixed: [0] instead of [1]
    summ = _ncbi_get(summ_url)
    result = summ.get("result", {})
    uid = result.get("uids", [None])[0]  # Fixed: [0] instead of [1]
    if not uid:
        return {}
    doc = result.get(uid, {})
    title   = doc.get("title", "")
    bookid  = doc.get("book") or doc.get("bookid") or ""
    # Build NCBI Bookshelf URL
    url = f"https://www.ncbi.nlm.nih.gov/books/{bookid}/" if bookid else \
          f"https://www.ncbi.nlm.nih.gov/books/?term={urllib.parse.quote(disease_name)}"
    # Try to get abstract/snippet from efetch
    snippet = ""
    if uid:
        fetch_url = f"{EUTILS}/efetch.fcgi?db=books&id={uid}&rettype=abstract&retmode=text"
        raw = _ncbi_xml(fetch_url)
        if raw:
            # Take first 600 chars of meaningful text
            clean = re.sub(r'\s+', ' ', raw).strip()
            snippet = clean[:600] + ("…" if len(clean) > 600 else "")
    return {"title": title, "bookid": bookid, "url": url, "snippet": snippet}


def fetch_clinvar_variants(disease_name: str, omim_id: str = "") -> list[dict]:
    """
    Fetch top pathogenic/likely-pathogenic ClinVar variants for this disease.
    Returns list of {gene, variant, significance, condition, clin
var_id}
    """
    disease_name = str(disease_name) if disease_name and str(disease_name) not in ("nan","None") else "unknown"
    omim_id = str(omim_id) if omim_id and str(omim_id) not in ("nan","None") else ""
    base_q = omim_id.replace("OMIM:", "") if omim_id else disease_name
    q = urllib.parse.quote(f"{base_q}[dis] AND (pathogenic[clnsig] OR likely pathogenic[clnsig])")
    search_url = f"{EUTILS}/esearch.fcgi?db=clinvar&term={q}&retmax=6&retmode=json"
    search = _ncbi_get(search_url)
    ids = search.get("esearchresult", {}).get("idlist", [])
    if not ids:
        # fallback
        q2 = urllib.parse.quote(f"{disease_name} pathogenic")
        search2 = _ncbi_get(f"{EUTILS}/esearch.fcgi?db=clinvar&term={q2}&retmax=6&retmode=json")
        ids = search2.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []

    ids_str = ",".join(ids[:6])
    summ_url = f"{EUTILS}/esummary.fcgi?db=clinvar&id={ids_str}&retmode=json"
    summ = _ncbi_get(summ_url)
    result = summ.get("result", {})
    uids = result.get("uids", [])

    variants = []
    for uid in uids:
        doc = result.get(uid, {})
        title      = doc.get("title", "")
        genes      = doc.get("gene_sort", "") or ""
        sig_info   = doc.get("germline_classification") or {}
        if isinstance(sig_info, dict):
            sig = sig_info.get("description", doc.get("clinical_significance", {}).get("description", "—"))
        else:
            sig = str(sig_info)
        condition  = doc.get("trait_set", [{}])[0].get("trait_name", disease_name) \
                     if doc.get("trait_set") else disease_name  # Fixed: [0] instead of [1]
        cv_id = doc.get("accession") or f"VCV{uid}"
        if title:
            variants.append({
                "ClinVar ID": cv_id,
                "Variant":    title[:80],
                "Gene":       genes or "—",
                "Significance": sig,
                "Condition":  condition[:60] if isinstance(condition, str) else disease_name,
            })
    return variants


def build_ai_test_summary(
    disease_name: str,
    gtr_tests: list,
    medgen_text: str,
    genereview: dict,
    clinvar_variants: list,
) -> list[dict]:
    """
    Send all live-fetched raw data to Claude API.
    Claude formats it into a clean, prioritized test recommendation table.
    """

    gtr_str = json.dumps(gtr_tests[:6], indent=2) if gtr_tests else "No GTR tests found."
    mg_str  = medgen_text[:800] if medgen_text else "Not available."
    gr_str  = f"Title: {genereview.get('title','')}\nSnippet: {genereview.get('snippet','')}" \
              if genereview else "Not found."
    cv_str  = json.dumps(clinvar_variants[:5], indent=2) if clinvar_variants else "No ClinVar variants found."

    prompt = f"""You are a clinical genetics expert analyzing LIVE DATA fetched from NCBI databases for the diagnosis: "{disease_name}".

Here is the real data retrieved:

=== NCBI GTR (Genetic Testing Registry) – Real lab tests ===
{gtr_str}

=== MedGen Clinical Synopsis ===
{mg_str}

=== G
eneReviews (NCBI Bookshelf) ===
{gr_str}

=== ClinVar – Pathogenic Variants ===
{cv_str}

Using this real clinical data, produce a prioritized list of recommended confirmatory tests for {disease_name}.
Incorporate the GTR test names/methods directly where available.
Return ONLY a valid JSON array (no markdown, no explanation) with objects containing:
- "Test": specific test name (use real GTR names where available)
- "Method": technical method
- "Purpose": what it detects or confirms
- "Sensitivity": if known from data, else "See GeneReviews"
- "Priority": "First-line", "Second-line", or "Ancillary"
- "Source": "NCBI GTR", "GeneReviews", "MedGen", "ClinVar", or combination

Return 5-9 tests. Prioritize real GTR data. Do not invent tests not supported by the data."""

    try:
        req_body = json.dumps({
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 1200,
            "messages": [{"role": "user", "content": prompt}]
        }).encode('utf-8')  # ← UTF-8 encode
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=req_body,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode('utf-8'))  # ← UTF-8 decode
        text = "".join(
            b.get("text", "") for b in data.get("content", [])
            if b.get("type") == "text"
        ).strip()
        text = re.sub(r"^```[a-z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
        return json.loads(text)
    except Exception as e:
        return []

# ==========================================================
# INTERACTIVE VISUALIZATION HELPERS
# ==========================================================

def build_diagnostic_timeline(
    selected_hpos,
    disease_to_hpo,
    ic
):

    timeline_rows = []

    cumulative = []

    for idx, hpo in enumerate(selected_hpos):

        cumulative.append(hpo)

        results = []

        for disease, disease_hpos in disease_to_hpo.items():

            overlap = set(cumulative) & disease_hpos

            if not overlap:
                continue

            score = sum(
                ic.get(h, 0)
                for h in overlap
            )

            results.append({
                "disease": disease,
                "score": score
            })

        ranked = sorted(
            results,
            key=lambda x: x["score"],
            reverse=True
        )[:5]

        for r in ranked:

            timeline_rows.append({"step": idx + 1,
                "added_hpo": hpo,
                "disease": r["disease"],
                "score": round(r["score"], 2)
            })

    return pd.DataFrame(timeline_rows)


def suggest_missing_phenotypes(
    patient_hpos,
    disease_to_hpo,
    gene_df
):

    matched_diseases = []

    for disease, hpos in disease_to_hpo.items():

        overlap = len(
            set(patient_hpos) & hpos
        )

        if overlap >= 2:
            matched_diseases.append(disease)

    counter = Counter()

    for disease in matched_diseases:

        for hpo in disease_to_hpo[disease]:

            if hpo not in patient_hpos:
                counter[hpo] += 1

    suggestions = []

    for hpo, freq in counter.most_common(10):

        hpo_name = hpo

        try:
            hpo_name = gene_df[
                gene_df["hpo_id"] == hpo
            ]["hpo_name"].iloc[0]  # Fixed: [0] instead of [1]
        except:
            pass

        suggestions.append({
            "hpo_id": hpo,
            "hpo_name": hpo_name,
            "frequency": freq
        })

    return suggestions


def build_network_graph(
    top_row,
    patient_hpos,
    ic,
    gene_df,
    result_df=None
):
    import plotly.graph_objects as _go
    import math as _math

    # ── Build a Plotly force-layout network ────────────────────────────────
    # Collect top disorders
    top_diseases = []
    top_diseases.append({
        "id":    str(top_row["disease_id"]),
        "name":  str(top_row["final_name"]),
        "score": float(top_row["score"]),
        "rank":  1,
        "genes": top_row["gene_symbol"] if isinstance(top_row.get("gene_symbol"), list) else [],
    })
    if result_df is not None and len(result_df) > 1:
        for rank_i, (_, r) in enumerate(result_df.iloc[1:5].iterrows(), start=2):
            top_diseases.append({
                "id":    str(r["disease_id"]),
                "name":  str(r["final_name"]),
                "score": float(r["score"]),
                "rank":  rank_i,
                "genes": r["gene_symbol"] if isinstance(r.get("gene_symbol"), list) else [],
            })

    # HPO label lookup
    hpo_label_map = {}
    for hpo in patient_hpos:
        try:
            hpo_label_map[hpo] = gene_df[gene_df["hpo_id"] == hpo]["hpo_name"].iloc[0]  # Fixed: [0] instead of [1]
        except Exception:
            hpo_label_map[hpo] = hpo

    # Disease-to-HPO lookup
    disease_to_hpo_local = build_disease_to_hpo(hpo_df)

    # ── Position nodes in concentric rings ─────────────────────────────────
    node_x, node_y, node_text, node_color, node_size, node_hover, node_symbol = (
        [], [], [], [], [], [], []
    )
    edge_x, edge_y = [], []

    # Disease colours by rank
    disease_colors = ["#F59E0B", "#EC4899", "#8B5CF6", "#EF4444", "#10B981"]

    # HPO → angular position
    n_hpos = len(patient_hpos)
    hpo_positions = {}
    for i, hpo in enumerate(sorted(patient_hpos)):
        angle = (2 * _math.pi * i) / max(n_hpos, 1)
        hpo_positions[hpo] = (2.8
 * _math.cos(angle), 2.8 * _math.sin(angle))

    # Disease → position (inner ring)
    n_dis = len(top_diseases)
    disease_positions = {}
    for i, d in enumerate(top_diseases):
        angle = (2 * _math.pi * i) / max(n_dis, 1)
        r = 1.0
        disease_positions[d["id"]] = (r * _math.cos(angle), r * _math.sin(angle))

    # Gene positions (outer ring, offset)
    gene_positions = {}
    all_genes = []
    for d in top_diseases:
        for g in (d["genes"] or [])[:4]:
            if g not in gene_positions:
                all_genes.append((g, d["id"]))
    for gi, (gene, dis_id) in enumerate(all_genes):
        dx, dy = disease_positions[dis_id]
        angle_off = (2 * _math.pi * gi) / max(len(all_genes), 1) + 0.3
        gene_positions[gene] = (
            dx + 1.5 * _math.cos(angle_off),
            dy + 1.5 * _math.sin(angle_off),
        )

    # ── Add HPO nodes ──────────────────────────────────────────────────────
    for hpo, (x, y) in hpo_positions.items():
        lbl = hpo_label_map.get(hpo, hpo)
        short = lbl[:28] + "…" if len(lbl) > 28 else lbl
        node_x.append(x); node_y.append(y)
        node_text.append(short)
        node_color.append("#4f8df5")
        node_size.append(16)
        node_symbol.append("circle")
        ic_val = ic.get(hpo, 0)
        node_hover.append(
            f"<b>🔵 Phenotype</b><br>{lbl}<br>HPO: {hpo}<br>IC weight: {ic_val:.2f}"
        )

    # ── Add Disease nodes ──────────────────────────────────────────────────
    for i, d in enumerate(top_diseases):
        x, y = disease_positions[d["id"]]
        short = d["name"][:30] + "…" if len(d["name"]) > 30 else d["name"]
        node_x.append(x); node_y.append(y)
        node_text.append(f"#{d['rank']} {short}")
        node_color.append(disease_colors[i % len(disease_colors)])
        node_size.append(32 - i * 4)
        node_symbol.append("star" if i == 0 else "diamond")
        n_overlap = len(set(patient_hpos) & disease_to_hpo_local.get(d["id"], set()))
        node_hover.append(
            f"<b>{'🏆' if i==0 else '🔶'} Rank #{d['rank']} Disorder</b><br>"
            f"{d['name']}<br>Score: {d['score']:.2f}<br>"
            f"HPO overlap: {n_overlap} phenotype(s)"
        )

    # ── Add Gene nodes ─────────────────────────────────────────────────────
    for gene, (x, y) in gene_positions.items():
        node_x.append(x); node_y.append(y)
        node_text.append(gene)
        node_color.append("#00B4A0")
        node_size.append(14)
        node_symbol.append("triangle-up")
        node_hover.append(f"<b>🧬 Gene</b><br>{gene}<br>Associated candidate gene")

    # ── Edges: HPO → Disease ───────────────────────────────────────────────
    for d in top_diseases:
        dx, dy = disease_positions[d["id"]]
        d_hpos = disease_to_hpo_local.get(d["id"], set())
        for hpo in patient_hpos:
            if hpo in d_hpos:
                hx, hy = hpo_positions[hpo]
                edge_x += [hx, dx, None]
                edge_y += [hy, dy, None]

    # ── Edges: Gene → Disease ──────────────────────────────────────────────
    for gene, (gx, gy) in gene_positions.items():
        # find which disease this gene belongs to
        for d in top_diseases:
            if gene in (d["genes"] or []):
                dx, dy = disease_positions[d["id"]]
                edge_x += [gx, dx, None]
                edge_y += [gy, dy, None]
                break

    fig = _go.Figure()
    fig.add_trace(_go.Scatter(
        x=edge_x, y=edge_y,
        mode="lines",
        line=dict(width=0.8, color="rgba(180,200,220,0.35)"),
        hoverinfo="none",
        showlegend=False,
    ))
    fig.add_trace(_go.Scatter(
        x=node_x, y=node_y,
        mode="markers+text",
        text=node_text,
        textposition="top center",
        textfont=dict(size=9, color="#334155"),
        marker=dict(
            size=node_size,
            color=node_color,
            symbol=node_symbol,
            line=dict(width=1.5, color="white"),
        ),
        hovertemplate="%{customdata}<extra></extra>",
        customdata=node_hover,
        showlegend=False,
    ))

    # Legend
    for label, color, sym in [
        ("Phenotype (HPO)", "#4f8df5", "circle"),
        ("Disorder", "#F59E0B", "diamond"),
        ("Gene", "#00B4A0", "triangle-up"),
    ]:
        fig.add_trace(_go.Scatter(
            x=[None], y=[None],
            mode="markers",
            marker=dict(size=12, color=color, symbol=sym),
            name=label,
            showlegend=True,
        ))

    fig.update_layout(
        height=680,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248,250,252,1)",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="left", x=0,
            font=dict(size=11),
        ),
        margin=dict(l=20, r=20, t=40, b=20),
        hovermode="closest",
    )
    st.plotly_chart(fig, width='stretch')

    return  # skip old agraph code below

# ==========================================================
# ==========================================================
# CLINICAL INTERPRETATION DASHBOARD
# ==========================================================

def render_clinical_dashboard(top_row, patient_hpos, result_df=None):

    def _safe(key, default=""):
        try:
            v = top_row[key]
            return default if (
                v is None or
                (isinstance(v, float) and math.isnan(v))
            ) else v
        except Exception:
            return default

    disease_to_hpo = build_disease_to_hpo(hpo_df)
    ic             = compute_ic(disease_to_hpo)

    st.markdown(
        '<hr class="nbs-hr">',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="step-label">
        <div class="step-label-dot"></div>
        Clinical Interpretation Dashboard
    </div>
    """, unsafe_allow_html=True)

    confidence = min(
        round(float(top_row["score"]) * 3.5, 1),
        99.0
    ) if pd.notna(top_row["score"]) else 0.0

    import html as _html_escape
    _dx_name_escaped = _html_escape.escape(str(_safe('final_name','Unknown Disease')))

    tabs = st.tabs([
        "Overview",
        "Interactive Network",
        "Phenotype Explorer",
        "Patient Summary",
        "Resources"
    ])

    (
        tab1,
        tab2,
        tab4,
        tab6,
        tab7
    ) = tabs

    # ======================================================
    # OVERVIEW
    # ======================================================

    with tab1:

        # ── Dashboard explanation banner ───────────────────────────────────
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#EFF6FF,#F0FDF4);border:1px solid #C7D2FE;
                    border-radius:10px;padding:16px 20px;margin-bottom:18px;">
            <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;
                        letter-spacing:0.08em;color:#6366F1;margin-bottom:6px">📊 About This View</div>
            <div style="font-size:0.84rem;color:#374151;line-height:1.6;">
                The <b>Overview</b> tab shows two key panels for the top-ranked disorder
                <em>"{_safe('final_name','')}"</em>:
                on the left, every phenotype the patient shares with this disorder;
                on the right, a <b>multi-axis radar chart</b> that breaks down the scoring
                evidence into four dimensions so you can see which signal drove the ranking.
            </div>
        </div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns([1,1])

        with c1:

            st.markdown(
                "### Matched Phenotypes"
            )
            st.caption("HPO terms present in both the patient and this disorder's known phenotype profile.")

            _cols = ["hpo_id"]

            if "hpo_name" in gene_df.columns:
                _cols.append("hpo_name")

            phenotype_df = gene_df[
                gene_df["hpo_id"].isin(patient_hpos)
            ][_cols].drop_duplicates()

            st.dataframe(
                phenotype_df,
                hide_index=True,
                width='stretch',
                height=400
            )

        with c2:

            st.markdown(
                "### Explainability Scores"
            )
            st.caption(
                "Four complementary signals combined into the composite ranking score."
            )

            phenotype_score = round(
                float(top_row["ic_score"]),
                2
            ) if pd.notna(top_row["ic_score"]) else 0

            overlap_score = round(
                float(top_row["hpo_overlap"]),
                2
            ) if pd.notna(top_row["hpo_overlap"]) else 0

            pair_score = round(
                float(top_row["pair_score"]),
                2
            ) if pd.notna(top_row["pair_score"]) else 0

            st.metric(
                "Phenotype Similarity (IC Score)",
                phenotype_score,
                help="Information-Content weighted score. Higher = rarer, more specific phenotypes matched."
            )

            st.metric(
                "HPO Overlap",
                overlap_score,
                help="Raw count of HPO terms shared between patient and this disorder."
            )

            st.metric(
                "Pairwise IC Score",
                pair_score,
                help="Co-occurrence bonus: phenotype pairs that rarely appear together but co-occur here."
            )

            st.metric(
                "Estimated Confidence",
                f"{confidence}%",
                help="Derived from composite score; NOT a diagnostic probability. Use as a relative ranking signal only."
            )

            st.progress(
                min(confidence / 100, 1.0)
            )

            categories = [
                "IC Score",
                "Overlap",
                "Pairwise",
                "Confidence"
            ]

            values = [
                phenotype_score,
                overlap_score,
                pair_score,
                confidence
            ]

            fig = go.Figure()

            fig.add_trace(
                go.Scatterpolar(
                    r=values,
                    theta=categories,
                    fill='toself',
                    name=top_row["final_name"]
                )
            )

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True
                    )
                ),
                showlegend=False,
                height=380
            )

            st.plotly_chart(
                fig,
                width='stretch'
            )

            st.markdown("""
            <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;
                        padding:12px 16px;font-size:0.78rem;color:#475569;line-height:1.6;margin-top:4px;">
            <b>How to read the radar chart:</b> Each axis represents one scoring dimension.
            A larger filled area = stronger overall match. A chart skewed towards
            <em>IC Score</em> means rare, specific phenotypes drove the match; skewed towards
            <em>Overlap</em> means many (but possibly common) features matched.
            </div>
            """, unsafe_allow_html=True)

    # ======================================================
    # NETWORK
    # ======================================================

    with tab2:

        st.markdown(
            "## Gene–Phenotype–Disease Network"
        )

        st.markdown("""
        <div style="background:#F0F9FF;border:1px solid #BAE6FD;border-radius:8px;
                    padding:12px 16px;font-size:0.82rem;color:#075985;margin-bottom:14px;line-height:1.6;">
        <b>How to read this network:</b>
        🔵 <b>Blue circles</b> = patient phenotypes (HPO terms) · 
        🟡 <b>Yellow/coloured stars/diamonds</b> = top-ranked disorders (ranked #1–#4) ·
        🟢 <b>Green triangles</b> = candidate genes.<br>
        Edges connect phenotypes to every disorder that lists them, and genes to their associated disorder.
        Hover over any node for details. Disorders that share many patient phenotypes will have
        denser connections – making the most likely diagnosis visually prominent.
        </div>
        """, unsafe_allow_html=True)

        build_network_graph(
            top_row,
            patient_hpos,
            ic,
            gene_df,
            result_df=result_df,

        )

    # ======================================================
    # PHENOTYPE EXPLORER
    # ======================================================

    with tab4:

        st.markdown("## Phenotype Explorer")
        st.markdown("""
        <div style="font-size:0.82rem;color:#475569;margin-bottom:16px;line-height:1.6;">
        Browse the known phenotypes of the top-ranked disorders and add any you observe in the patient
        directly to the analysis pool. You can also explore <em>missing phenotype suggestions</em> –
        HPO terms commonly seen alongside your current selections that may help refine the diagnosis.
        </div>
        """, unsafe_allow_html=True)

        pe_tab_labels = []
        top_disorders_for_explorer = []
        if result_df is not None and not result_df.empty:
            for _ri, _rrow in result_df.head(4).iterrows():
                pe_tab_labels.append(f"{len(pe_tab_labels)+1} {str(_rrow['final_name'])[:22]}…" if len(str(_rrow['final_name'])) > 22 else f"{len(pe_tab_labels)+1} {_rrow['final_name']}")
                top_disorders_for_explorer.append(_rrow)
        pe_tab_labels.append("💡 Suggestions")
        pe_tabs = st.tabs(pe_tab_labels)

        # ── Top-ranked disorder symptom tabs ──────────────────────────────
        disease_to_hpo_local2 = build_disease_to_hpo(hpo_df)
        for _ti, (_rrow, _pe_tab) in enumerate(zip(top_disorders_for_explorer, pe_tabs[:-1])):
            with _pe_tab:
                _dis_id   = str(_rrow["disease_id"])
                _dis_name = str(_rrow["final_name"])
                _dis_hpos = disease_to_hpo_local2.get(_dis_id, set())

                st.markdown(f"""
                <div style="background:linear-gradient(135deg,#0D2B45,#1A3A55);border-radius:10px;
                            padding:14px 18px;margin-bottom:14px;color:white;">
                  <div style="font-size:0.68rem;font-weight:700;letter-spacing:0.1em;
                              text-transform:uppercase;color:#6EFFF4;margin-bottom:4px;">
                    Rank #{_ti+1} Disorder
                  </div>
                  <div style="font-size:1.1rem;font-weight:600;">{_dis_name}</div>
                  <div style="font-size:0.78rem;color:rgba(255,255,255,0.55);margin-top:2px;">
                    {_dis_id} · Score: {round(float(_rrow['score']),2)}
                  </div>
                </div>
                """, unsafe_allow_html=True)

                if not _dis_hpos:
                    st.info("No HPO phenotypes found for this disorder in the current dataset.")
                else:
                    st.markdown(f"**{len(_dis_hpos)} known phenotype(s)** – check any you observe to add them to the analysis pool:")
                    _hpo_list = sorted(_dis_hpos)
                    _n_cols = 2
                    _col_chunks = [_hpo_list[i:i+_n_cols] for i in range(0, len(_hpo_list), _n_cols)]
                    for _chunk in _col_chunks:
                        _pcols = st.columns(_n_cols)
                        for _ci, _hpo_id in enumerate(_chunk):
                            # HPO display name
                            try:
                                _hpo_display = gene_df[gene_df["hpo_id"] == _hpo_id]["hpo_name"].iloc[0]  # Fixed: [0] instead of [1]
                            except Exception:
                                _hpo_display = _hpo_id
                            _already = _hpo_id in st.session_state.selected_hpo
                            with _pcols[_ci]:
                                _chk_key = f"pe_chk_{_ti}_{_hpo_id}"
                                _checked = st.checkbox(
                                    f"{'✅ ' if _already else ''}{_hpo_display}",
                                    value=_already,
                                    key=_chk_key,
                                )
                                if _checked:
                                    st.session_state.selected_hpo.add(_hpo_id)
                                else:
                                    st.session_state.selected_hpo.discard(_hpo_id)

        # ── Missing phenotype suggestions tab ──────────────────────────────
        with pe_tabs[-1]:
            st.markdown("### Phenotype Suggestions")
            st.markdown("""
            <div style
="font-size:0.8rem;color:#475569;margin-bottom:12px;">
            These are HPO terms <em>not yet in your pool</em> but commonly associated with diseases
            that overlap with your current selection. Adding them may sharpen or shift the ranking.
            </div>
            """, unsafe_allow_html=True)

            suggestions = suggest_missing_phenotypes(
                patient_hpos,
                disease_to_hpo_local2,
                gene_df
            )

            if not suggestions:
                st.info("No additional phenotype suggestions found.")

            for s in suggestions:
                col1, col2 = st.columns([6, 1])
                with col1:
                    st.markdown(f"""
                    <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;
                                padding:12px 16px;margin-bottom:8px;">
                        <div style="font-weight:600;font-size:0.88rem;color:#0D2B45;">
                            {s['hpo_name']}
                        </div>
                        <div style="font-size:0.75rem;color:#6B7A8D;margin-top:3px;">
                            HPO: {s['hpo_id']} · Observed in {s['frequency']} related disease(s)
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    _sugg_key = f"sugg_add_{s['hpo_id']}"
                    if st.button("＋ Add", key=_sugg_key, width='stretch'):
                        st.session_state.selected_hpo.add(s["hpo_id"])
                        st.success(f"Added {s['hpo_name']}")
                        st.rerun()

    # ======================================================
    # PATIENT SUMMARY
    # ======================================================

    with tab6:
        st.info("Patient summary view has been removed. Use the Overview and ranked disorders table above.")

    # ======================================================
    # RESOURCES
    # ======================================================

    with tab7:

        st.markdown("## External ClinicalResources")

        _dn         = str(top_row["final_name"])
        _dn_enc     = urllib.parse.quote(_dn)
        _omim_raw   = str(_safe("disease_id", ""))
        _mondo_raw  = str(_safe("mondo_id", ""))
        _omim_num   = _omim_raw.replace("OMIM:", "").strip()
        _omim_url   = f"https://omim.org/entry/{_omim_num}" if _omim_num.isdigit() else f"https://omim.org/search/?search={_dn_enc}"
        _orpha_url  = f"https://www.orpha.net/en/disease/detail/?name={_dn_enc}"
        _clinvar_url = f"https://www.ncbi.nlm.nih.gov/clinvar/?term={_dn_enc}"
        _gr_url     = f"https://www.ncbi.nlm.nih.gov/books/NBK1116/?term={_dn_enc}"
        _hpo_url    = f"https://hpo.jax.org/app/browse/term/HP:0000001"
        _medgen_url = f"https://www.ncbi.nlm.nih.gov/medgen/?term={_dn_enc}"

        res_tabs = st.tabs([
            "🔬 OMIM", "📚 GeneReviews", "💊 MedGen"
        ])

        # ── OMIM ───────────────────────────────────────────────────────────
        with res_tabs[0]:  # Fixed: [0] instead of [1]
            st.markdown(f"""
            <div style="background:#EFF6FF;border:1px solid #BFDBFE;border-radius:10px;padding:18px 22px;">
              <div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:0.08em;color:#1D4ED8;margin-bottom:6px;">
                OMIM – Online Mendelian Inheritance in Man
              </div>
              <div style="font-size:0.9rem;font-weight:600;color:#1E3A8A;margin-bottom:8px;">
                {_dn}
              </div>
              <div style="font-size:0.82rem;color:#374151;line-height:1.6;margin-bottom:12px;">
                OMIM is the primary reference for Mendelian disorders and their molecular basis.
                It catalogs disease-gene relationships, inheritance patterns, clinical descriptions,
                allelic variants, and references – updated by McKusick-Nathans Institute of Genetic Medicine.
              </div>
              <div style="font-size:0.78rem;color:#6B7280;margin-bottom:10px;">
                Disease ID: <code>{_omim_raw}</code> · MONDO: <code>{_mondo_raw}</code>
              </div>
              <a href="{_omim_url}" target="_blank"
                 style="display:inline-block;background:#1D4ED8;color:white;padding:8px 18px;
                        border-radius:7px;font-weight:600;font-size:0.85rem;text-decoration:none;">
                Open {_dn} in OMIM →
              </a>
            </div>
            """, unsafe_allow_html=True)

        # ── GeneReviews ────────────────────────────────────────────────────
        with res_tabs[1]:  # Fixed: [1] instead of [2]
            st.markdown(f"""
            <div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:10px;padding:18px 22px;">
              <div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;
                
          letter-spacing:0.08em;color:#15803D;margin-bottom:6px;">
                GeneReviews – NCBI Bookshelf
              </div>
              <div style="font-size:0.9rem;font-weight:600;color:#14532D;margin-bottom:8px;">
                {_dn}
              </div>
              <div style="font-size:0.82rem;color:#374151;line-height:1.6;margin-bottom:12px;">
                GeneReviews provides expert-authored, peer-reviewed summaries of inherited conditions,
                covering diagnosis, management, genetic counseling, and surveillance.
                Articles are updated regularly and are the gold standard for clinical genetics practice.
              </div>
              <a href="{_gr_url}" target="_blank"
                 style="display:inline-block;background:#15803D;color:white;padding:8px 18px;
                        border-radius:7px;font-weight:600;font-size:0.85rem;text-decoration:none;">
                Search GeneReviews for {_dn[:30]} →
              </a>
            </div>
            """, unsafe_allow_html=True)
            with st.expander("Live GeneReview lookup"):
                with st.spinner("Searching NCBI Bookshelf…"):
                    gr = fetch_genereview_summary(_dn)
                if gr.get("title"):
                    st.markdown(f"**Found:** [{gr['title']}]({gr['url']})")
                    if gr.get("snippet"):
                        st.markdown(gr["snippet"])
                else:
                    st.info("No GeneReview article found – try the link above.")

        # ── ClinVar, Orphanet, HPO Browser removed ─────────────────────────

        # ── MedGen ─────────────────────────────────────────────────────────
        with res_tabs[2]:
            st.markdown(f"""
            <div style="background:#F0FDF4;border:1px solid #A7F3D0;border-radius:10px;padding:18px 22px;margin-bottom:14px;">
              <div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:0.08em;color:#065F46;margin-bottom:6px;">
                NCBI MedGen – Medical Genetics
              </div>
              <div style="font-size:0.9rem;font-weight:600;color:#064E3B;margin-bottom:8px;">
                {_dn}
              </div>
              <div style="font-size:0.82rem;color:#374151;line-height:1.6;margin-bottom:12px;">
                MedGen integrates information about medical genetics from NCBI resources
                including ClinVar, GTR, PubMed, and others. It provides clinical synopses,
                related genes, related variants, and links to practice guidelines.
              </div>
              <a href="{_medgen_url}" target="_blank"
                 style="display:inline-block;background:#065F46;color:white;padding:8px 18px;
                        border-radius:7px;font-weight:600;font-size:0.85rem;text-decoration:none;">
                Search MedGen for {_dn[:30]} →
              </a>
            </div>
            """, unsafe_allow_html=True)
            with st.expander("Load MedGen clinical synopsis"):
                with st.spinner("Fetching from NCBI MedGen…"):
                    mg = fetch_medgen_synopsis(_dn, _omim_raw)
                if mg:
                    st.markdown(mg)
                else:
                    st.info("No MedGen synopsis retrieved – click the link above.")

# ==========================================================
# SESSION STATE
# ==========================================================
if "selected_hpo" not in st.session_state:
    st.session_state.selected_hpo = set()
# (authenticated, dark_mode, login_user initialized before login gate)

# ==========================================================
# PAGE HEADER
# ==========================================================
# (hero moved to top of page, above patient info)

with st.expander("🔧 Data Diagnostics"):
    st.write(f"gene_df: {len(gene_df)} rows | hpo_df: {len(hpo_df)} rows | MONDO: {len(mondo_name_map)} entries")
    st.write(f"gene_df mondo non-null: {gene_df['mondo_id'].notna().sum()}/{len(gene_df)}")

# ==========================================================
# STEP 1 – CLINICAL QUESTIONNAIRE
# ==========================================================
st.markdown("""
<div class="step-label">
    <div class="step-label-dot"></div>Step 1 – Clinical Questionnaire
</div>
<h2 class="section-hdr">Patient Phenotype Observation</h2>
<p class="section-desc">Check all clinical findings observed in the neonate, organized by body system.</p>
""", unsafe_allow_html=True)

# Build structured questions dict – merge groups with the same name
structured_questions = {}
for _, row in questionnaire_df.iterrows():
    bp  = row["body_part"]
    grp = row["question_group"]
    structured_questions.setdefault(bp, {})
    structured_questions[bp].setdefault(grp, [])
    entry = {"label": row["display_label"], "hpo": normalize_hpo(row["hpo_id"])}
    # deduplicate entries within the same group
    if entry not in structured_questions[bp][grp]:
        structured_questions[bp][grp].append(entry)

# Merge any groups whose names differ only in case/whitespace
for bp in structured_questions:
    merged_groups = {}
    for grp, items in structured_questions[bp].items():
        key = grp.strip().lower()
        if key in merged_groups:
            # merge into the first-seen group
            for item in items:
                if item not in merged_groups[key]["items"]:
                    merged_groups[key]["items"].append(item)
        else:
            merged_groups[key] = {"label": grp, "items": items}
    structured_questions[bp] = {v["label"]: v["items"] for v in merged_groups.values()}

# ==========================================================
# QUESTIONNAIRE – compact icon-grid + inline panel
# ==========================================================
body_parts = list(structured_questions.keys())

# Init selected body-part in session state
if "q_active_bp" not in st.session_state:
    st.session_state.q_active_bp = body_parts[0] if body_parts else None  # Fixed: [0] instead of [1]

# ── Count how many items are checked per body part ────────────────────────
def _bp_checked_count(bp):
    count = 0
    for grp_items in structured_questions.get(bp, {}).values():
        for s in grp_items:
            if st.session_state.get(f"chk_{bp}_{list(structured_questions[bp].keys())[list(structured_questions[bp].values()).index(grp_items)]}_{s['label']}", False):
                count += 1
    return count

# ── CSS for the icon grid ──────────────────────────────────────────────────
st.markdown("""
<style>
.bp-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
    gap: 10px;
    margin-bottom: 20px;
}
.bp-card {
    background: #FFFFFF;
    border: 1.5px solid #DDE3E9;
    border-radius: 12px;
    padding: 14px 10px 12px;
    text-align: center;
    cursor: pointer;
    transition: all 0.18s ease;
    position: relative;
}
.bp-card:hover {
    border-color: #00B4A0;
    box-shadow: 0 4px 16px rgba(0,180,160,0.15);
    transform: translateY(-2px);
}
.bp-card.active {
    background: #E6F7F5;
    border-color: #00B4A0;
    border-width: 2px;
    box-shadow: 0 4px 20px rgba(0,180,160,0.22);
}
.bp-icon { font-size: 1.7rem; line-height: 1; margin-bottom: 6px; }
.bp-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: #1A2B3C;
    line-height: 1.3;
}
.bp-badge {
    position: absolute;
    top: 6px; right: 8px;
    background: #00B4A0;
    color: white;
    border-radius: 10px;
    font-size: 0.6rem;
    font-weight: 700;
    padding: 1px 6px;
    min-width: 18px;
    text-align: center;
}
.bp-panel {
    background: #FFFFFF;
    border: 1.5px solid #00B4A0;
    border-radius: 12px;
    padding: 22px 26px;
    margin-bottom: 10px;
    box-shadow: 0 4px 20px rgba(0,180,160,0.10);
}
.bp-panel-hdr {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid #EEF2F6;
}
.bp-panel-icon {
    width: 40px; height: 40px;
    border-radius: 10px;
    background: #E6F7F5;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.3rem;
    flex-shrink: 0;
}
.bp-panel-title {
    font-family: 'Fraunces', serif;
    font-size: 1.05rem;
    color: #0D1B2A;
    font-weight: 500
;
}
.bp-panel-sub {
    font-size: 0.75rem;
    color: #6B7A8D;
    margin-top: 1px;
}
</style>
""", unsafe_allow_html=True)

# ── Build badge counts (use session state checkbox keys) ───────────────────
def _count_checked_for_bp(bp):
    n = 0
    for grp, items in structured_questions.get(bp, {}).items():
        for s in items:
            if st.session_state.get(f"chk_{bp}_{grp}_{s['label']}", False):
                n += 1
    return n

# ── Render icon grid via HTML (visual only) + buttons for interactivity ───
# We use st.columns to make clickable buttons styled as icon cards
_N_COLS = 6
_bp_rows = [body_parts[i:i+_N_COLS] for i in range(0, len(body_parts), _N_COLS)]

for _row_bps in _bp_rows:
    _row_cols = st.columns(len(_row_bps))
    for _col, _bp in zip(_row_cols, _row_bps):
        with _col:
            _icon    = BODY_ICONS.get(_bp, "🔬")
            _n_chk   = _count_checked_for_bp(_bp)
            _is_sel  = (st.session_state.q_active_bp == _bp)
            _badge   = f" ✓{_n_chk}" if _n_chk > 0 else ""
            _btn_lbl = f"{_icon}\n**{_bp}**{_badge}"
            # Highlight active with custom CSS trick via markdown border
            if _is_sel:
                st.markdown(
                    f'<div style="border:2px solid #00B4A0;border-radius:12px;'
                    f'background:#E6F7F5;padding:2px;margin-bottom:4px"></div>',
                    unsafe_allow_html=True
                )
            if st.button(
                f"{_icon} {_bp}{_badge}",
                key=f"bp_btn_{_bp}",
                width='stretch',
                type="primary" if _is_sel else "secondary",
            ):
                st.session_state.q_active_bp = _bp
                st.rerun()

# ── Inline panel for active body part ─────────────────────────────────────
_abp = st.session_state.q_active_bp
if _abp and _abp in structured_questions:
    _abp_icon = BODY_ICONS.get(_abp, "🔬")
    _abp_groups = structured_questions[_abp]
    _total_in_bp = sum(len(v) for v in _abp_groups.values())

    st.markdown(
        f'<div class="bp-panel">'
        f'  <div class="bp-panel-hdr">'
        f'    <div class="bp-panel-icon">{_abp_icon}</div>'
        f'    <div>'
        f'      <div class="bp-panel-title">{_abp}</div>'
        f'      <div class="bp-panel-sub">{_total_in_bp} clinical findings · select all that apply</div>'
        f'    </div>'
        f'  </div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # Render all checkboxes flat in a 2-col grid – no group headers
    _all_subs = [_s for _subs in _abp_groups.values() for _s in _subs]
    _gcols = st.columns(2)
    for _gi, _s in enumerate(_all_subs):
        _grp_key = next(k for k, v in _abp_groups.items() if _s in v)
        _ck = f"chk_{_abp}_{_grp_key}_{_s['label']}"
        with _gcols[_gi % 2]:
            _checked = st.checkbox(_s["label"], key=_ck)
        if _checked and _s["hpo"]:
            st.session_state.selected_hpo.add(_s["hpo"])
        elif not _checked and _s["hpo"]:
            st.session_state.selected_hpo.discard(_s["hpo"])

    # Single "None of the above" for the entire body part
    st.markdown(
        "<hr style='border:none;border-top:1px solid #EEF2F6;margin:14px 0 10px'>",
        unsafe_allow_html=True
    )
    st.markdown('<div class="none-check">', unsafe_allow_html=True)
    if st.checkbox("None of the above", key=f"none_{_abp}"):
        for _s in _all_subs:
            if _s["hpo"]:
                st.session_state.selected_hpo.discard(_s["hpo"])
    st.markdown('</div>', unsafe_allow_html=True)

    # Navigation buttons – prev / next body part
    _bp_idx = body_parts.index(_abp)
    _nav_c1, _nav_c2, _nav_c3 = st.columns([1, 4, 1])
    with _nav_c1:
        if _bp_idx > 0:
            if st.button(f"← {body_parts[_bp_idx-1]}", key="bp_nav_prev", width='stretch'):
                st.session_state.q_active_bp = body_parts[_bp_idx-1]
                st.rerun()
    with _nav_c3:
        if _bp_idx < len(body_parts) - 1:
            if st.button(f"{body_parts[_bp_idx+1]} →", key="bp_nav_next", width='stretch'):
                st.session_state.q_active_bp = body_parts[_bp_idx+1]
                st.rerun()

# ==========================================================
# STEP 2 – ADDITIONAL PHENOTYPES
# ==========================================================
st.markdown('<hr class="nbs-hr">', unsafe_allow_html=True)
st.markdown("""
<div class="step-label">
    <div class="step-label-dot"></div>Step 2 – Additional Phenotypes
</div>
<h2 class="section-hdr">HPO Term Search</h2>
<p class="section-desc">Search the Human Phenotype Ontology to add phenotypes not covered by the questionnaire.</p>
""", unsafe_allow_html=True)

# ── Layout: left = search+pool, right = DAG explorer ───────────────────────
_s2_left, _s2_right = st.columns([3, 2], gap="large")

with _s2_left:
    st.markdown('<div class="card card-accent">', unsafe_allow_html=True)
    gene_phenotypes = gene_df[["hpo_name", "hpo_id"]].dropna().drop_duplicates()
    gene_phenotypes["label"] = gene_phenotypes["hpo_name"] + " (" + gene_phenotypes["hpo_id"] + ")"
    extra_selected = st.multiselect(
        "Search and select HPO terms",
        sorted(gene_phenotypes["label"]),
        placeholder="Type to search phenotypes – e.g. 'hypotonia', 'jaundice'...",
        label_visibility="collapsed"
    )

    # Synchronize session state with multiselect
    selected_hpos = set(item.split("(")[-1].replace(")", "").strip() for item in extra_selected)
    st.session_state.selected_hpo = selected_hpos

    # ── Build name lookup from gene_df (always available) ─────────────────
    _hpo_name_lookup = dict(
        zip(gene_df["hpo_id"].dropna(), gene_df["hpo_name"].dropna())
    )

    # ── Enriched phenotypepool cards ──────────────────────────────────────
    if st.session_state.selected_hpo:
        st.markdown("""
        <div style="margin-top:18px;font-size:0.72rem;font-weight:700;text-transform:uppercase;
                    letter-spacing:0.08em;color:#6B7A8D;margin-bottom:10px">
            Active Phenotype Pool
        </div>
        """, unsafe_allow_html=True)

        # CSS injected once for enriched tag cards
        st.markdown("""
        <style>
        .hpo-rich-card {
            background: #E6F7F5;
            border: 1.5px solid #00B4A0;
            border-radius: 10px;
            padding: 10px 14px;
            margin-bottom: 8px;
            position: relative;
        }
        .hpo-rich-id {
            font-size: 0.68rem;
            font-weight: 700;
            color: #008F7E;
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }
        .hpo-rich-name {
            font-size: 0.92rem;
            font-weight: 700;
            color: #0D2B45;
            margin: 2px 0 4px;
            line-height: 1.3;
        }
        .hpo-rich-def {
            font-size: 0.76rem;
            color: #4A5568;
            line-height: 1.5;
            margin-bottom: 6px;
        }
        .hpo-syn-pill {
            display: inline-block;
            background: #FFFFFF;
            border: 1px solid #00B4A0;
            border-radius: 20px;
            padding: 2px 10px;
            font-size: 0.70rem;
            color: #008F7E;
            margin: 2px 3px 2px 0;
            font-weight: 500;
        }
        .hpo-syn-label {
            font-size: 0.68rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #6B7A8D;
            margin-top: 4px;
            margin-bottom: 3px;
        }
        .hpo-depth-badge {
            display: inline-block;
            background: #0D2B45;
            color: #6EFFF4;
            border-radius: 4px;
            font-size: 0.63rem;
            font-weight: 700;
            padding: 1px 7px;
            letter-spacing: 0.05em;
            float: right;
            margin-top: 2px;
        }
        </style>
        """, unsafe_allow_html=True)

        import html as _html_mod
        _hpo_meta_lazy, _hpo_children_lazy = get_hpo_ontology()  # Load only when showing cards
        
        for _hid in sorted(st.session_state.selected_hpo):
            _meta  = _hpo_meta_lazy.get(_hid, {})
            _name  = _html_mod.escape(_meta.get("name") or _hpo_name_lookup.get(_hid, _hid))
            _defn  = _meta.get("definition", "")
            _syns  = _meta.get("synonyms", [])
            _chain = get_ancestors_chain(_hid, _hpo_meta_lazy) if _hpo_meta_lazy else []
            _depth = len(_chain)

            # Escape and cap definition
            _defn_esc   = _html_mod.escape((_defn[:200] + "…") if len(_defn) > 200 else _defn)
            _defn_block = f'<div class="hpo-rich-def">{_defn_esc}</div>' if _defn_esc else ""

            # Synonym pills – fullyescaped, built before injecting into markdown
            _syn_block = ""
            if _syns:
                _pills = "".join(
                    f'<span class="hpo-syn-pill">{_html_mod.escape(s)}</span>'
                    for s in _syns[:4]
                )
                if len(_syns) > 4:
                    _pills += f'<span class="hpo-syn-pill">+{len(_syns)-4} more</span>'
                _syn_block = (
                    '<div class="hpo-syn-label">Also known as</div>'
                    f'<div>{_pills}</div>'
                )

            _depth_badge = f'<span class="hpo-depth-badge">depth {_depth}</span>' if _depth else ""

            _card_html = (
                '<div class="hpo-rich-card">'
                + _depth_badge
                + f'<div class="hpo-rich-id">{_hid}</div>'
                + f'<div class="hpo-rich-name">{_name}</div>'
                + _defn_block
                + _syn_block
                + '</div>'
            )
            st.markdown(_card_html, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)  # /card

# ── RIGHT PANEL – DAG Hierarchy Explorer ───────────────────────────────────
with _s2_right:
    st.markdown("""
    <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;
                letter-spacing:0.08em;color:#6B7A8D;margin-bottom:10px;margin-top:4px">
        🌳 HPO Hierarchy Explorer
    </div>
    """, unsafe_allow_html=True)

    _active_list = sorted(st.session_state.selected_hpo)
    _hpo_name_lk = dict(zip(gene_df["hpo_id"].dropna(), gene_df["hpo_name"].dropna()))

    if not _active_list:
        st.markdown("""
        <div style="background:#F4F7F5;border:1.5px dashed #DDE3E9;border-radius:12px;
                    padding:32px 20px;text-align:center;color:#9AA0AD;font-size:0.85rem">
            Select phenotype terms on the left to explore their position in the HPO ontology tree.
        </div>
        """, unsafe_allow_html=True)
    else:
        # Load ontology on-demand
        _hpo_meta_dag, _hpo_children_dag = get_hpo_ontology()
        
        # Term picker
        _dag_labels = {
            h: (_hpo_meta_dag.get(h, {}).get("name") or _hpo_name_lk.get(h, h))
            for h in _active_list
        }
        _dag_choice = st.selectbox(
            "Choose a term to inspect",
            _active_list,
            format_func=lambda h: f"{_dag_labels.get(h, h)} ({h})",
            key="dag_term_picker"
        )

        if _dag_choice:
            _chain = get_ancestors_chain(_dag_choice, _hpo_meta_dag)
            _ch_meta = _hpo_meta_dag.get(_dag_choice, {})
            _ch_name = _ch_meta.get("name") or _hpo_name_lk.get(_dag_choice, _dag_choice)
            _children_ids = _hpo_children_dag.get(_dag_choice, [])

            # ── Breadcrumb path ────────────────────────────────────────────
            if _chain:
                _bc_parts = []
                for _ci, _cid in enumerate(_chain):
                    _cn = _hpo_meta_dag.get(_cid, {}).get("name") or _hpo_name_lk.get(_cid, _cid)
                    _is_last = (_cid == _dag_choice)
                    _color = "#00B4A0" if _is_last else "#6B7A8D"
                    _weight = "700" if _is_last else "400"
                    _bc_parts.append(
                        f'<span style="color:{_color};font-weight:{_weight};font-size:0.78rem">{_cn}</span>'
                    )
                _bc_html = ' <span style="color:#DDE3E9;font-size:0.9rem">›</span> '.join(_bc_parts)
                st.markdown(f"""
                    <div style="background:#F4F7F5;border:1px solid #DDE3E9;border-radius:8px;
                                padding:12px 14px;line-height:1.9;margin-bottom:12px">
                        {_bc_html}
                    </div>
                    """, unsafe_allow_html=True)

            # ── agraph DAG – show 2 ancestors + selected + immediate children ──
            if _hpo_meta_dag:
                _dag_nodes = []
                _dag_edges = []

                # Show up to 3 ancestors above selected
                _show_ancestors = _chain[max(0, len(_chain)-3):-1]  # last 3 before selected
                _prev_id = None
                for _anc_id in _show_ancestors:
                    _anc_name = _hpo_meta_dag.get(_anc_id, {}).get("name") or _hpo_name_lk.get(_anc_id, _anc_id)
                    _anc_short = (_anc_name[:28] + "…") if len(_anc_name) > 28 else _anc_name
                    _dag_nodes.append(Node(
                        id=_anc_id, label=_anc_short,
                        size=18, color="#DDE3E9",
                        font={"color": "#4A5568", "size": 11},
                        shape="dot",
                        title=f"{_anc_name}\n{_anc_id}"
                    ))
                    if _prev_id:
                        _dag_edges.append(Edge(source=_prev_id, target=_anc_id,
                                               color="#C0CDD8", width=1.5, arrows="to"))
                    _prev_id = _anc_id

                # Selected node (highlighted)
                _ch_name_safe = str(_ch_name) if _ch_name else "Unknown"
                _sel_short = (_ch_name_safe[:28] + "…") if len(_ch_name_safe) > 28 else _ch_name_safe
                _dag_nodes.append(Node(
                    id=_dag_choice, label=_sel_short,
                    size=30, color="#00B4A0",
                    font={"color": "#FFFFFF", "size": 13, "bold": True},
                    shape="dot",
                    title=f"▶ {_ch_name}\n{_dag_choice}"
                ))
                if _prev_id:
                    _dag_edges.append(Edge(source=_prev_id, target=_dag_choice,
                                           color="#00B4A0", width=2.5, arrows="to"))

                # Immediate children (max 6)
                for _kid_id in _children_ids[:6]:
                    _kid_meta = _hpo_meta_dag.get(_kid_id, {})
                    _kid_name = _kid_meta.get("name") or _hpo_name_lk.get(_kid_id, _kid_id)
                    _kid_short = (_kid_name[:24] + "…") if len(_kid_name) > 24 else _kid_name
                    _is_sel = _kid_id in st.session_state.selected_hpo
                    _dag_nodes.append(Node(
                        id=_kid_id, label=_kid_short,
                        size=16 if not _is_sel else 22,
                        color="#4f8df5" if _is_sel else "#E6F7F5",
                        font={"color": "#FFFFFF" if _is_sel else "#2D6A63", "size": 10},
                        shape="dot",
                        title=f"Child: {_kid_name}\n{_kid_id}"
                    ))
                    _dag_edges.append(Edge(source=_dag_choice, target=_kid_id,
                                           color="#A8EDEA", width=1.5, arrows="to",
                                           dashes=True))
                if len(_children_ids) > 6:
                    _more_id = "__more__"
                    _dag_nodes.append(Node(
                        id=_more_id,
                        label=f"+{len(_children_ids)-6} more",
                        size=12, color="#F4F7F5",
                        font={"color": "#9AA0AD", "size": 9},
                        shape="dot", title="More child terms exist"
                    ))
                    _dag_edges.append(Edge(source=_dag_choice, target=_more_id,
                                           color="#DDE3E9", width=1, dashes=True))

                _dag_config = Config(
                    width=800,
                    height=400,
                    directed=True,
                    physics=True,
                    hierarchical=True,
                    nodeHighlightBehavior=True,
                    highlightColor="#00B4A0",
                    collapsible=False,
                )
                _selected_node = agraph(nodes=_dag_nodes, edges=_dag_edges, config=_dag_config)
                
                # Handle graph click – add child terms to pool
                if _selected_node and isinstance(_selected_node, dict) and "id" in _selected_node:
                    _clicked_id = _selected_node["id"]
                    # Only add if it's a child term (not ancestors, not the selected term, not placeholder)
                    if (_clicked_id != _dag_choice and 
                        _clicked_id not in [c["id"] for c in _show_ancestors] and 
                        _clicked_id != "__more__"):
                        if _clicked_id not in st.session_state.selected_hpo:
                            st.session_state.selected_hpo.add(_clicked_id)
                            _cn = _hpo_meta_dag.get(_clicked_id, {}).get("name") or _hpo_name_lk.get(_clicked_id, _clicked_id)
                            st.success(f"✓ Added '{_cn}' to phenotype pool")
                            st.rerun()

                # Legend
                st.markdown("""
                <div style="display:flex;gap:16px;flex-wrap:wrap;margin-top:8px;font-size:0.72rem;color:#6B7A8D">
                    <span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;
                          background:#DDE3E9;margin-right:4px;vertical-align:middle"></span>Ancestor</span>
                    <span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;
                          background:#00B4A0;margin-right:4px;vertical-align:middle"></span>Selected term</span>
                    <span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;
                          background:#E6F7F5;border:1px solid #00B4A0;margin-right:4px;vertical-align:middle"></span>Child terms</span>
                    <span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;
                          background:#4f8df5;margin-right:4px;vertical-align:middle"></span>Also in pool</span>
                </div>
                <div style="font-size:0.7rem;color:#9AA0AD;margin-top:6px;font-style:italic">
                    💡 Click any child term to add it to your phenotype pool
                </div>
                """, unsafe_allow_html=True)
            else:
                # Fallback: text-based tree if hp.json not loaded
                st.markdown("""
                <div style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:8px;padding:12px 14px;
                            font-size:0.78rem;color:#92400E;margin-bottom:10px">
                    ⚠️ Place <code>hp.json</code> (JAX HPO release) alongside the app for the full interactive tree.
                    Showing text breadcrumb only.
                </div>
                """, unsafe_allow_html=True)

            # ── Children list ──────────────────────────────────────────────
            if _children_ids and _hpo_meta_dag:
                _ch_name_safe = str(_ch_name) if _ch_name else "Unknown"
                with st.expander(f"📂 {len(_children_ids)} child terms of  {_ch_name_safe[:35]}"):
                    for _kid in _children_ids[:20]:
                        _kn = _hpo_meta_dag.get(_kid, {}).get("name") or _hpo_name_lk.get(_kid, _kid)
                        _k_in_pool = _kid in st.session_state.selected_hpo
                        _kid_col1, _kid_col2 = st.columns([5, 1])
                        with _kid_col1:
                            _prefix = "🟢 " if _k_in_pool else "◦ "
                            st.markdown(
                                f"<div style='font-size:0.78rem;padding:4px 0;color:#2D6A63'>"
                                f"{_prefix}<code style='font-size:0.68rem;color:#6B7A8D'>{_kid}</code>"
                                f" {_kn}</div>",
                                unsafe_allow_html=True
                            )
                        with _kid_col2:
                            if _k_in_pool:
                                if st.button("✕", key=f"dag_rm_{_kid}", help=f"Remove {_kn} from pool"):
                                    st.session_state.selected_hpo.discard(_kid)
                                    st.rerun()
                            else:
                                if st.button("＋", key=f"dag_add_{_kid}", help=f"Add {_kn} to pool"):
                                    st.session_state.selected_hpo.add(_kid)
                                    st.rerun()
                    if len(_children_ids) > 20:
                        st.caption(f"… and {len(_children_ids)-20} more child terms.")

# ==========================================================
# STEP 3 – REPORT ANALYSIS
# ==========================================================
st.markdown('<hr class="nbs-hr">', unsafe_allow_html=True)
st.markdown("""
<div class="step-label">
    <div class="step-label-dot"></div>Step 3 – Clinical Report Analysis
</div>
<h2 class="section-hdr">NLP Phenotype Extraction</h2>
<p class="section-desc">Upload a clinical report or paste notes. The NLP engine will extract HPO terms automatically.</p>
""", unsafe_allow_html=True)

st.markdown('<div class="card card-accent">', unsafe_allow_html=True)

col_upload, col_paste = st.columns([1, 1], gap="large")

with col_upload:
    st.markdown('<div style="font-size:0.82rem;font-weight:600;color:#6B7A8D;text-transform:uppercase;letter-spacing:0.07em;margin-bottom:10px">Upload Report</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Upload report",
        type=["txt", "pdf", "docx", "png", "jpg", "jpeg"],
        label_visibility="collapsed"
    )

with col_paste:
    st.markdown('<div style="font-size:0.82rem;font-weight:600;color:#6B7A8D;text-transform:uppercase;letter-spacing:0.07em;margin-bottom:10px">Paste Clinical Notes</div>', unsafe_allow_html=True)
    manual_text = st.text_area(
        "Clinical notes",
        placeholder="Paste clinical notes, discharge summary, or physician observations here...",
        height=140,
        label_visibility="collapsed"
    )

report_text = ""
if uploaded_file:
    ext = uploaded_file.name.split(".")[-1].lower()
    file_bytes = uploaded_file.read()
    if ext == "txt":
        report_text = file_bytes.decode("utf-8", errors="replace")
    elif ext == "pdf":
        try:
            import importlib
            PyPDF2 = importlib.import_module("PyPDF2")
            PdfReader = getattr(PyPDF2, "PdfReader", None)
            from io import BytesIO
            if PdfReader:
                reader = PdfReader(BytesIO(file_bytes))
                for p in reader.pages:
                    extract = getattr(p, "extract_text", None)
                    if extract:
                        t = p.extract_text()
                        if t:
                            report_text += t
            if not report_text.strip():
                try:
                    pdf2image = importlib.import_module("pdf2image")
                    convert_from_bytes = getattr(pdf2image, "convert_from_bytes", None)
                    pyt = importlib.import_module("pytesseract")
                    if convert_from_bytes and pyt:
                        for img in convert_from_bytes(file_bytes):
                            report_text += pyt.image_to_string(img)
                except Exception:
                    report_text = "[PDF text extraction requires pytesseract + pdf2image]"
        except Exception:
            report_text = "[PDF support requires PyPDF2]"
    elif ext == "docx":
        try:
            import importlib
            docx_mod = importlib.import_module("docx")
            Document = getattr(docx_mod, "Document", None)
            from io import BytesIO
            if Document:
                report_text = "\n".join(p.text for p in Document(BytesIO(file_bytes)).paragraphs)
        except Exception:
            report_text = "[DOCX support requires python-docx]"
    elif ext in ["png", "jpg", "jpeg"]:
        try:
            import importlib
            pil_mod = importlib.import_module("PIL")
            Image = getattr(pil_mod, "Image", None)
            pyt = importlib.import_module("pytesseract")
            from io import BytesIO
            if Image and pyt:
                report_text = pyt.image_to_string(Image.open(BytesIO(file_bytes)))
        except Exception:
            report_text = "[Image text extraction requires pytesseract]"

    with st.expander(f"📄 Extracted text from {uploaded_file.name}"):
        st.text_area("", report_text, height=200, label_visibility="collapsed")

combined_text = (report_text + "\n" + manual_text).strip()

st.markdown('<br>', unsafe_allow_html=True)
st.markdown('<div class="extract-btn">', unsafe_allow_html=True)
extract_col, _ = st.columns([1, 3])
with extract_col:
    extract_clicked = st.button("⚡ Extract Phenotypes from Text", width='stretch')
st.markdown('</div>', unsafe_allow_html=True)

if extract_clicked:
    if not combined_text:
        st.warning("Please upload a report or paste clinical notes before extracting.")
    else:
        with st.spinner("Running NLP extraction…"):
            st.session_state.selected_hpo = set()
            extracted, debug = extract_hpo_from_text(combined_text)
            st.session_state.selected_hpo.update(extracted)

        col_r1, col_r2 = st.columns([1, 1], gap="large")
        with col_r1:
            st.markdown("**Extracted HPO Terms**")
            extracted_df = gene_df[gene_df["hpo_id"].isin(extracted)][
                ["hpo_id", "hpo_name"]].drop_duplicates()
            if not extracted_df.empty:
                st.dataframe(extracted_df, hide_index=True, width='stretch')
            else:
                st.info("No HPO terms detected in the provided text.")
        with col_r2:
            st.markdown("**NLP Match Debug**")
            if debug:
                st.dataframe(pd.DataFrame(debug), hide_index=True, width='stretch')
            else:
                st.info("No entity matches found.")

st.markdown('</div>', unsafe_allow_html=True)  # /card
# ==========================================================
# STEP 4 – PRIORITIZE GENES
# ==========================================================
st.markdown('<hr class="nbs-hr">', unsafe_allow_html=True)
st.markdown("""
<div class="step-label">
    <div class="step-label-dot"></div>Step 4 – Gene Prioritization
</div>
<h2 class="section-hdr">Run Analysis</h2>
<p class="section-desc">
    IC-weighted phenotype scoring across OMIM/ORPHA/MONDO disease associations.
    Ensure phenotypes are selected above before running.
</p>
""", unsafe_allow_html=True)

# Summary of what will be analyzed
hpo_count_now = len(st.session_state.selected_hpo)
if hpo_count_now > 0:
    tags_html2 = "".join(
        f'<span class="hpo-tag">{h}</span>'
        for h in sorted(st.session_state.selected_hpo)
    )
    st.markdown(f"""
    <div class="card" style="background:#F0FAF9;border-color:rgba(0,180,160,0.2)">
        <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;
                    letter-spacing:0.08em;color:#00B4A0;margin-bottom:10px">
            ✓ {hpo_count_now} Phenotype{'s' if hpo_count_now != 1 else ''} Ready for Analysis
        </div>
        <div class="hpo-pool">{tags_html2}</div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="card" style="border-color:#F59E0B;background:#FFFBF0
">
        <div style="color:#B45309;font-size:0.88rem;font-weight:500">
            ⚠️ No phenotypes selected yet. Complete Steps 1–3 above to add clinical findings.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="run-btn">', unsafe_allow_html=True)
run_clicked = st.button("🔬  Prioritize Candidate Genes & Disorders", width='stretch')
st.markdown('</div>', unsafe_allow_html=True)

if run_clicked:
    patient_hpos = list(st.session_state.selected_hpo)

    if not patient_hpos:
        st.warning("No HPO terms selected. Complete Steps 1–3 above first.")
    else:
        with st.spinner("Scoring diseases and prioritizing genes…"):
            disease_to_hpo = build_disease_to_hpo(hpo_df)
            ic             = compute_ic(disease_to_hpo)
            disease_core   = get_core_hpos(disease_to_hpo, ic)
            pair_ic        = build_pair_ic(disease_to_hpo)

            patient_set = set(patient_hpos)
            rows = []
            for disease, hpos in disease_to_hpo.items():
                overlap = patient_set & hpos
                if not overlap:
                    continue
                ic_score = sum(ic.get(h, 0) for h in overlap)
                c_score  = len(patient_set & disease_core.get(disease, set()))
                p_score  = sum(
                    pair_ic.get(pair, 0)
                    for pair in combinations(sorted(patient_set), 2)
                    if pair[0] in hpos and pair[1] in hpos  # Fixed: [0] and [1] instead of [1] and [2]
                )
                final = (ic_score * 1.0) + (c_score * 2.0) + (p_score * 1.5)
                rows.append({
                    "disease_id":   disease,
                    "score":        round(final, 3),
                    "core_matches": c_score,
                    "ic_score":     round(ic_score, 3),
                    "pair_score":   round(p_score, 3),
                    "hpo_overlap":  len(overlap),
                })

        if not rows:
            st.warning(
                f"No disorders matched the {len(patient_hpos)} selected HPO term(s). "
                "The HPO IDs may not be present in the loaded disease database, or no disease "
                "shares any of these phenotypes. Try selecting broader or additional HPO terms."
            )
            with st.expander("Debug: HPO terms submitted"):
                st.write(patient_hpos)
            st.stop()

        result_df = pd.DataFrame(rows).sort_values("score", ascending=False)

        result_df["mondo_id"] = result_df["disease_id"].map(id_to_mondo)
        result_df["mondo_id"] = result_df["mondo_id"].where(result_df["mondo_id"].notna(), other="")
        result_df["final_name"] = result_df.apply(
            lambda r: get_disease_name(
                r["mondo_id"] if pd.notna(r["mondo_id"]) and str(r["mondo_id"]) not in ("","nan") else None,
                r["disease_id"] if pd.notna(r["disease_id"]) else ""
            ), axis=1
        )
        result_df["description"] = result_df["mondo_id"].apply(
            lambda x: get_disease_desc(x) if x and str(x) not in ("nan","None","") else ""
        )

        gene_by_disease = (
            gene_df.groupby("disease_id")["gene_symbol"]
            .apply(lambda x: sorted(set(x.dropna())))
            .reset_index()
            .rename(columns={"gene_symbol": "genes_by_disease"})
        )
        gene_by_mondo = (
            gene_df[gene_df["mondo_id"].notna()]
            .groupby("mondo_id")["gene_symbol"]
            .apply(lambda x: sorted(set(x.dropna())))
            .reset_index()
            .rename(columns
={"gene_symbol": "genes_by_mondo"})
        )
        result_df = result_df.merge(gene_by_disease, on="disease_id", how="left")
        result_df = result_df.merge(gene_by_mondo,   on="mondo_id",   how="left")

        result_df["gene_symbol"] = result_df.apply(
            lambda r: r["genes_by_disease"]
                      if isinstance(r["genes_by_disease"], list) and r["genes_by_disease"]
                      else (r["genes_by_mondo"] if isinstance(r.get("genes_by_mondo"), list) and r["genes_by_mondo"] else []),
            axis=1
        )
        result_df.drop(columns=["genes_by_disease", "genes_by_mondo"], inplace=True)

        # ── RESULTS ────────────────────────────────────────────────────────
        if not result_df.empty:
            top = result_df.iloc[0]  # Fixed: [0] instead of [1]

            # Store in session state so dashboard persists after Add-button reruns
            st.session_state["_last_result_df"]    = result_df
            st.session_state["_last_patient_hpos"] = patient_hpos
            st.session_state["_last_top_row"]      = top

            # Build gene chips HTML
            genes = top["gene_symbol"] if "gene_symbol" in top.index else None
            gene_chips = ""
            if isinstance(genes, list) and genes:
                gene_chips = "".join(f'<span class="gene-chip">{g}</span>' for g in genes[:12])
                if len(genes) > 12:
                    gene_chips += f'<span class="gene-chip">+{len(genes)-12} more</span>'

            desc_snippet = ""
            if top["description"]:
                desc_snippet = f'<div class="top-dx-desc">{top["description"][:280]}{"…" if len(top["description"]) > 280 else ""}</div>'

            st.markdown(f"""
            <div class="top-dx">
                <div class="top-dx-eyebrow">🏆 Top Candidate Diagnosis</div>
                <div class="top-dx-name">{top['final_name']}</div>
                <div style="margin-bottom:6px;font-size:0.8rem;color:rgba(255,255,255,0.5)">
                    {top['disease_id']} · {top.get('mondo_id','—')}
                </div>
                <div>{gene_chips}</div>
                {desc_snippet}
            </div>
            """, unsafe_allow_html=True)

            # Metrics row
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Composite Score", round(top["score"], 2))
            m2.metric("Core Matches",    int(top["core_matches"]))
            m3.metric("HPO Overlap",     int(top["hpo_overlap"]))
            m4.metric("IC Score",        round(top["ic_score"], 2))


            st.markdown('<hr class="nbs-hr">', unsafe_allow_html=True)

            # ── ALL PRIORITIZED DISORDERS TABLE ───────────────────────────
            st.markdown("""
            <div class="step-label" style="margin-top:4px">
                <div class="step-label-dot"></div>All Prioritized Disorders
            </div>
            """, unsafe_allow_html=True)

            display_df = result_df[[
                "disease_id", "final_name", "score", "core_matches",
                "ic_score", "pair_score", "hpo_overlap", "gene_symbol", "mondo_id"
            ]].copy().reset_index(drop=True)
            display_df.insert(0, "Rank", range(1, len(display_df) + 1))
            display_df.columns = [
                "Rank", "Disease ID", "Disorder Name", "Score", "Core Matches",
                "IC Score", "Pair Score", "HPO Overlap", "Genes", "MONDO ID"
            ]
            st.dataframe(
                display_df,
                hide_index=True,
                use_container_width=True,
                height=min(50 + len(display_df) * 35, 600),
                column_config={
                    "Rank": st.column_config.NumberColumn("Rank", width="small", format="%d"),
                    "Score": st.column_config.ProgressColumn(
                        "Score",
                        min_value=0,
                        max_value=float(display_df["Score"].max()) if not display_df.empty else 100,
                        format="%.2f"
                    ),
                    "Disorder Name": st.column_config.TextColumn("Disorder Name", width="large"),
                    "Genes": st.column_config.ListColumn("Candidate Genes"),
                    "Rank": st.column_config.NumberColumn("#", width="small", format="%d"),
                }
            )

            st.markdown('<hr class="nbs-hr">', unsafe_allow_html=True)

            # Full description expander
            if top["description"] and len(top["description"]) > 280:
                with st.expander("Read full disease description"):
                    st.write(top["description"])

            # ── Clinical Dashboard ─────────────────────────────────────────
            try:
                render_clinical_dashboard(top, patient_hpos, result_df=result_df)
            except Exception as _dash_err:
                st.warning(f"Clinical dashboard could not fully render: {_dash_err}")

        else:
            st.warning("No matching disorders found for the selected HPO terms. Try broadening the phenotype selection.")

# ── Re-render dashboard from session state (persists after Add-button reruns) ──
elif (
    not run_clicked
    and "_last_result_df" in st.session_state
    and st.session_state["_last_result_df"] is not None
    and not st.session_state["_last_result_df"].empty
):
    _cached_top   = st.session_state["_last_top_row"]
    _cached_hpos  = st.session_state["_last_patient_hpos"]
    _cached_rdf   = st.session_state["_last_result_df"]

    _cached_top_copy = _cached_rdf.iloc[0]  # Fixed: [0] instead of [1]

    # Show the top candidate banner
    _cached_genes = _cached_top_copy["gene_symbol"] if isinstance(_cached_top_copy.get("gene_symbol"), list) else []
    _cached_chips = "".join(f'<span class="gene-chip">{g}</span>' for g in _cached_genes[:12])
    if len(_cached_genes) > 12:
        _cached_chips += f'<span class="gene-chip">+{len(_cached_genes)-12} more</span>'
    _cached_desc = ""
    if _cached_top_copy.get("description"):
        _cached_desc = f'<div class="top-dx-desc">{str(_cached_top_copy["description"])[:280]}…</div>'

    import html as _html_esc2
    _cached_name_safe = _html_esc2.escape(str(_cached_top_copy['final_name']))
    st.markdown(f"""
    <div class="top-dx">
        <div class="top-dx-eyebrow">🏆 Top Candidate Diagnosis</div>
        <div class="top-dx-name">{_cached_name_safe}</div>
        <div style="margin-bottom:6px;font-size:0.8rem;color:rgba(255,255,255,0.5)">
            {_cached_top_copy['disease_id']} · {_cached_top_copy.get('mondo_id','—')}
        </div>
        <div>{_cached_chips}</div>
        {_cached_desc}
    </div>
    """, unsafe_allow_html=True)

    _cm1, _cm2, _cm3, _cm4 = st.columns(4)
    _cm1.metric("Composite Score", round(_cached_top_copy["score"], 2))
    _cm2.metric("Core Matches",    int(_cached_top_copy["core_matches"]))
    _cm3.metric("HPO Overlap",     int(_cached_top_copy["hpo_overlap"]))
    _cm4.metric("IC Score",        round(_cached_top_copy["ic_score"], 2))

    st.markdown('<hr class="nbs-hr">', unsafe_allow_html=True)

    try:
        render_clinical_dashboard(_cached_top_copy, _cached_hpos, result_df=_cached_rdf)
    except Exception as _re_err:
        st.warning(f"Dashboard re-render issue: {_re_err}")

# ==========================================================
# PDF REPORT DOWNLOAD
# ==========================================================
_has_results = (
    "_last_result_df" in st.session_state
    and st.session_state["_last_result_df"] is not None
    and not st.session_state["_last_result_df"].empty
)

if _has_results:
    st.markdown('<hr class="nbs-hr">', unsafe_allow_html=True)
    st.markdown("""
    <div class="step-label">
        <div class="step-label-dot"></div>Export Report
    </div>
    <h2 class="section-hdr">Download Clinical Report</h2>
    """, unsafe_allow_html=True)

    def _build_pdf_report():
        """Build a PDF and return bytes."""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import mm
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                HRFlowable, KeepTogether
            )
            from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
            from io import BytesIO
            import datetime

            buf = BytesIO()
            doc = SimpleDocTemplate(
                buf,
                pagesize=A4,
                leftMargin=18*mm, rightMargin=18*mm,
                topMargin=20*mm, bottomMargin=20*mm,
                title="NeoScreen Clinical Report"
            )

            W, H = A4
            TEAL   = colors.HexColor("#00B4A0")
            NAVY   = colors.HexColor("#0D1B2A")
            MUTED  = colors.HexColor("#6B7A8D")
            CREAM  = colors.HexColor("#F4F7F5")
            BORDER = colors.HexColor("#DDE3E9")
            RED    = colors.HexColor("#E86B5F")
            AMBER  = colors.HexColor("#F6A623")

            styles = getSampleStyleSheet()

            def _style(name, **kw):
                return ParagraphStyle(name, parent=styles["Normal"], **kw)

            H1    = _style("H1",    fontSize=20, textColor=NAVY,  leading=26, spaceAfter=2
,  fontName="Helvetica-Bold")
            H2    = _style("H2",    fontSize=13, textColor=NAVY,  leading=18, spaceAfter=4,  fontName="Helvetica-Bold")
            H3    = _style("H3",    fontSize=10, textColor=TEAL,  leading=14, spaceAfter=2,  fontName="Helvetica-Bold",
                           textTransform="uppercase", letterSpacing=0.5)
            BODY  = _style("BODY",  fontSize=9,  textColor=NAVY,  leading=14, spaceAfter=3)
            SMALL = _style("SMALL", fontSize=8,  textColor=MUTED, leading=12, spaceAfter=2)
            DISC  = _style("DISC",  fontSize=7.5,textColor=MUTED, leading=11, spaceAfter=2, fontName="Helvetica-Oblique")
            CENT  = _style("CENT",  fontSize=9,  textColor=MUTED, leading=12, alignment=TA_CENTER)

            story = []

            # ── HEADER BAND ────────────────────────────────────────────────
            now_str        = datetime.datetime.now().strftime("%d %B %Y  %H:%M")
            pat_name       = st.session_state.get("_patient_name", "—")
            pat_id         = st.session_state.get("_patient_number", "—")
            pat_dob        = st.session_state.get("_patient_dob", "—")
            pat_sex        = st.session_state.get("_patient_sex", "—")
            pat_age_pres   = st.session_state.get("_patient_age_presentation", "—")
            pat_gest       = st.session_state.get("_patient_gestational_age", "—")
            pat_bw         = st.session_state.get("_patient_birth_weight", "—")
            pat_ref_date   = st.session_state.get("_patient_referral_date", "—")
            pat_clinician  = st.session_state.get("_patient_clinician", "—")
            pat_hospital   = st.session_state.get("_patient_hospital", "—")
            pat_ward       = st.session_state.get("_patient_ward", "—")
            pat_consang    = st.session_state.get("_patient_consanguinity", "—")
            pat_fam_hx     = st.session_state.get("_patient_family_history", "—")
            pat_meds           = st.session_state.get("_patient_medications", "—")
            pat_contact_name   = st.session_state.get("_patient_contact_name", "—")
            pat_contact_phone  = st.session_state.get("_patient_contact_phone", "—")
            pat_contact_email  = st.session_state.get("_patient_contact_email", "—")

            header_data = [
                [
                    Paragraph("<b><font color='#00B4A0' size='16'>NeoScreen</font></b><br/>"
                              "<font color='#6B7A8D' size='7.5'>Phenotype-Based Gene Prioritization</font>", styles["Normal"]),
                    Paragraph(f"<font color='#6B7A8D' size='7.5'>Generated: {now_str}</font>", _style("R", alignment=TA_RIGHT))
                ]
            ]
            header_tbl = Table(header_data, colWidths=[110*mm, 64*mm])
            header_tbl.setStyle(TableStyle([
                ("BACKGROUND",  (0,0), (-1,-1), NAVY),
                ("TOPPADDING",  (0,0), (-1,-1), 10),
                ("BOTTOMPADDING",(0,0),(-1,-1), 10),
                ("LEFTPADDING", (0,0), (-1,-1), 12),
                ("RIGHTPADDING",(0,0), (-1,-1), 12),
                ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
                ("ROUNDEDCORNERS", (0,0), (-1,-1), [6,6,6,6]),
            ]))
            story.append(header_tbl)
            story.append(Spacer(1, 6*mm))

            # ── PATIENT INFORMATION TABLE ──────────────────────────────────
            story.append(Paragraph("PATIENT INFORMATION", H3))
            pat_data = [
                ["Patient Name",        pat_name,      "Patient / Case ID",  pat_id],
                ["Date of Birth",       pat_dob,       "Sex",                pat_sex],
                ["Age at Presentation", pat_age_pres,  "Gestational Age",    pat_gest],
                ["Birth Weight",
                 (pat_bw + " g") if pat_bw not in ("—", "", None) else "—",
                 "Referral / Sample Date", pat_ref_date],
                ["Referring Clinician", pat_clinician, "Hospital / Institution", pat_hospital],
                ["Ward / Department",   pat_ward,      "Analysis Date",      now_str.split("  ")[0]],
                ["Consanguinity",       pat_consang,   "Family History",     pat_fam_hx],
                ["Medications",         pat_meds,      "",                   ""],
                ["Contact Person",      pat_contact_name, "Phone / Email",
                 f"{pat_contact_phone}  {pat_contact_email}".strip(" ")],
            ]
            _cw = [38*mm, 56*mm, 42*mm, 38*mm]
            pat_tbl = Table(pat_data, colWidths=_cw)
            _lbl_cols = [(0, 0), (2, 0)]  # col indices that are labels
            pat_tbl.setStyle(TableStyle([
                # label columns shaded
                ("BACKGROUND",    (0, 0), (0, -1), CREAM),
                ("BACKGROUND",    (2, 0), (2, -1), CREAM),
                ("FONTNAME",      (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME",      (2, 0), (2, -1), "Helvetica-Bold"),
                ("TEXTCOLOR",     (0, 0), (0, -1), MUTED),
                ("TEXTCOLOR",     (2, 0), (2, -1), MUTED),
                ("TEXTCOLOR",     (1, 0), (1, -1), NAVY),
                ("TEXTCOLOR",     (3, 0), (3, -1), NAVY),
                ("FONTSIZE",      (0, 0), (-1, -1), 8.5),
                ("TOPPADDING",    (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING",   (0, 0), (-1, -1), 8),
                ("GRID",          (0, 0), (-1, -1), 0.4, BORDER),
                # medications row spans cols 1-3
                ("SPAN",          (1, 7), (3, 7)),
                # contact phone+email merged
                ("SPAN",          (3, 8), (3, 8)),
            ]))
            story.append(pat_tbl)
            story.append(Spacer(1, 5*mm))

            # ── TOP CANDIDATE ──────────────────────────────────────────────
            _rdf  = st.session_state["_last_result_df"]
            _top  = _rdf.iloc[0]  # Fixed: [0] instead of [1]

            story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER))
            story.append(Spacer(1, 3*mm))
            story.append(Paragraph("TOP CANDIDATE DIAGNOSIS", H3))

            dx_name  = str(_top.get("final_name", "Unknown"))
            dx_id    = str(_top.get("disease_id", "—"))
            mondo_id = str(_top.get("mondo_id",   "—"))

            story.append(Paragraph(dx_name, H2))
            story.append(Paragraph(f"Disease ID: <b>{dx_id}</b>   ·   MONDO ID: <b>{mondo_id}</b>", SMALL))
            story.append(Spacer(1, 4*mm))

            # Description
            desc = str(_top.get("description", ""))
            if desc and desc not in ("nan", "None", ""):
                story.append(Paragraph("Disease Description", _style("SH", fontSize=9, textColor=TEAL,
                                        fontName="Helvetica-Bold", spaceAfter=2)))
                story.append(Paragraph(desc[:1200] + ("…" if len(desc) > 1200 else ""), BODY))
                story.append(Spacer(1, 3*mm))

            # Genes
            genes = _top.get("gene_symbol", [])
            if isinstance(genes, list) and genes:
                gene_str = "  ·  ".join(genes[:30])
                if len(genes) > 30:
                    gene_str += f"  … (+{len(genes)-30} more)"
                story.append(Paragraph("Candidate Genes", _style("SH2", fontSize=9, textColor=TEAL,
                                        fontName="Helvetica-Bold", spaceAfter=2)))
                story.append(Paragraph(gene_str, BODY))
                story.append(
Spacer(1, 4*mm))

            # ── TOP 5 PRIORITIZED DISORDERS ────────────────────────────────
            story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER))
            story.append(Spacer(1, 3*mm))
            story.append(Paragraph("TOP 5 PRIORITIZED DISORDERS", H3))

            top5 = _rdf.head(5)
            tbl_data = [["#", "Disorder Name", "Disease ID", "MONDO ID", "Candidate Genes"]]
            for rank, (_, row) in enumerate(top5.iterrows(), 1):
                _genes = row.get("gene_symbol", [])
                _gene_str = ", ".join(_genes[:8]) if isinstance(_genes, list) and _genes else "—"
                if isinstance(_genes, list) and len(_genes) > 8:
                    _gene_str += f" +{len(_genes)-8} more"
                tbl_data.append([
                    str(rank),
                    str(row.get("final_name", ""))[:55],
                    str(row.get("disease_id", "—")),
                    str(row.get("mondo_id", "—")),
                    _gene_str,
                ])
            col_w = [8*mm, 62*mm, 26*mm, 22*mm, 56*mm]
            dis_tbl = Table(tbl_data, colWidths=col_w, repeatRows=1)
            dis_tbl.setStyle(TableStyle([
                ("BACKGROUND",    (0, 0),  (-1, 0),  NAVY),
                ("TEXTCOLOR",     (0, 0),  (-1, 0),  colors.white),
                ("FONTNAME",      (0, 0),  (-1, 0),  "Helvetica-Bold"),
                ("FONTSIZE",      (0, 0),  (-1, -1), 8),
                ("ALIGN",         (0, 0),  (0, -1),  "CENTER"),
                ("ALIGN",         (1, 0),  (-1, -1), "LEFT"),
                ("TOPPADDING",    (0, 0),  (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0),  (-1, -1), 5),
                ("LEFTPADDING",   (1, 0),  (-1, -1), 6),
                ("ROWBACKGROUNDS",(0, 1),  (-1, -1), [colors.white, CREAM]),
                ("GRID",          (0, 0),  (-1, -1), 0.3, BORDER),
                ("BACKGROUND",    (0, 1),  (-1, 1),  colors.HexColor("#E6F7F5")),
            ]))
            story.append(dis_tbl)
            story.append(Spacer(1, 5*mm))

            # ── SUBMITTED HPO TERMS ────────────────────────────────────────
            _hpos = st.session_state.get("_last_patient_hpos", [])
            if _hpos:
                story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER))
                story.append(Spacer(1, 3*mm))
                story.append(Paragraph("SUBMITTED HPO PHENOTYPE TERMS", H3))
                hpo_text = "   ·   ".join(sorted(_hpos))
                story.append(Paragraph(hpo_text, SMALL))
                story.append(Spacer(1, 4*mm))

            # ── DISCLAIMER ─────────────────────────────────────────────────
            story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER))
            story.append(Spacer(1, 3*mm))
            story.append(Paragraph(
                "⚠ CLINICAL DISCLAIMER: NeoScreen does not provide medical diagnoses. "
                "This report is designed to support clinical assessment by qualified healthcare "
                "professionals only. Prioritization results are computational and must be "
                "interpreted in the context of a full clinical evaluation. Scores are based on "
                "HPO-ontology overlap and information-content weighting; they do not constitute "
                "diagnostic confirmation.",
                DISC
            ))
            story.append(Spacer(1, 2*mm))
            story.append(Paragraph("© 2026 NeoScreen · All rights reserved.", CENT))

            doc.build(story)
            return buf.getvalue()

        except ImportError:
            return None

    _pdf_bytes = None
    if st.button("📄  Download Report as PDF", key="pdf_download_btn"):
        with st.spinner("Generating PDF report…"):
            _pdf_bytes = _build_pdf_report()
        if _pdf_bytes is None:
            st.error("reportlab is not installed. Run: `pip install reportlab`")
        else:
            import datetime
            _fname = f"NeoScreen_Report_{st.session_state.get('_patient_number','case')}_{datetime.date.today()}.pdf"
            st.download_button(
                label="⬇️  Save PDF",
                data=_pdf_bytes,
                file_name=_fname,
                mime="application/pdf",
                key="pdf_save_btn"
            )