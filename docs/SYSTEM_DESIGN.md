# ClinicFlow AI --- System Design Document (SDD)

**Version:** 1.0.0
**Date:** February 2026
**Author:** Sendrain Infotech AI Division
**Status:** Active Development

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [System Architecture](#2-system-architecture)
3. [Technology Stack](#3-technology-stack)
4. [Module Descriptions](#4-module-descriptions)
5. [Data Flow Diagram](#5-data-flow-diagram)
6. [Guardrails Framework](#6-guardrails-framework)
7. [API Endpoint Reference](#7-api-endpoint-reference)
8. [Data Model](#8-data-model)
9. [Security and Privacy](#9-security-and-privacy)
10. [Deployment Architecture](#10-deployment-architecture)
11. [Configuration Reference](#11-configuration-reference)
12. [Appendix: Clinical Rule Catalog](#appendix-clinical-rule-catalog)

---

## 1. Executive Summary

**ClinicFlow AI** is a **Responsible Clinical Workflow Copilot** designed for small healthcare settings in India --- primary care clinics, Tier-2/Tier-3 town practices, and rural health centers where physicians manage high patient volumes with limited administrative support.

### Problem Statement

Doctors in small Indian clinics face a triple burden:

- **Documentation overhead:** Manual SOAP notes, summaries, and patient education consume significant consultation time.
- **Preventive care gaps:** Overdue lab tests, uncontrolled chronic conditions, and missed screenings slip through the cracks when there is no EHR-integrated alerting system.
- **Patient communication barriers:** Translating complex medical information into language that patients and their families can understand is time-consuming.

### Solution

ClinicFlow AI addresses all three challenges through a **hybrid AI architecture** that combines:

- A **Large Language Model (LLM)** for language-intensive tasks (summarization, SOAP notes, patient education).
- A **Deterministic Rule Engine** for safety-critical preventive care alerts where hallucination risk must be zero.

### Design Principles

| Principle | Implementation |
|---|---|
| **Responsible AI** | Non-diagnostic language enforced at the system prompt level; disclaimers on every output |
| **Transparency** | All clinical rules and their guideline references are publicly inspectable via the API and dashboard |
| **Hybrid Intelligence** | LLM handles language; rule engine handles clinical logic --- each tool where it is strongest |
| **Human-in-the-Loop** | Every AI-generated output is flagged as requiring clinician review before action |
| **Privacy by Design** | 100% synthetic patient data; no real Protected Health Information (PHI) is stored or processed |

---

## 2. System Architecture

### 2.1 High-Level Architecture

ClinicFlow AI uses a **two-brain hybrid architecture** that routes tasks to the appropriate processing engine based on the nature of the task:

```
+-----------------------------------------------------------------------+
|                        CLINICFLOW AI SYSTEM                           |
+-----------------------------------------------------------------------+
|                                                                       |
|   +-------------------+          +-----------------------------+      |
|   |   FRONTEND LAYER  |          |       BACKEND API LAYER     |      |
|   |   (Streamlit)     | <------> |       (FastAPI + Uvicorn)   |      |
|   |                   |   HTTP   |                             |      |
|   | - Patient Select  |   REST   |  +-----------------------+  |      |
|   | - Alerts View     |          |  |   HYBRID PROCESSING   |  |      |
|   | - Summary View    |          |  |        CORE            |  |      |
|   | - SOAP Editor     |          |  |                       |  |      |
|   | - Education View  |          |  |  +-------+ +--------+ |  |      |
|   | - Transparency    |          |  |  | Path  | | Path   | |  |      |
|   +-------------------+          |  |  |  A    | |  B     | |  |      |
|                                  |  |  | LLM   | | Rules  | |  |      |
|                                  |  |  |Engine | |Engine  | |  |      |
|                                  |  |  +---+---+ +---+----+ |  |      |
|                                  |  +------|---------|------+  |      |
|                                  |         |         |         |      |
|                                  |  +------v---------v------+  |      |
|                                  |  |  VERIFICATION LAYER   |  |      |
|                                  |  | - Confidence scoring  |  |      |
|                                  |  | - Disclaimer append   |  |      |
|                                  |  | - Human review flag   |  |      |
|                                  |  +-----------------------+  |      |
|                                  +-----------------------------+      |
|                                                                       |
|   +-------------------+          +-----------------------------+      |
|   |    DATA LAYER     |          |    EXTERNAL SERVICES        |      |
|   | (Synthetic JSON)  |          |  (Google Gemini API)        |      |
|   +-------------------+          +-----------------------------+      |
+-----------------------------------------------------------------------+
```

### 2.2 The Two Processing Paths

#### Path A: LLM Engine (Google Gemini)

**Purpose:** Language-intensive tasks that require natural language understanding and generation.

| Feature | Description |
|---|---|
| Clinical Summary | Structured summary of a patient's record with risk factors, key findings, and data gaps |
| SOAP Note | Full Subjective/Objective/Assessment/Plan note generation from patient data and consultation context |
| Patient Education | Converts complex medical information into 6th-grade reading level language, culturally adapted for India |

**Characteristics:**
- Probabilistic output (varies between runs)
- Confidence-scored (0.0 to 1.0)
- Always flagged for human review
- System-level guardrails prevent diagnostic language

#### Path B: Rule Engine (JSON-Logic, Deterministic)

**Purpose:** Safety-critical preventive care alerting where hallucination risk is unacceptable.

| Feature | Description |
|---|---|
| Preventive Care Alerts | 18 deterministic clinical rules across 9 clinical categories |
| Guideline Mapping | Every rule maps to a specific published clinical guideline (ADA, KDIGO, ACC/AHA, WHO, etc.) |

**Characteristics:**
- 100% deterministic (same input always produces same output)
- Zero hallucination risk
- No LLM involvement whatsoever
- Fully auditable logic (JSON-Logic expressions)

---

## 3. Technology Stack

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **Frontend** | Streamlit | 1.38.0 | Interactive clinical dashboard with patient selection, alerts display, summary/SOAP/education views, and system transparency panel |
| **Backend** | FastAPI | 0.115.0 | REST API server with automatic Swagger/OpenAPI documentation, request validation via Pydantic models |
| **ASGI Server** | Uvicorn | 0.30.6 | High-performance ASGI server for FastAPI with hot-reload in development |
| **LLM Provider** | Google Gemini 2.0 Flash | via google-generativeai 0.8.3 | Fast, cost-effective LLM for clinical summarization, SOAP notes, and patient education generation |
| **Rule Engine** | json-logic-qubit | 0.9.2 | Pure-Python implementation of JSON-Logic for deterministic clinical rule evaluation |
| **Data Validation** | Pydantic | 2.9.2 | Request/response model validation for API endpoints |
| **HTTP Client** | Requests | 2.32.3 | Frontend-to-backend HTTP communication |
| **Configuration** | python-dotenv | 1.0.1 | Environment variable management for API keys and server settings |
| **Templating** | Jinja2 | 3.1.4 | Template rendering support |
| **Testing** | pytest + httpx | 8.3.3 / 0.27.2 | Unit and integration testing framework with async HTTP client |
| **Data** | Synthetic JSON | 10 patient profiles | Pre-built synthetic patient records representing diverse Indian healthcare scenarios |
| **Language** | Python | 3.10+ | All components written in Python for consistency and rapid development |

---

## 4. Module Descriptions

### 4.1 Data Loader (`backend/data_loader.py`)

**Responsibility:** Loads and transforms synthetic patient data from the JSON data file.

**Functions:**

| Function | Description |
|---|---|
| `load_all_patients()` | Reads and returns all 10 synthetic patient records from `data/patients.json` |
| `get_patient_by_id(patient_id)` | Retrieves a single patient record by their `patient_id` field (e.g., `SYN-IND-9021`) |
| `get_patient_list()` | Returns a simplified list view of all patients containing only: patient_id, name, age, gender, location, and active conditions |
| `flatten_patient_for_rules(patient)` | Transforms a nested patient record into a flat key-value dictionary suitable for JSON-Logic rule evaluation |

**Data Flattening Detail:**

The `flatten_patient_for_rules` function extracts and flattens the following fields from the nested patient JSON structure:

```
Demographics:   age, gender, conditions, medications
Vitals:         bp_systolic, bp_diastolic, heart_rate, weight_kg, spo2, bmi
Labs:           hba1c_value, hba1c_months_ago, ldl, hdl, triglycerides,
                total_cholesterol, lipid_months_ago, creatinine, creatinine_months_ago,
                hemoglobin, hemoglobin_months_ago, tsh, tsh_months_ago, egfr,
                potassium, vitamin_d, ferritin, alt, ast, fasting_glucose,
                fev1_percent, spirometry_months_ago
```

This flat structure is required because JSON-Logic operates on flat key-value dictionaries using the `{"var": "field_name"}` accessor pattern.

---

### 4.2 Rule Engine (`backend/rule_engine.py`)

**Responsibility:** Implements a purely deterministic, rule-based clinical alert system. No LLM is used anywhere in this module.

**Architecture:**

- **18 clinical rules** defined as Python dictionaries, each containing a JSON-Logic expression, metadata, and guideline reference.
- Rules are evaluated sequentially against a flattened patient record.
- Triggered alerts are sorted by severity: HIGH > MEDIUM > LOW.
- Rules that fail evaluation due to missing data are silently skipped (graceful degradation).

**Rule Categories (9 categories):**

| Category | Rule IDs | Count | Guideline Source |
|---|---|---|---|
| **Diabetes** | DM-HBA1C-OVERDUE, DM-HBA1C-UNCONTROLLED, DM-RENAL-SCREEN | 3 | ADA Standards of Care 2024, KDIGO 2024 |
| **Hypertension** | HTN-BP-ELEVATED | 1 | Indian Hypertension Guidelines III (IHG-III) |
| **Cardiovascular / Lipid** | LIPID-ANNUAL-DUE, LIPID-LDL-HIGH | 2 | ACC/AHA Cholesterol Guidelines 2018 |
| **Anemia** | ANEMIA-FEMALE, ANEMIA-MALE | 2 | WHO Hemoglobin Thresholds for Anemia |
| **Endocrine / Thyroid** | THYROID-TSH-FOLLOWUP | 1 | ATA Guidelines for Hypothyroidism |
| **Renal** | CKD-EGFR-LOW, CKD-POTASSIUM-HIGH | 2 | KDIGO CKD Guidelines 2024, KDIGO Electrolyte Management |
| **Respiratory** | RESP-SPO2-LOW, RESP-SPIROMETRY-DUE | 2 | BTS Oxygen Guidelines, GINA Asthma Guidelines 2024 |
| **Hepatic** | LIVER-ENZYMES-ELEVATED | 1 | ACG Clinical Guidelines for Liver Enzymes |
| **Metabolic / Preventive** | PREDIABETES-SCREEN, VITD-DEFICIENCY, OBESITY-BMI | 3 | ADA Prediabetes Screening, Endocrine Society, ICMR Guidelines |
| | | **18 total** | |

**Rule Structure Example:**

```json
{
    "id": "DM-HBA1C-OVERDUE",
    "category": "Diabetes",
    "alert_name": "HbA1c Test Overdue",
    "severity": "HIGH",
    "logic": {
        "and": [
            {"in": ["Type 2 Diabetes Mellitus", {"var": "conditions"}]},
            {">": [{"var": "hba1c_months_ago"}, 3]}
        ]
    },
    "recommendation": "Order HbA1c test. Guidelines recommend quarterly testing for uncontrolled diabetes (HbA1c > 7%).",
    "guideline_ref": "ADA Standards of Care 2024 - Section 6"
}
```

**Severity Levels:**

| Level | Meaning | Alert Count |
|---|---|---|
| HIGH | Immediate clinical attention recommended | 6 rules |
| MEDIUM | Should be addressed at current or next visit | 8 rules |
| LOW | Informational / monitoring reminder | 4 rules |

---

### 4.3 LLM Engine (`backend/llm_engine.py`)

**Responsibility:** Handles all LLM-powered features using Google Gemini 2.0 Flash with structured prompting, JSON output parsing, and confidence scoring.

**System Prompt (Guardrails):**

All LLM calls are prefixed with a system-level guardrail prompt that enforces:

1. Non-diagnostic language ("possible considerations" not "diagnosis is")
2. Uncertainty flagging when data is incomplete
3. Prohibition against inventing symptoms, conditions, or lab values
4. Acknowledgment that all data is synthetic
5. Mandatory human verification reminder

**Functions:**

#### `generate_clinical_summary(patient: dict) -> dict`

| Aspect | Detail |
|---|---|
| **Input** | Full patient record (nested JSON) |
| **Output Fields** | `patient_overview`, `active_problems`, `key_findings`, `risk_factors`, `medications_review`, `data_gaps`, `confidence_score`, `confidence_rationale`, `disclaimer` |
| **Temperature** | 0.3 (low, for clinical accuracy) |
| **Max Tokens** | 2048 |
| **Prompting Strategy** | Few-shot via structured JSON output template embedded in the prompt |

#### `generate_soap_note(patient: dict, consultation_notes: str) -> dict`

| Aspect | Detail |
|---|---|
| **Input** | Full patient record + optional free-text consultation notes |
| **Output Fields** | `subjective` (chief_complaint, hpi, ros, medication_adherence), `objective` (vitals, physical_exam, lab_results), `assessment` (problem_list, clinical_impression), `plan` (diagnostic_workup, therapeutic_changes, patient_education, follow_up), `confidence_score`, `confidence_rationale`, `disclaimer` |
| **Temperature** | 0.3 |
| **Max Tokens** | 2048 |
| **Prompting Strategy** | Structured JSON output template; latest visit history automatically injected as consultation context |

#### `generate_patient_education(patient: dict, language: str) -> dict`

| Aspect | Detail |
|---|---|
| **Input** | Full patient record + target language (English, Hindi transliterated, Tamil transliterated) |
| **Output Fields** | `patient_name`, `simple_summary`, `conditions_explained[]`, `medication_guide[]`, `lifestyle_checklist[]`, `warning_signs[]`, `next_appointment_reminder`, `disclaimer` |
| **Temperature** | 0.4 (slightly higher for warmer, more natural tone) |
| **Max Tokens** | 2048 |
| **Prompting Strategy** | Explicit instruction for 6th-grade reading level; culturally relevant Indian diet and lifestyle examples; jargon-free language |

**Error Handling:**

All three functions implement a consistent error-handling pattern:

1. Attempt to parse LLM response as JSON.
2. Strip markdown code fences (` ```json ... ``` `) if present.
3. On `JSONDecodeError`: return the raw response text with an error flag.
4. On any other exception: return the error message string.
5. **Disclaimer is always appended**, even on error responses.

---

### 4.4 API Layer (`backend/api.py`)

**Responsibility:** Exposes all ClinicFlow AI functionality as REST API endpoints using FastAPI. Provides automatic Swagger documentation at `/docs` and ReDoc at `/redoc`.

**Application Configuration:**

```python
FastAPI(
    title="ClinicFlow AI API",
    description="Responsible Clinical Workflow Copilot",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)
```

**CORS Middleware:** Enabled with permissive settings for development (`allow_origins=["*"]`).

**Request Models (Pydantic):**

| Model | Fields | Used By |
|---|---|---|
| `SOAPRequest` | `patient_id: str`, `consultation_notes: Optional[str]` | `POST /api/patients/soap` |
| `EducationRequest` | `patient_id: str`, `language: Optional[str]` | `POST /api/patients/education` |
| `HealthResponse` | `status: str`, `version: str`, `disclaimer: str` | `GET /` |

**Endpoint-to-Engine Mapping:**

| Endpoint | Engine | Response Flags |
|---|---|---|
| `GET /api/patients/{id}/alerts` | Rule Engine (Deterministic) | `engine: "RULE-BASED (Deterministic - No LLM)"` |
| `GET /api/patients/{id}/summary` | LLM Engine (Gemini) | `engine: "LLM (Google Gemini)"`, `requires_human_review: True` |
| `POST /api/patients/soap` | LLM Engine (Gemini) | `engine: "LLM (Google Gemini)"`, `requires_human_review: True`, `editable: True` |
| `POST /api/patients/education` | LLM Engine (Gemini) | `engine: "LLM (Google Gemini)"` |
| `GET /api/system/rules` | Rule Engine (metadata) | `engine_type: "Deterministic JSON-Logic"` |

---

### 4.5 Frontend Dashboard (`frontend/app.py`)

**Responsibility:** Streamlit-based interactive clinical dashboard providing a unified interface for all ClinicFlow AI features.

**Layout:**

- **Sidebar:** Patient selection dropdown, feature navigation radio buttons, synthetic data disclaimer.
- **Main Area:** Dynamic content area that renders based on the selected feature.

**Features (6 views):**

| Feature | Description | Engine |
|---|---|---|
| **Patient Overview** | Displays demographics, active conditions, current medications, latest vitals, recent labs, and visit history in a two-column layout with expandable visit cards | Data Layer |
| **Preventive Care Alerts** | Color-coded alert cards (red=HIGH, yellow=MEDIUM, blue=LOW) with severity badges, recommendations, and guideline references | Rule Engine |
| **Clinical Summary** | On-demand AI-generated structured summary with confidence badge, patient overview, active problems, risk factors, key findings, data gaps, and medications review | LLM Engine |
| **SOAP Note Generator** | AI-generated editable SOAP note with expandable S/O/A/P sections; each section uses `st.text_area` for clinician editing; optional consultation notes input | LLM Engine |
| **Patient Education** | Patient-friendly health summary with conditions explained in simple language, medication guide, daily health checklist (interactive checkboxes), warning signs, and appointment reminders; supports English, Hindi, and Tamil | LLM Engine |
| **System Transparency** | Full rule catalog grouped by category, architecture overview table, and guardrails documentation | Rule Engine Metadata |

**UI Components:**

- Custom CSS for alert severity styling (color-coded borders and backgrounds)
- Confidence score badges (green >= 80%, yellow >= 60%, red < 60%)
- Disclaimer boxes appended to all AI-generated outputs
- Spinner indicators during API calls with descriptive messages

---

## 5. Data Flow Diagram

### 5.1 Overall Request Flow

```
+------------------+     HTTP GET/POST      +---------------------+
|                  | ---------------------> |                     |
|    STREAMLIT     |                        |    FASTAPI SERVER   |
|    FRONTEND      |                        |    (Port 8000)      |
|    (Port 8501)   | <--------------------- |                     |
|                  |     JSON Response      |                     |
+------------------+                        +----------+----------+
                                                       |
                                            +----------v----------+
                                            |    DATA LOADER      |
                                            |  (patients.json)    |
                                            +----------+----------+
                                                       |
                                      +----------------+----------------+
                                      |                                 |
                            +---------v---------+           +-----------v-----------+
                            |    PATH A: LLM    |           |   PATH B: RULES       |
                            |                   |           |                       |
                            |  Patient JSON     |           |  flatten_patient()    |
                            |       |           |           |       |               |
                            |       v           |           |       v               |
                            |  System Prompt +  |           |  JSON-Logic           |
                            |  Task Prompt +    |           |  Evaluation           |
                            |  Output Template  |           |  (18 rules)           |
                            |       |           |           |       |               |
                            |       v           |           |       v               |
                            |  Google Gemini    |           |  Triggered Alerts     |
                            |  API Call         |           |  (sorted by severity) |
                            |       |           |           |                       |
                            |       v           |           +-----------+-----------+
                            |  JSON Parse +     |                       |
                            |  Confidence Score |                       |
                            |       |           |                       |
                            +---------+---------+                       |
                                      |                                 |
                                      +----------------+----------------+
                                                       |
                                            +----------v----------+
                                            |  VERIFICATION LAYER |
                                            |                     |
                                            |  + Disclaimer       |
                                            |  + Human Review Flag|
                                            |  + Engine Label     |
                                            +----------+----------+
                                                       |
                                            +----------v----------+
                                            |   JSON RESPONSE     |
                                            |   to Frontend       |
                                            +---------------------+
```

### 5.2 Rule Engine Evaluation Flow

```
Patient Record (nested JSON)
        |
        v
flatten_patient_for_rules()
        |
        v
Flat Dict: {age: 52, bp_systolic: 145, hba1c_value: 7.8, ...}
        |
        v
FOR each rule in CLINICAL_RULES (18 rules):
    |
    +---> jsonLogic(rule.logic, flat_dict) == True?
    |           |                   |
    |          YES                  NO
    |           |                   |
    |     Append alert         Skip rule
    |     (id, category,
    |      severity, rec,
    |      guideline_ref)
    |
    v
Sort alerts by severity (HIGH > MEDIUM > LOW)
        |
        v
Return triggered_alerts[]
```

### 5.3 LLM Engine Processing Flow

```
Patient Record (full nested JSON)
        |
        v
SYSTEM_PROMPT (guardrails: non-diagnostic, no hallucination, human review)
        +
TASK_PROMPT (task-specific: summary / SOAP / education)
        +
OUTPUT_TEMPLATE (structured JSON schema)
        |
        v
Google Gemini 2.0 Flash API
(temperature: 0.3, max_tokens: 2048)
        |
        v
Raw LLM Response Text
        |
        v
Strip markdown code fences (```json ... ```)
        |
        v
JSON.parse() ----> On failure: return {error, raw_response, disclaimer}
        |
        v (success)
Append disclaimer to parsed result
        |
        v
Return structured dict with confidence_score
```

---

## 6. Guardrails Framework

ClinicFlow AI implements a multi-layered guardrails framework to ensure responsible AI use in clinical settings.

### 6.1 Guardrails Summary

| Layer | Guardrail | Implementation |
|---|---|---|
| **System Prompt** | Non-diagnostic language enforcement | LLM is instructed to never say "The diagnosis is X"; must use "Possible considerations for clinical review" or "findings suggest" |
| **System Prompt** | Data fidelity | LLM is prohibited from inventing symptoms, conditions, or lab values not present in the input |
| **System Prompt** | Uncertainty flagging | LLM must explicitly state when data is incomplete or missing |
| **System Prompt** | Role boundary | LLM is told "You are NOT a doctor. You do NOT diagnose." |
| **Output Layer** | Confidence scoring | Every LLM output includes a `confidence_score` (0.0-1.0) with `confidence_rationale` explaining the score |
| **Output Layer** | Human review flag | API responses from LLM endpoints include `requires_human_review: True` |
| **Output Layer** | Disclaimer injection | A standardized disclaimer is appended to every API response, including error responses |
| **Architecture** | Deterministic rules for safety-critical tasks | Preventive care alerts use zero LLM involvement; purely JSON-Logic rule evaluation |
| **Architecture** | Engine labeling | Every API response includes an `engine` field indicating whether the output came from the LLM or rule engine |
| **Data Layer** | Synthetic data only | All 10 patient profiles are synthetic; no real PHI is ever stored or processed |
| **Frontend** | Visual confidence indicators | Color-coded confidence badges: green (>= 80%), yellow (>= 60%), red (< 60%) |
| **Frontend** | Persistent disclaimers | Disclaimer boxes are rendered below every AI-generated output section |
| **Frontend** | Synthetic data notice | Sidebar permanently displays "All patient records are synthetic. No real PHI is used." |

### 6.2 System Prompt (Full Text)

```
You are ClinicFlow AI, a responsible clinical workflow assistant.

CRITICAL RULES - you MUST follow these at all times:
1. You are NOT a doctor. You do NOT diagnose. Never say "The diagnosis is X".
2. Use phrases like "Possible considerations for clinical review" instead of diagnoses.
3. All outputs are for WORKFLOW SUPPORT ONLY - to help healthcare professionals save time.
4. Always flag uncertainty. If data is incomplete, explicitly state what is missing.
5. Never invent symptoms, conditions, or lab values not present in the input data.
6. All patient data you process is SYNTHETIC - for development purposes only.
7. Always remind the clinician that AI output requires human verification.
```

### 6.3 Standard Disclaimer

```
DISCLAIMER: This is an AI-generated summary for clinical workflow support only.
It does NOT constitute a medical diagnosis. All outputs must be reviewed and
validated by a qualified healthcare professional before any clinical action.
```

For patient education outputs, a patient-friendly disclaimer variant is used:

```
This is an AI-generated health summary written in simple language.
It is meant to help you understand your health better, but it is NOT medical advice.
Always follow your doctor's instructions and ask them if you have questions.
```

---

## 7. API Endpoint Reference

**Base URL:** `http://127.0.0.1:8000`
**Documentation:** `http://127.0.0.1:8000/docs` (Swagger UI) | `http://127.0.0.1:8000/redoc` (ReDoc)

### 7.1 Endpoint Table

| Method | Endpoint | Engine | Description | Request Body |
|---|---|---|---|---|
| `GET` | `/` | None | Health check. Returns API status, version, and disclaimer. | -- |
| `GET` | `/api/patients` | Data Layer | Lists all synthetic patients (summary view with id, name, age, gender, location, conditions). | -- |
| `GET` | `/api/patients/{patient_id}` | Data Layer | Returns full details of a specific patient including demographics, conditions, medications, vitals, labs, and visit history. | -- |
| `GET` | `/api/patients/{patient_id}/alerts` | Rule Engine | Runs the 18-rule preventive care engine against the patient and returns all triggered alerts sorted by severity. | -- |
| `GET` | `/api/patients/{patient_id}/summary` | LLM (Gemini) | Generates an AI-powered clinical case summary with confidence scoring. | -- |
| `POST` | `/api/patients/soap` | LLM (Gemini) | Generates an AI-powered SOAP note from patient data and optional consultation notes. | `{"patient_id": "str", "consultation_notes": "str (optional)"}` |
| `POST` | `/api/patients/education` | LLM (Gemini) | Generates patient-friendly health education material in the specified language. | `{"patient_id": "str", "language": "str (optional, default: English)"}` |
| `GET` | `/api/system/rules` | Rule Engine | Returns metadata for all 18 clinical rules: id, category, alert_name, severity, guideline_ref. Transparency endpoint. | -- |

### 7.2 Response Format Examples

**Health Check (`GET /`)**
```json
{
    "status": "healthy",
    "version": "1.0.0",
    "disclaimer": "DISCLAIMER: This is an AI-generated summary..."
}
```

**Preventive Care Alerts (`GET /api/patients/{id}/alerts`)**
```json
{
    "patient_id": "SYN-IND-9021",
    "patient_name": "Rajesh Kumar",
    "alerts": [
        {
            "id": "HTN-BP-ELEVATED",
            "category": "Hypertension",
            "alert_name": "Blood Pressure Above Target",
            "severity": "HIGH",
            "recommendation": "BP exceeds 140/90 mmHg. Review antihypertensive medication...",
            "guideline_ref": "Indian Hypertension Guidelines III (IHG-III)"
        }
    ],
    "total_alerts": 3,
    "engine": "RULE-BASED (Deterministic - No LLM)",
    "note": "All alerts are based on standard clinical guidelines. No AI hallucination risk."
}
```

**Clinical Summary (`GET /api/patients/{id}/summary`)**
```json
{
    "patient_id": "SYN-IND-9021",
    "patient_name": "Rajesh Kumar",
    "summary": {
        "patient_overview": "...",
        "active_problems": ["..."],
        "key_findings": ["..."],
        "risk_factors": ["..."],
        "medications_review": "...",
        "data_gaps": ["..."],
        "confidence_score": 0.85,
        "confidence_rationale": "...",
        "disclaimer": "..."
    },
    "engine": "LLM (Google Gemini)",
    "requires_human_review": true
}
```

**SOAP Note (`POST /api/patients/soap`)**
```json
{
    "patient_id": "SYN-IND-9021",
    "patient_name": "Rajesh Kumar",
    "soap_note": {
        "subjective": {
            "chief_complaint": "...",
            "history_of_present_illness": "...",
            "review_of_systems": "...",
            "medication_adherence": "..."
        },
        "objective": {
            "vitals": "...",
            "physical_exam_findings": "...",
            "lab_results": "..."
        },
        "assessment": {
            "problem_list": ["..."],
            "clinical_impression": "..."
        },
        "plan": {
            "diagnostic_workup": ["..."],
            "therapeutic_changes": ["..."],
            "patient_education": ["..."],
            "follow_up": "..."
        },
        "confidence_score": 0.80,
        "confidence_rationale": "...",
        "disclaimer": "..."
    },
    "engine": "LLM (Google Gemini)",
    "requires_human_review": true,
    "editable": true
}
```

### 7.3 Error Responses

| Status Code | Condition | Response |
|---|---|---|
| `404` | Patient ID not found | `{"detail": "Patient SYN-IND-XXXX not found"}` |
| `500` | LLM API failure or JSON parse error | Response includes `"error"` field with details plus `"disclaimer"` field |

---

## 8. Data Model

### 8.1 Synthetic Patient Record Schema

All 10 patient profiles follow this structure:

```json
{
    "patient_id": "SYN-IND-XXXX",
    "demographics": {
        "name": "string",
        "age": "integer",
        "gender": "Male | Female",
        "location": "string (Tier-1/2/3/Rural, State)"
    },
    "active_conditions": ["string[]"],
    "current_medications": [
        {
            "name": "string",
            "dosage": "string",
            "frequency": "string"
        }
    ],
    "latest_vitals": {
        "date_recorded": "YYYY-MM-DD",
        "bp_systolic": "integer",
        "bp_diastolic": "integer",
        "heart_rate": "integer",
        "weight_kg": "number",
        "temperature_f": "number",
        "spo2": "integer",
        "bmi": "number (optional)"
    },
    "latest_labs": {
        "<lab_name>": {
            "value": "number",
            "last_tested_months_ago": "integer"
        }
    },
    "visit_history": [
        {
            "date": "YYYY-MM-DD",
            "reason": "string",
            "notes": "string"
        }
    ]
}
```

### 8.2 Patient Profiles

The system ships with 10 synthetic patient profiles designed to cover a representative cross-section of primary care scenarios in India:

| Patient ID | Name | Age | Gender | Location | Primary Conditions |
|---|---|---|---|---|---|
| SYN-IND-9021 | Rajesh Kumar | 52 | Male | Tier-2, Tamil Nadu | Type 2 DM, Hypertension |
| SYN-IND-9022 | Priya Sharma | 34 | Female | Tier-3, Madhya Pradesh | Iron Deficiency Anemia, Hypothyroidism |
| SYN-IND-9023 | Mohammed Ansari | 65 | Male | Tier-2, Uttar Pradesh | COPD, Type 2 DM, CAD |
| SYN-IND-9024 | Lakshmi Devi | 45 | Female | Rural, Rajasthan | Rheumatoid Arthritis, Vitamin D Deficiency |
| SYN-IND-9025 | Arjun Reddy | 28 | Male | Tier-1, Telangana | Asthma, Allergic Rhinitis |
| SYN-IND-9026 | Sunita Patel | 60 | Female | Tier-2, Gujarat | Osteoporosis, Type 2 DM, Hypertension |
| SYN-IND-9027 | Vikram Singh | 42 | Male | Tier-2, Punjab | NAFLD, Obesity, Dyslipidemia |
| SYN-IND-9028 | Anjali Nair | 38 | Female | Tier-1, Kerala | PCOS, Insulin Resistance, Anxiety |
| SYN-IND-9029 | Ramesh Iyer | 70 | Male | Tier-2, Karnataka | CKD Stage 3, Type 2 DM, Hypertension, BPH |
| SYN-IND-9030 | Deepa Mukherjee | 48 | Female | Tier-1, West Bengal | MDD, Migraine with Aura, Hypertension |

---

## 9. Security and Privacy

### 9.1 Data Privacy

| Aspect | Status | Detail |
|---|---|---|
| **Patient Data** | 100% Synthetic | All 10 patient records are entirely fabricated. No real Protected Health Information (PHI) is stored, processed, or transmitted. |
| **Data Storage** | Local JSON file only | Patient data is stored in `data/patients.json`. No database, no cloud storage. |
| **Data Identifiers** | Synthetic IDs | All patient IDs follow the `SYN-IND-XXXX` pattern to clearly indicate synthetic origin. |
| **PHI Compliance** | Not applicable | Since no real PHI is used, HIPAA/DISHA compliance is not triggered. For production deployment with real data, full compliance would be required. |

### 9.2 API Key Management

| Aspect | Detail |
|---|---|
| **Storage** | Google Gemini API key is stored in a `.env` file in the project root |
| **Git Exclusion** | The `.env` file must not be committed to version control; `.env.example` is provided as a template |
| **Access** | Loaded at runtime via `python-dotenv`; accessed through `backend/config.py` |
| **Rotation** | API key can be rotated by updating the `.env` file and restarting the server |

### 9.3 Network Security

| Aspect | Detail |
|---|---|
| **CORS** | Permissive (`allow_origins=["*"]`) --- suitable for local development only. Must be restricted for production. |
| **Transport** | HTTP (localhost). HTTPS required for any non-local deployment. |
| **Authentication** | None currently implemented. API endpoints are open. Production deployment would require API key or OAuth middleware. |
| **Rate Limiting** | None currently implemented. Google Gemini API has its own rate limits. Production deployment would require server-side rate limiting. |

### 9.4 Production Security Recommendations

For production deployment with real patient data, the following would be required:

1. **HTTPS/TLS** for all communications
2. **Authentication and Authorization** (OAuth 2.0 / JWT-based)
3. **CORS restriction** to specific allowed origins
4. **API rate limiting** to prevent abuse
5. **Audit logging** for all data access and AI-generated outputs
6. **Encryption at rest** for patient data
7. **DISHA (Digital Information Security in Healthcare Act)** compliance for Indian healthcare data
8. **Data minimization** --- send only necessary fields to the LLM API
9. **LLM data processing agreement** with Google for handling real PHI

---

## 10. Deployment Architecture

### 10.1 Development Environment (Current)

```
+-----------------------------------------------------+
|              LOCAL DEVELOPMENT MACHINE                |
|                                                      |
|   +-------------------+    +---------------------+   |
|   |   Streamlit        |    |   FastAPI + Uvicorn |   |
|   |   Port 8501       | -> |   Port 8000         |   |
|   |   (frontend/app.py)|    |   (backend/api.py)  |   |
|   +-------------------+    +----------+----------+   |
|                                       |              |
|                            +----------v----------+   |
|                            |  data/patients.json |   |
|                            +---------------------+   |
|                                       |              |
+---------------------------------------|------ -------+
                                        | HTTPS
                              +---------v---------+
                              | Google Gemini API  |
                              | (External Cloud)   |
                              +-------------------+
```

**Starting the Development Environment:**

```bash
# Terminal 1: Start the backend API server
python run_backend.py
# Starts uvicorn on http://127.0.0.1:8000 with hot-reload

# Terminal 2: Start the frontend dashboard
streamlit run frontend/app.py
# Starts Streamlit on http://localhost:8501
```

### 10.2 Production-Ready Architecture (Recommended)

```
+------------------------------------------------------------------+
|                        AWS / Cloud Provider                       |
|                                                                   |
|   +------------------+     +----------------------------------+   |
|   |  CloudFront /    |     |       ECS / EC2 Instance         |   |
|   |  ALB (HTTPS)     | --> |                                  |   |
|   |                  |     |  +------------+  +------------+  |   |
|   +------------------+     |  | FastAPI    |  | Streamlit  |  |   |
|                            |  | Container  |  | Container  |  |   |
|                            |  | Port 8000  |  | Port 8501  |  |   |
|                            |  +------+-----+  +-----+------+  |   |
|                            |         |               |         |   |
|                            |  +------v---------------v------+  |   |
|                            |  |     Shared Volume /          |  |   |
|                            |  |     Managed Database         |  |   |
|                            |  +------------------------------+  |   |
|                            +----------------------------------+   |
|                                                                   |
|   +------------------+     +----------------------------------+   |
|   | AWS Secrets      |     |   CloudWatch Logs / Monitoring   |   |
|   | Manager          |     |   (Audit Trail)                  |   |
|   +------------------+     +----------------------------------+   |
+------------------------------------------------------------------+
                        |
              +---------v---------+
              | Google Gemini API  |
              +-------------------+
```

**Docker Deployment:**

The project structure is Docker-compatible. A production Dockerfile would include:

```dockerfile
# Backend
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "backend.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 11. Configuration Reference

All configuration is managed via environment variables, loaded from `.env` by `backend/config.py`.

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | *(empty)* | Google Gemini API key. Required for all LLM features (summary, SOAP, education). |
| `BACKEND_HOST` | `127.0.0.1` | Host address for the FastAPI backend server. |
| `BACKEND_PORT` | `8000` | Port number for the FastAPI backend server. |
| `LLM_MODEL` | `gemini-2.0-flash` | Google Gemini model identifier. |
| `LLM_TEMPERATURE` | `0.3` | LLM temperature for clinical outputs (lower = more deterministic). Patient education uses 0.4 for warmer tone. |
| `LLM_MAX_TOKENS` | `2048` | Maximum output tokens for LLM responses. |

---

## Appendix: Clinical Rule Catalog

Complete listing of all 18 clinical rules implemented in the rule engine.

### Diabetes Management (3 rules)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| DM-HBA1C-OVERDUE | HbA1c Test Overdue | HIGH | Patient has Type 2 DM AND HbA1c last tested > 3 months ago | ADA Standards of Care 2024 -- Section 6 |
| DM-HBA1C-UNCONTROLLED | Uncontrolled Diabetes (HbA1c > 8%) | HIGH | Patient has Type 2 DM AND HbA1c > 8.0% | ADA Standards of Care 2024 -- Section 9 |
| DM-RENAL-SCREEN | Annual Renal Screening Due | MEDIUM | Patient has Type 2 DM AND creatinine last tested > 12 months ago | KDIGO 2024 Guidelines |

### Hypertension (1 rule)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| HTN-BP-ELEVATED | Blood Pressure Above Target | HIGH | BP systolic > 140 OR BP diastolic > 90 | Indian Hypertension Guidelines III (IHG-III) |

### Cardiovascular / Lipid (2 rules)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| LIPID-ANNUAL-DUE | Annual Lipid Panel Overdue | MEDIUM | Age >= 40 AND lipid panel last tested > 12 months ago | ACC/AHA Cholesterol Guidelines 2018 |
| LIPID-LDL-HIGH | LDL Cholesterol Elevated | MEDIUM | LDL > 130 mg/dL AND age >= 30 | ACC/AHA 2018 |

### Anemia Screening (2 rules)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| ANEMIA-FEMALE | Anemia Screening Recommended | MEDIUM | Gender is Female AND hemoglobin < 12.0 g/dL | WHO Hemoglobin Thresholds |
| ANEMIA-MALE | Anemia Detected in Male Patient | MEDIUM | Gender is Male AND hemoglobin < 13.0 g/dL | WHO Hemoglobin Thresholds |

### Endocrine / Thyroid (1 rule)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| THYROID-TSH-FOLLOWUP | Thyroid Function Follow-up Due | LOW | TSH > 0 (exists) AND TSH last tested > 6 months ago | ATA Guidelines for Hypothyroidism |

### Renal (2 rules)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| CKD-EGFR-LOW | Reduced Kidney Function (eGFR < 45) | HIGH | eGFR > 0 (exists) AND eGFR < 45 | KDIGO CKD Guidelines 2024 |
| CKD-POTASSIUM-HIGH | Elevated Potassium Level | HIGH | Potassium > 5.0 mEq/L | KDIGO Electrolyte Management |

### Respiratory (2 rules)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| RESP-SPO2-LOW | Low Oxygen Saturation | HIGH | SpO2 > 0 (exists) AND SpO2 < 94% | BTS Oxygen Guidelines |
| RESP-SPIROMETRY-DUE | Spirometry Review Due | LOW | FEV1% > 0 (exists) AND spirometry last tested > 12 months ago | GINA Asthma Guidelines 2024 |

### Hepatic (1 rule)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| LIVER-ENZYMES-ELEVATED | Elevated Liver Enzymes | MEDIUM | ALT > 40 OR AST > 40 | ACG Clinical Guidelines for Liver Enzymes |

### Metabolic / Preventive (3 rules)

| Rule ID | Alert Name | Severity | Trigger Condition | Guideline |
|---|---|---|---|---|
| PREDIABETES-SCREEN | Prediabetes Risk -- Fasting Glucose Elevated | MEDIUM | Fasting glucose >= 100 AND < 126 mg/dL | ADA Prediabetes Screening Criteria |
| VITD-DEFICIENCY | Vitamin D Deficiency | LOW | Vitamin D > 0 (exists) AND < 20 ng/mL | Endocrine Society Guidelines |
| OBESITY-BMI | Obesity Detected (BMI >= 30) | MEDIUM | BMI > 0 (exists) AND BMI >= 30 | ICMR Guidelines for Obesity in India |

---

## Document Revision History

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.0.0 | February 2026 | Sendrain Infotech AI Division | Initial System Design Document |

---

*This document describes the ClinicFlow AI system as implemented. All patient data referenced in this system is 100% synthetic. ClinicFlow AI is a clinical workflow support tool and does not provide medical diagnoses.*
