# ClinicFlow AI -- User Guide & Demo Script

**Responsible Clinical Workflow Copilot -- Hybrid AI (LLM + Rule Engine)**

Version 1.0.0 | Last Updated: February 2026

---

## Table of Contents

1. [Quick Start Guide](#1-quick-start-guide)
2. [Dashboard Guide](#2-dashboard-guide)
3. [Demo Script (Happy Path)](#3-demo-script-happy-path)
4. [API Usage Guide](#4-api-usage-guide)
5. [Troubleshooting](#5-troubleshooting)
6. [Synthetic Patient Reference Table](#6-synthetic-patient-reference-table)

---

## 1. Quick Start Guide

### 1.1 Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.10 or higher | Verify with `python --version` |
| pip | Latest | Comes bundled with Python |
| Google Gemini API Key | -- | Required for LLM features (summary, SOAP, education) |
| Web Browser | Any modern browser | For the Streamlit dashboard |

### 1.2 Installation

**Step 1: Clone or download the project**

```bash
cd /path/to/your/workspace
# If using git:
git clone <repository-url>
cd ClinicFlowAI
```

**Step 2: Install Python dependencies**

```bash
pip install -r requirements.txt
```

This installs the following key packages:

- `fastapi` and `uvicorn` -- Backend REST API server
- `streamlit` -- Frontend dashboard
- `google-generativeai` -- Google Gemini LLM integration
- `json-logic-qubit` -- Deterministic rule engine for preventive care alerts
- `python-dotenv` -- Environment variable management
- `requests` -- HTTP client for frontend-to-backend communication
- `pytest` and `httpx` -- Testing framework

### 1.3 Configuration

**Step 1: Create your environment file**

```bash
# Copy the example environment file
cp .env.example .env
```

**Step 2: Add your Google Gemini API key**

Open the `.env` file in any text editor and replace the placeholder with your actual API key:

```dotenv
# Google Gemini API Key (required for LLM features)
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Server Configuration (defaults work out of the box)
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000

# LLM Configuration (defaults are recommended)
LLM_MODEL=gemini-2.0-flash
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=2048
```

> **How to get a Gemini API key:** Visit [Google AI Studio](https://aistudio.google.com/app/apikey), sign in with your Google account, and click "Create API Key."

### 1.4 Starting the System

You need **two terminal windows** running simultaneously.

**Terminal 1 -- Start the FastAPI Backend**

```bash
python run_backend.py
```

You should see output like:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Application startup complete.
```

**Terminal 2 -- Start the Streamlit Frontend Dashboard**

```bash
streamlit run frontend/app.py
```

You should see output like:

```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### 1.5 Accessing the Application

| Interface | URL | Description |
|---|---|---|
| **Dashboard** | [http://localhost:8501](http://localhost:8501) | Streamlit clinical dashboard (primary interface) |
| **API Docs (Swagger)** | [http://localhost:8000/docs](http://localhost:8000/docs) | Interactive API documentation |
| **API Docs (ReDoc)** | [http://localhost:8000/redoc](http://localhost:8000/redoc) | Alternative API documentation |
| **Health Check** | [http://localhost:8000/](http://localhost:8000/) | Backend health status |

> **Important:** Always start the backend (Terminal 1) **before** the frontend (Terminal 2). The dashboard requires the API server to be running.

---

## 2. Dashboard Guide

The ClinicFlow AI dashboard is organized into a **sidebar** for navigation and a **main content area** that changes based on the selected feature.

### 2.1 Sidebar Navigation

The sidebar contains:

- **Patient Selector** -- A dropdown listing all 10 synthetic patients, formatted as `Name (AgeGender) -- PatientID`
- **Feature Selector** -- A radio button group with six features
- **Synthetic Data Notice** -- A reminder that all patient records are synthetic

### 2.2 Patient Overview

**Navigation:** Select a patient from the sidebar dropdown, then click "Patient Overview."

This screen provides a comprehensive view of the selected patient's medical record:

- **Demographics Bar** -- Four metric cards showing Age, Gender, Location, and Patient ID
- **Active Conditions** -- List of all current diagnoses (e.g., Type 2 Diabetes Mellitus, Essential Hypertension)
- **Current Medications** -- Each medication with its name, dosage, and frequency
- **Latest Vitals** -- Blood pressure (systolic/diastolic), heart rate, SpO2, weight, and BMI (if available)
- **Recent Labs** -- All laboratory results with values and how long ago each was tested (in months)
- **Visit History** -- Expandable sections for each past visit showing the date, reason for visit, and clinical notes

**What to look for:**

- Elevated blood pressure values (e.g., 145/92 mmHg for Rajesh Kumar)
- Abnormal lab results (e.g., HbA1c of 7.8% indicating suboptimal diabetes control)
- Trends across visit history (e.g., recurring complaints, escalating symptoms)

### 2.3 Preventive Care Alerts

**Navigation:** Select "Preventive Care Alerts" from the feature selector.

**Engine:** Deterministic rule-based (JSON-Logic). No LLM is involved -- zero hallucination risk.

This screen runs all 18 clinical rules against the selected patient's data and displays triggered alerts:

- **Alert Count** -- Total number of alerts triggered for this patient
- **Alert Cards** -- Each alert is color-coded by severity:
  - **HIGH** (red) -- Requires urgent attention (e.g., elevated BP, uncontrolled diabetes)
  - **MEDIUM** (amber) -- Important but not urgent (e.g., overdue lipid panel, anemia screening)
  - **LOW** (blue) -- Informational reminders (e.g., thyroid follow-up, vitamin D deficiency)
- **Recommendation** -- Each alert includes a specific clinical recommendation
- **Guideline Reference** -- Every alert cites its source guideline (e.g., "ADA Standards of Care 2024 -- Section 6")
- **Engine Disclaimer** -- Confirms this is purely rule-based with no AI interpretation

### 2.4 Clinical Summary

**Navigation:** Select "Clinical Summary" from the feature selector.

**Engine:** LLM-powered (Google Gemini). Output requires human review.

**How to use:**

1. Click the **"Generate Clinical Summary"** button
2. Wait for the AI to analyze the patient record (a spinner indicates processing)
3. Review the structured output:
   - **Confidence Score** -- A badge showing the AI's self-assessed confidence (0-100%), color-coded:
     - Green (80%+) = High confidence
     - Amber (60-79%) = Moderate confidence
     - Red (below 60%) = Low confidence
   - **Confidence Rationale** -- The AI's explanation for the confidence level
   - **Patient Overview** -- A 2-3 sentence summary
   - **Active Problems** -- Enumerated list of each active condition with current status
   - **Key Findings** -- Significant results from vitals and labs
   - **Risk Factors** -- Identified clinical risk factors
   - **Data Gaps** -- Missing or outdated data the clinician should obtain
   - **Medications Review** -- Brief assessment of the current medication regimen
   - **Disclaimer** -- Reminder that AI output requires clinical validation

### 2.5 SOAP Note Generator

**Navigation:** Select "SOAP Note Generator" from the feature selector.

**Engine:** LLM-powered (Google Gemini). Output is editable and requires human review.

**How to use:**

1. *(Optional)* Enter additional consultation notes in the text area (e.g., "Patient reports improved appetite, but still complains of morning dizziness")
2. Click the **"Generate SOAP Note"** button
3. Wait for the AI to generate the note
4. Review and **edit** each section -- all fields are editable text areas:
   - **S -- Subjective**
     - Chief Complaint
     - History of Present Illness
     - Review of Systems
     - Medication Adherence
   - **O -- Objective**
     - Vitals
     - Physical Exam Findings
     - Lab Results with interpretation
   - **A -- Assessment**
     - Problem List (numbered)
     - Clinical Impression (uses "consistent with" language, never "diagnosis is")
   - **P -- Plan**
     - Diagnostic Workup (recommended tests)
     - Therapeutic Changes (medication adjustments to consider)
     - Patient Education points
     - Follow-up timeline

> **Key Design Decision:** Every SOAP section is rendered as an editable text area. This ensures the clinician always has the final say -- the AI generates a draft, and the doctor refines it.

### 2.6 Patient Education

**Navigation:** Select "Patient Education" from the feature selector.

**Engine:** LLM-powered (Google Gemini). Written at a 6th-grade reading level.

**How to use:**

1. Select the desired **language** from the dropdown:
   - English
   - Hindi (Transliterated)
   - Tamil (Transliterated)
2. Click the **"Generate Patient Education Material"** button
3. Review the patient-friendly output:
   - **Greeting** -- Personalized with the patient's name
   - **Simple Summary** -- A warm 3-4 sentence overview in plain language
   - **Your Health Conditions** -- Expandable cards for each condition with:
     - What it means (in simple terms)
     - Why it matters
   - **Your Medicines** -- Expandable cards for each medication with:
     - What it does
     - How to take it
     - Important tips
   - **Daily Health Checklist** -- Actionable lifestyle items as interactive checkboxes (culturally relevant for Indian patients, includes Indian diet examples)
   - **When to See Your Doctor Immediately** -- Warning signs displayed as alert boxes
   - **Next Appointment Reminder** -- Friendly follow-up reminder
   - **Disclaimer** -- Notes this is AI-generated and not medical advice

### 2.7 System Transparency

**Navigation:** Select "System Transparency" from the feature selector.

This screen provides full visibility into how ClinicFlow AI works:

- **Total Clinical Rules** -- Shows the count of all rules in the engine (18 rules)
- **Engine Type** -- Confirms "Deterministic JSON-Logic -- No LLM involvement"
- **Rules by Category** -- Expandable groups showing every rule with its:
  - Severity badge (HIGH / MEDIUM / LOW)
  - Alert name
  - Guideline reference
- **Categories include:** Diabetes, Hypertension, Preventive, Cardiovascular, Renal, Respiratory, Endocrine, Hepatic, Nutritional, Metabolic
- **Architecture Overview** -- A table showing all system components:

  | Component | Technology | Purpose |
  |---|---|---|
  | Rule Engine | JSON-Logic (Python) | Deterministic preventive care alerts |
  | LLM Engine | Google Gemini | Summarization, SOAP notes, patient education |
  | Backend | FastAPI | REST API with Swagger documentation |
  | Frontend | Streamlit | Interactive clinical dashboard |
  | Data | Synthetic JSON | 100% synthetic patient data |

- **Guardrails** -- Six safety principles:
  1. Non-Diagnostic: Never uses "diagnosis is" language
  2. Confidence Scoring: Every LLM output includes a confidence score
  3. Human Review Required: All AI outputs flagged for mandatory clinician review
  4. Deterministic Alerts: Preventive care uses no LLM
  5. Synthetic Data Only: No real patient data
  6. Transparency: All rules and guideline references are publicly visible

---

## 3. Demo Script (Happy Path)

This section provides a step-by-step walkthrough for presenting ClinicFlow AI. Follow these steps in order for the best demonstration flow.

### Pre-Demo Checklist

- [ ] Backend is running (`python run_backend.py` -- confirm "Application startup complete")
- [ ] Frontend is running (`streamlit run frontend/app.py` -- confirm dashboard loads)
- [ ] Browser is open to [http://localhost:8501](http://localhost:8501)
- [ ] GEMINI_API_KEY is configured in `.env` and working
- [ ] Screen is shared / projector is connected (if presenting)

---

### Part A: Primary Patient -- Rajesh Kumar (Diabetes + Hypertension)

#### Step 1: Select the Patient

1. In the **sidebar dropdown**, select: **"Rajesh Kumar (52M) -- SYN-IND-9021"**
2. Point out the sidebar shows patient name, age, gender, and ID at a glance.

> **Talking point:** "We have 10 synthetic Indian patients representing common chronic disease profiles seen in Indian clinical practice."

#### Step 2: Show Patient Overview

1. Click **"Patient Overview"** in the feature selector.
2. Walk through the demographic cards: 52 years old, Male, from Tier-2 Tamil Nadu.
3. Highlight **Active Conditions**: Type 2 Diabetes Mellitus and Essential Hypertension.
4. Point out **Latest Vitals**:
   - **BP: 145/92 mmHg** -- elevated, above the 140/90 target
   - SpO2: 97% -- normal
5. Point out **Latest Labs**:
   - **HbA1c: 7.8%** -- above the 7% target, tested 5 months ago (overdue for quarterly testing)
   - **Lipid panel** -- tested 14 months ago (overdue for annual testing)
6. Expand the most recent **Visit History** entry to show consultation notes about dizziness and irregular medication adherence.

> **Talking point:** "This gives the clinician a complete snapshot of the patient. But now, let us see what the system's rule engine flags automatically."

#### Step 3: Show Preventive Care Alerts

1. Click **"Preventive Care Alerts"** in the feature selector.
2. Wait for alerts to load -- this is instantaneous since it is rule-based.
3. Walk through the triggered alerts:
   - **HIGH: HbA1c Test Overdue** -- Last tested 5 months ago; guidelines say every 3 months for uncontrolled diabetes. References ADA Standards of Care 2024.
   - **HIGH: Blood Pressure Above Target** -- 145/92 exceeds 140/90 threshold. References Indian Hypertension Guidelines III.
   - **MEDIUM: Annual Lipid Panel Overdue** -- Last tested 14 months ago for a 52-year-old patient. References ACC/AHA Cholesterol Guidelines 2018.
4. Point out the **guideline references** on each alert.
5. Highlight the disclaimer: "Deterministic Rule-Based (JSON-Logic). All rules map directly to published clinical guidelines. No AI interpretation involved."

> **Talking point:** "Notice there is zero AI hallucination risk here. Every alert maps to a published guideline. The rule engine is completely deterministic -- same input always produces the same output."

#### Step 4: Generate Clinical Summary

1. Click **"Clinical Summary"** in the feature selector.
2. Click the **"Generate Clinical Summary"** button.
3. Wait for the AI to process (10-20 seconds typically).
4. Point out the **Confidence Score** badge (typically 80-85% for this patient).
5. Walk through:
   - **Patient Overview** -- AI's concise 2-3 sentence summary
   - **Risk Factors** -- The AI identifies cardiovascular risk, poor glycemic control, etc.
   - **Data Gaps** -- The AI flags what is missing (e.g., lipid panel is overdue)
   - **Medications Review** -- Assessment of Metformin and Amlodipine regimen
6. Scroll to the **disclaimer** at the bottom.

> **Talking point:** "The AI provides a clinically structured summary that would normally take a doctor 5-10 minutes to compose. The confidence score tells the clinician how much to trust this output. And the disclaimer reminds everyone this requires human review."

#### Step 5: Generate SOAP Note

1. Click **"SOAP Note Generator"** in the feature selector.
2. *(Optional but recommended for demo)* Type in the additional notes field:
   ```
   Patient reports skipping evening Metformin dose frequently. Complains of dizziness when standing up quickly.
   ```
3. Click the **"Generate SOAP Note"** button.
4. Walk through each section:
   - **S (Subjective)** -- Shows chief complaint, HPI, review of systems, medication adherence
   - **O (Objective)** -- Formatted vitals, lab results with interpretation
   - **A (Assessment)** -- Numbered problem list, clinical impression using "consistent with" language
   - **P (Plan)** -- Diagnostic workup, therapeutic changes, patient education points, follow-up timeline
5. **Click into any text area** and make an edit to demonstrate the fields are fully editable.

> **Talking point:** "This is a draft, not a final document. The doctor can edit every field. This saves 5-10 minutes per patient encounter -- the AI does the heavy lifting of structuring the note, and the doctor reviews and adjusts."

#### Step 6: Generate Patient Education

1. Click **"Patient Education"** in the feature selector.
2. Select **"English"** from the language dropdown.
3. Click the **"Generate Patient Education Material"** button.
4. Walk through:
   - The **greeting** using the patient's name
   - The **simple summary** in warm, jargon-free language
   - **Conditions explained** -- expand "Type 2 Diabetes Mellitus" to show the plain-language explanation
   - **Medication guide** -- expand a medication to show simple instructions
   - **Daily Health Checklist** -- point out the interactive checkboxes with culturally relevant Indian diet tips
   - **Warning signs** -- when to see the doctor immediately
5. *(Optional)* Switch language to **"Hindi (Transliterated)"** and regenerate to show multilingual support.

> **Talking point:** "This bridges the health literacy gap. Many patients in India have limited health literacy. This feature produces a take-home summary that a patient or their family can actually understand. It even includes Indian diet recommendations."

#### Step 7: Show System Transparency

1. Click **"System Transparency"** in the feature selector.
2. Point out: **18 total clinical rules**, engine type is "Deterministic JSON-Logic."
3. Expand a few categories:
   - **Diabetes** (3 rules) -- show HbA1c overdue, uncontrolled diabetes, renal screening
   - **Hypertension** (1 rule) -- show BP above target
   - **Renal** (2 rules) -- show eGFR and potassium rules
4. Scroll to the **Architecture Overview** table.
5. Walk through the **Guardrails** list.

> **Talking point:** "Full transparency. Every rule is visible. Every guideline is cited. This is critical for responsible AI in healthcare -- the system is not a black box."

---

### Part B: Second Patient -- Mohammed Ansari (COPD + Diabetes + CAD)

To demonstrate how alerts differ based on patient profile, repeat the key steps with a more complex patient.

#### Step 1: Select the Patient

1. Switch to **"Mohammed Ansari (65M) -- SYN-IND-9023"** in the sidebar dropdown.
2. Note: This patient has **three** active conditions -- COPD, Type 2 Diabetes, and Coronary Artery Disease.

#### Step 2: Show Patient Overview

1. Click **"Patient Overview"**.
2. Highlight:
   - **SpO2: 92%** -- borderline low, concerning for COPD patient
   - **HbA1c: 8.2%** -- uncontrolled diabetes (above 8% threshold)
   - **HbA1c tested 7 months ago** -- significantly overdue
   - **Four medications** including Tiotropium Inhaler, Metformin, Aspirin, and Atorvastatin
3. Expand the latest visit: "Breathlessness worsening over 2 weeks."

> **Talking point:** "This is a much more complex patient -- older, multi-morbid, with an acute complaint. Let us see how the system handles this differently."

#### Step 3: Show Preventive Care Alerts

1. Click **"Preventive Care Alerts"**.
2. Walk through the triggered alerts -- you should see **more alerts** than Rajesh Kumar:
   - **HIGH: HbA1c Test Overdue** -- 7 months since last test
   - **HIGH: Uncontrolled Diabetes (HbA1c > 8%)** -- HbA1c is 8.2%
   - **HIGH: Low Oxygen Saturation** -- SpO2 of 92% is below the 94% threshold
   - **MEDIUM: Annual Renal Screening Due** -- Diabetic patient with elevated creatinine
   - Additional alerts may fire depending on data completeness

> **Talking point:** "Notice how different this patient's alert profile is. The system correctly flags the low SpO2 -- critical for a COPD patient -- and catches the uncontrolled diabetes. Same rule engine, different patient, completely different clinical alerts."

#### Step 4: Generate Clinical Summary

1. Click **"Clinical Summary"** and generate.
2. Note how the summary highlights the respiratory concerns, cardiovascular history, and multi-drug regimen.
3. The confidence score may differ from Rajesh Kumar's based on data completeness.

#### Step 5: Generate SOAP Note

1. Click **"SOAP Note Generator"** and generate.
2. Point out that the SOAP note appropriately emphasizes the respiratory complaint and multi-system assessment.

> **Talking point:** "Two different patients, two completely different clinical outputs. The system adapts to each patient's unique profile. And every output is editable and requires human review."

---

### Demo Closing Points

Summarize the key differentiators:

1. **Hybrid Architecture** -- Rule engine for safety-critical alerts (no hallucination), LLM for narrative generation (with confidence scoring)
2. **Responsible AI** -- Non-diagnostic language, mandatory human review, full transparency
3. **Indian Context** -- Synthetic patients reflect Indian clinical profiles; diet and lifestyle advice is culturally relevant
4. **Time Savings** -- Automates clinical summary writing, SOAP note drafting, and patient education material generation
5. **Transparency** -- All 18 rules with guideline citations are visible to anyone

---

## 4. API Usage Guide

The ClinicFlow AI backend exposes a RESTful API that can be used independently of the Streamlit dashboard. All endpoints are documented at `http://localhost:8000/docs` (Swagger UI).

### 4.1 Health Check

Verify the backend is running:

```bash
curl http://localhost:8000/
```

**Expected Response:**

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "disclaimer": "DISCLAIMER: This is an AI-generated summary for clinical workflow support only..."
}
```

### 4.2 List All Patients

Retrieve a summary list of all 10 synthetic patients:

```bash
curl http://localhost:8000/api/patients
```

**Expected Response:**

```json
{
  "patients": [
    {
      "patient_id": "SYN-IND-9021",
      "name": "Rajesh Kumar",
      "age": 52,
      "gender": "Male",
      "location": "Tier-2, Tamil Nadu",
      "conditions": ["Type 2 Diabetes Mellitus", "Essential Hypertension"]
    },
    ...
  ],
  "total": 10,
  "data_type": "SYNTHETIC — No real patient data"
}
```

### 4.3 Get a Specific Patient

Retrieve the full record for a single patient:

```bash
curl http://localhost:8000/api/patients/SYN-IND-9021
```

**Expected Response:** Full patient record including demographics, conditions, medications, vitals, labs, and visit history.

### 4.4 Get Preventive Care Alerts

Run the rule engine for a specific patient:

```bash
curl http://localhost:8000/api/patients/SYN-IND-9021/alerts
```

**Expected Response:**

```json
{
  "patient_id": "SYN-IND-9021",
  "patient_name": "Rajesh Kumar",
  "alerts": [
    {
      "id": "DM-HBA1C-OVERDUE",
      "category": "Diabetes",
      "alert_name": "HbA1c Test Overdue",
      "severity": "HIGH",
      "recommendation": "Order HbA1c test. Guidelines recommend quarterly testing for uncontrolled diabetes (HbA1c > 7%).",
      "guideline_ref": "ADA Standards of Care 2024 — Section 6"
    },
    {
      "id": "HTN-BP-ELEVATED",
      "category": "Hypertension",
      "alert_name": "Blood Pressure Above Target",
      "severity": "HIGH",
      "recommendation": "BP exceeds 140/90 mmHg. Review antihypertensive medication dosage and adherence.",
      "guideline_ref": "Indian Hypertension Guidelines III (IHG-III)"
    },
    {
      "id": "LIPID-ANNUAL-DUE",
      "category": "Preventive",
      "alert_name": "Annual Lipid Panel Overdue",
      "severity": "MEDIUM",
      "recommendation": "Fasting lipid panel recommended annually for patients aged 40+ years.",
      "guideline_ref": "ACC/AHA Cholesterol Guidelines 2018"
    }
  ],
  "total_alerts": 3,
  "engine": "RULE-BASED (Deterministic — No LLM)",
  "note": "All alerts are based on standard clinical guidelines. No AI hallucination risk."
}
```

### 4.5 Generate Clinical Summary

Generate an AI-powered clinical case summary:

```bash
curl http://localhost:8000/api/patients/SYN-IND-9021/summary
```

**Expected Response:**

```json
{
  "patient_id": "SYN-IND-9021",
  "patient_name": "Rajesh Kumar",
  "summary": {
    "patient_overview": "52-year-old male with Type 2 Diabetes and Hypertension...",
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

> **Note:** This endpoint may take 10-30 seconds to respond as it calls the Gemini LLM.

### 4.6 Generate SOAP Note

Generate an AI-powered SOAP note (POST request with JSON body):

```bash
curl -X POST http://localhost:8000/api/patients/soap \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "SYN-IND-9021",
    "consultation_notes": "Patient reports skipping evening Metformin dose. Complains of morning dizziness."
  }'
```

**Expected Response:**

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

**Parameters:**

| Field | Type | Required | Description |
|---|---|---|---|
| `patient_id` | string | Yes | The synthetic patient ID (e.g., `SYN-IND-9021`) |
| `consultation_notes` | string | No | Additional notes from the current consultation |

### 4.7 Generate Patient Education

Generate patient-friendly health education material (POST request with JSON body):

```bash
curl -X POST http://localhost:8000/api/patients/education \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "SYN-IND-9021",
    "language": "English"
  }'
```

**Expected Response:**

```json
{
  "patient_id": "SYN-IND-9021",
  "patient_name": "Rajesh Kumar",
  "education": {
    "patient_name": "Rajesh Kumar",
    "simple_summary": "...",
    "conditions_explained": [
      {
        "condition": "Type 2 Diabetes",
        "simple_explanation": "...",
        "why_it_matters": "..."
      }
    ],
    "medication_guide": [
      {
        "medicine": "Metformin",
        "purpose": "...",
        "how_to_take": "...",
        "important_tips": "..."
      }
    ],
    "lifestyle_checklist": ["..."],
    "warning_signs": ["..."],
    "next_appointment_reminder": "...",
    "disclaimer": "..."
  },
  "language": "English",
  "engine": "LLM (Google Gemini)"
}
```

**Parameters:**

| Field | Type | Required | Description |
|---|---|---|---|
| `patient_id` | string | Yes | The synthetic patient ID (e.g., `SYN-IND-9021`) |
| `language` | string | No | Target language. Default: `"English"`. Options: `"English"`, `"Hindi (Transliterated)"`, `"Tamil (Transliterated)"` |

### 4.8 Get System Rules

Retrieve metadata about all clinical rules in the engine (for transparency):

```bash
curl http://localhost:8000/api/system/rules
```

**Expected Response:**

```json
{
  "total_rules": 18,
  "rules": [
    {
      "id": "DM-HBA1C-OVERDUE",
      "category": "Diabetes",
      "alert_name": "HbA1c Test Overdue",
      "severity": "HIGH",
      "guideline_ref": "ADA Standards of Care 2024 — Section 6"
    },
    ...
  ],
  "engine_type": "Deterministic JSON-Logic — No LLM involvement"
}
```

---

## 5. Troubleshooting

### 5.1 "Cannot connect to backend"

**Symptom:** The Streamlit dashboard shows a red error: "Cannot connect to backend. Please start the API server."

**Cause:** The FastAPI backend is not running or is not reachable.

**Solution:**
1. Open a terminal and run:
   ```bash
   python run_backend.py
   ```
2. Wait until you see `Application startup complete` in the output.
3. Verify the backend is accessible:
   ```bash
   curl http://localhost:8000/
   ```
4. Refresh the Streamlit dashboard.

> **Note:** The backend must be started **before** the frontend. If you restart the backend, refresh the Streamlit page in your browser.

### 5.2 "LLM Error" or AI Features Not Working

**Symptom:** Clicking "Generate Clinical Summary," "Generate SOAP Note," or "Generate Patient Education Material" produces an error message.

**Cause:** The Google Gemini API key is missing, invalid, or has exceeded its quota.

**Solution:**
1. Verify your `.env` file exists in the project root and contains a valid key:
   ```dotenv
   GEMINI_API_KEY=your_actual_key_here
   ```
2. Ensure the key is **not** the placeholder `your_gemini_api_key_here`.
3. Test the key by visiting [Google AI Studio](https://aistudio.google.com/) and verifying your account.
4. If you recently created the key, wait 1-2 minutes for it to become active.
5. **Restart the backend** after changing the `.env` file:
   ```bash
   # Stop the running backend (Ctrl+C) then:
   python run_backend.py
   ```

> **Note:** The rule-based Preventive Care Alerts do **not** require a Gemini API key. They will work even without one configured.

### 5.3 "Patient not found" (404 Error)

**Symptom:** API requests return `{"detail": "Patient SYN-IND-XXXX not found"}`.

**Cause:** The patient ID is invalid or does not exist in the synthetic dataset.

**Solution:**
1. Use a valid patient ID from the dataset. You can list all valid IDs with:
   ```bash
   curl http://localhost:8000/api/patients
   ```
2. Valid patient IDs range from `SYN-IND-9021` to `SYN-IND-9030`.
3. Ensure you are using the exact format (uppercase, with hyphens).

### 5.4 Streamlit Not Starting

**Symptom:** Running `streamlit run frontend/app.py` produces an error.

**Solution:**
1. Verify Streamlit is installed:
   ```bash
   pip install streamlit
   ```
2. Ensure you are running the command from the project root directory:
   ```bash
   cd /path/to/ClinicFlowAI
   streamlit run frontend/app.py
   ```
3. If port 8501 is in use, specify a different port:
   ```bash
   streamlit run frontend/app.py --server.port 8502
   ```

### 5.5 Slow LLM Responses

**Symptom:** AI-powered features (summary, SOAP, education) take a long time or time out.

**Cause:** Network latency to Google Gemini API or rate limiting.

**Solution:**
1. The frontend has a 120-second timeout for POST requests and a 60-second timeout for GET requests. If you consistently see timeouts, check your internet connection.
2. If you are hitting API rate limits, wait a few minutes between requests.
3. You can adjust the LLM model in `.env`:
   ```dotenv
   LLM_MODEL=gemini-2.0-flash
   ```
   The `flash` model is faster. Switching to a non-flash model may increase quality but also increase latency.

### 5.6 Dependencies Installation Failure

**Symptom:** `pip install -r requirements.txt` fails.

**Solution:**
1. Ensure Python 3.10+ is installed:
   ```bash
   python --version
   ```
2. Try upgrading pip:
   ```bash
   pip install --upgrade pip
   ```
3. If a specific package fails, install it individually:
   ```bash
   pip install fastapi uvicorn streamlit google-generativeai json-logic-qubit python-dotenv
   ```

---

## 6. Synthetic Patient Reference Table

All 10 patients in the ClinicFlow AI dataset are **entirely synthetic**. No real patient data is used.

| # | Patient ID | Name | Age | Gender | Location | Active Conditions |
|---|---|---|---|---|---|---|
| 1 | SYN-IND-9021 | Rajesh Kumar | 52 | Male | Tier-2, Tamil Nadu | Type 2 Diabetes Mellitus, Essential Hypertension |
| 2 | SYN-IND-9022 | Priya Sharma | 34 | Female | Tier-3, Madhya Pradesh | Iron Deficiency Anemia, Hypothyroidism |
| 3 | SYN-IND-9023 | Mohammed Ansari | 65 | Male | Tier-2, Uttar Pradesh | COPD, Type 2 Diabetes Mellitus, Coronary Artery Disease |
| 4 | SYN-IND-9024 | Lakshmi Devi | 45 | Female | Rural, Rajasthan | Rheumatoid Arthritis, Vitamin D Deficiency |
| 5 | SYN-IND-9025 | Arjun Reddy | 28 | Male | Tier-1, Telangana | Asthma (Moderate Persistent), Allergic Rhinitis |
| 6 | SYN-IND-9026 | Sunita Patel | 60 | Female | Tier-2, Gujarat | Osteoporosis, Type 2 Diabetes Mellitus, Essential Hypertension |
| 7 | SYN-IND-9027 | Vikram Singh | 42 | Male | Tier-2, Punjab | NAFLD, Obesity, Dyslipidemia |
| 8 | SYN-IND-9028 | Anjali Nair | 38 | Female | Tier-1, Kerala | PCOS, Insulin Resistance, Anxiety Disorder |
| 9 | SYN-IND-9029 | Ramesh Iyer | 70 | Male | Tier-2, Karnataka | CKD (Stage 3), Type 2 Diabetes Mellitus, Essential Hypertension, BPH |
| 10 | SYN-IND-9030 | Deepa Mukherjee | 48 | Female | Tier-1, West Bengal | Major Depressive Disorder, Migraine with Aura, Essential Hypertension |

### Recommended Demo Patients

| Patient | Why This Patient Is Good for Demo |
|---|---|
| **Rajesh Kumar** (SYN-IND-9021) | Classic diabetes + hypertension case. Elevated BP and HbA1c trigger clear, relatable alerts. Best first demo patient. |
| **Mohammed Ansari** (SYN-IND-9023) | Complex multi-morbid patient (COPD + Diabetes + CAD). Low SpO2 and uncontrolled diabetes generate multiple high-severity alerts. Shows how the system handles complexity. |
| **Ramesh Iyer** (SYN-IND-9029) | CKD patient with 4 conditions. Triggers renal-specific alerts (eGFR < 45, elevated potassium). Demonstrates the breadth of rule coverage. |
| **Vikram Singh** (SYN-IND-9027) | NAFLD + Obesity + Dyslipidemia. Triggers liver enzyme, obesity BMI, LDL, and prediabetes alerts. Good for metabolic syndrome discussion. |
| **Priya Sharma** (SYN-IND-9022) | Young female with anemia + hypothyroidism. Triggers anemia and thyroid follow-up rules. Shows gender-specific rule logic. |

---

## Appendix: Clinical Rule Reference

The following 18 rules are implemented in the deterministic rule engine. Each rule uses JSON-Logic and is evaluated against flattened patient data.

| Rule ID | Category | Alert Name | Severity | Guideline Reference |
|---|---|---|---|---|
| DM-HBA1C-OVERDUE | Diabetes | HbA1c Test Overdue | HIGH | ADA Standards of Care 2024 -- Section 6 |
| DM-HBA1C-UNCONTROLLED | Diabetes | Uncontrolled Diabetes (HbA1c > 8%) | HIGH | ADA Standards of Care 2024 -- Section 9 |
| DM-RENAL-SCREEN | Diabetes | Annual Renal Screening Due | MEDIUM | KDIGO 2024 Guidelines |
| HTN-BP-ELEVATED | Hypertension | Blood Pressure Above Target | HIGH | Indian Hypertension Guidelines III (IHG-III) |
| LIPID-ANNUAL-DUE | Preventive | Annual Lipid Panel Overdue | MEDIUM | ACC/AHA Cholesterol Guidelines 2018 |
| LIPID-LDL-HIGH | Cardiovascular | LDL Cholesterol Elevated | MEDIUM | ACC/AHA 2018 |
| ANEMIA-FEMALE | Preventive | Anemia Screening Recommended | MEDIUM | WHO Hemoglobin Thresholds for Anemia |
| ANEMIA-MALE | Preventive | Anemia Detected in Male Patient | MEDIUM | WHO Hemoglobin Thresholds for Anemia |
| THYROID-TSH-FOLLOWUP | Endocrine | Thyroid Function Follow-up Due | LOW | ATA Guidelines for Hypothyroidism |
| CKD-EGFR-LOW | Renal | Reduced Kidney Function (eGFR < 45) | HIGH | KDIGO CKD Guidelines 2024 |
| CKD-POTASSIUM-HIGH | Renal | Elevated Potassium Level | HIGH | KDIGO Electrolyte Management |
| RESP-SPO2-LOW | Respiratory | Low Oxygen Saturation | HIGH | BTS Oxygen Guidelines |
| RESP-SPIROMETRY-DUE | Respiratory | Spirometry Review Due | LOW | GINA Asthma Guidelines 2024 |
| LIVER-ENZYMES-ELEVATED | Hepatic | Elevated Liver Enzymes | MEDIUM | ACG Clinical Guidelines for Liver Enzymes |
| PREDIABETES-SCREEN | Preventive | Prediabetes Risk -- Fasting Glucose Elevated | MEDIUM | ADA Prediabetes Screening Criteria |
| VITD-DEFICIENCY | Nutritional | Vitamin D Deficiency | LOW | Endocrine Society Guidelines |
| OBESITY-BMI | Metabolic | Obesity Detected (BMI >= 30) | MEDIUM | ICMR Guidelines for Obesity in India |

> **Note:** Rule ANEMIA-MALE and ANEMIA-FEMALE use different hemoglobin thresholds per WHO guidelines (13 g/dL for males, 12 g/dL for females).

---

*ClinicFlow AI -- Built for responsible clinical workflow support. All outputs require human review.*
