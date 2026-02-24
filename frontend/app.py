"""ClinicFlow AI - Streamlit Frontend Dashboard

A comprehensive clinical workflow dashboard providing:
- Patient selection and overview
- Preventive care alerts (Rule Engine)
- Clinical case summarization (LLM)
- SOAP note generation (LLM)
- Patient education material (LLM)
"""

import streamlit as st
import requests
import json

# ─── Configuration ─────────────────────────────────────────────────────────────

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ClinicFlow AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #1B4F72;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #5D6D7E;
        margin-bottom: 2rem;
    }
    .alert-high {
        background-color: #FDEDEC;
        border-left: 4px solid #E74C3C;
        padding: 12px 16px;
        margin: 8px 0;
        border-radius: 4px;
    }
    .alert-medium {
        background-color: #FEF9E7;
        border-left: 4px solid #F39C12;
        padding: 12px 16px;
        margin: 8px 0;
        border-radius: 4px;
    }
    .alert-low {
        background-color: #EBF5FB;
        border-left: 4px solid #3498DB;
        padding: 12px 16px;
        margin: 8px 0;
        border-radius: 4px;
    }
    .confidence-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .disclaimer-box {
        background-color: #F8F9FA;
        border: 1px solid #DEE2E6;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 0.85rem;
        color: #6C757D;
        margin-top: 16px;
    }
    .soap-section {
        background-color: #FFFFFF;
        border: 1px solid #E5E8EB;
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
    }
    .metric-card {
        background-color: #F0F8FF;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


# ─── Helper Functions ──────────────────────────────────────────────────────────

def api_get(endpoint: str):
    """Make a GET request to the backend API."""
    try:
        resp = requests.get(f"{API_BASE}{endpoint}", timeout=60)
        resp.raise_for_status()
        return resp.json()
    except requests.ConnectionError:
        st.error("Cannot connect to backend. Please start the API server: `python run_backend.py`")
        return None
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

def api_post(endpoint: str, data: dict):
    """Make a POST request to the backend API."""
    try:
        resp = requests.post(f"{API_BASE}{endpoint}", json=data, timeout=120)
        resp.raise_for_status()
        return resp.json()
    except requests.ConnectionError:
        st.error("Cannot connect to backend. Please start the API server: `python run_backend.py`")
        return None
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

def render_severity_badge(severity: str) -> str:
    colors = {"HIGH": "#E74C3C", "MEDIUM": "#F39C12", "LOW": "#3498DB"}
    color = colors.get(severity, "#6C757D")
    return f'<span style="background-color:{color};color:white;padding:2px 10px;border-radius:10px;font-size:0.8rem;font-weight:600;">{severity}</span>'

def render_confidence(score: float):
    if score >= 0.8:
        color = "#27AE60"
        label = "High"
    elif score >= 0.6:
        color = "#F39C12"
        label = "Moderate"
    else:
        color = "#E74C3C"
        label = "Low"
    st.markdown(
        f'<span class="confidence-badge" style="background-color:{color};color:white;">Confidence: {score:.0%} ({label})</span>',
        unsafe_allow_html=True,
    )


# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🏥 ClinicFlow AI")
    st.markdown("*Responsible Clinical Workflow Copilot*")
    st.divider()

    # Load patients
    patients_data = api_get("/api/patients")
    if patients_data:
        patients = patients_data["patients"]
        patient_options = {
            f"{p['name']} ({p['age']}{p['gender'][0]}) — {p['patient_id']}": p["patient_id"]
            for p in patients
        }

        selected_label = st.selectbox("Select Patient", list(patient_options.keys()))
        selected_patient_id = patient_options[selected_label]

        st.divider()
        st.markdown("### Features")
        feature = st.radio(
            "Select Feature",
            [
                "📋 Patient Overview",
                "🔔 Preventive Care Alerts",
                "📝 Clinical Summary",
                "📄 SOAP Note Generator",
                "💬 Patient Education",
                "⚙️ System Transparency",
            ],
        )
    else:
        st.warning("Backend not available")
        selected_patient_id = None
        feature = None

    st.divider()
    st.markdown(
        '<div class="disclaimer-box">'
        "<strong>Synthetic Data Only</strong><br>"
        "All patient records are synthetic. No real PHI is used."
        "</div>",
        unsafe_allow_html=True,
    )


# ─── Main Content ─────────────────────────────────────────────────────────────

st.markdown('<div class="main-header">🏥 ClinicFlow AI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Responsible Clinical Workflow Copilot — Hybrid AI (LLM + Rule Engine)</div>',
    unsafe_allow_html=True,
)

if selected_patient_id and feature:

    # ── Patient Overview ───────────────────────────────────────────────────
    if feature == "📋 Patient Overview":
        data = api_get(f"/api/patients/{selected_patient_id}")
        if data:
            patient = data["patient"]
            demo = patient["demographics"]

            st.subheader(f"Patient: {demo['name']}")

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Age", f"{demo['age']} years")
            col2.metric("Gender", demo["gender"])
            col3.metric("Location", demo["location"])
            col4.metric("Patient ID", patient["patient_id"])

            st.divider()

            col_left, col_right = st.columns(2)

            with col_left:
                st.markdown("#### Active Conditions")
                for cond in patient["active_conditions"]:
                    st.markdown(f"- {cond}")

                st.markdown("#### Current Medications")
                for med in patient["current_medications"]:
                    st.markdown(f"- **{med['name']}** {med['dosage']} — {med['frequency']}")

            with col_right:
                st.markdown("#### Latest Vitals")
                vitals = patient["latest_vitals"]
                st.markdown(f"- **BP:** {vitals.get('bp_systolic', 'N/A')}/{vitals.get('bp_diastolic', 'N/A')} mmHg")
                st.markdown(f"- **Heart Rate:** {vitals.get('heart_rate', 'N/A')} bpm")
                st.markdown(f"- **SpO2:** {vitals.get('spo2', 'N/A')}%")
                st.markdown(f"- **Weight:** {vitals.get('weight_kg', 'N/A')} kg")
                if vitals.get("bmi"):
                    st.markdown(f"- **BMI:** {vitals['bmi']}")

                st.markdown("#### Recent Labs")
                labs = patient["latest_labs"]
                for lab_name, lab_data in labs.items():
                    if isinstance(lab_data, dict):
                        value = lab_data.get("value", lab_data)
                        months = lab_data.get("last_tested_months_ago", "?")
                        if isinstance(value, dict):
                            details = ", ".join(f"{k}: {v}" for k, v in value.items() if k != "last_tested_months_ago")
                            st.markdown(f"- **{lab_name.replace('_', ' ').title()}:** {details} *(tested {months}mo ago)*")
                        else:
                            st.markdown(f"- **{lab_name.replace('_', ' ').title()}:** {value} *(tested {months}mo ago)*")

            st.divider()
            st.markdown("#### Visit History")
            for visit in patient.get("visit_history", []):
                with st.expander(f"{visit['date']} — {visit['reason']}"):
                    st.write(visit["notes"])

    # ── Preventive Care Alerts ──────────────────────────────────────────────
    elif feature == "🔔 Preventive Care Alerts":
        st.subheader("🔔 Preventive Care Alerts")
        st.caption("Powered by Rule-Based Engine (Deterministic — No LLM, No Hallucination)")

        with st.spinner("Running clinical rules..."):
            data = api_get(f"/api/patients/{selected_patient_id}/alerts")

        if data:
            alerts = data["alerts"]
            st.markdown(f"**{data['total_alerts']} alert(s)** triggered for **{data['patient_name']}**")
            st.divider()

            if not alerts:
                st.success("No preventive care gaps identified. All guidelines met.")
            else:
                for alert in alerts:
                    css_class = f"alert-{alert['severity'].lower()}"
                    st.markdown(
                        f'<div class="{css_class}">'
                        f'{render_severity_badge(alert["severity"])} '
                        f'<strong>{alert["alert_name"]}</strong> ({alert["category"]})<br>'
                        f'{alert["recommendation"]}<br>'
                        f'<em style="color:#888;font-size:0.8rem;">Ref: {alert["guideline_ref"]}</em>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

            st.markdown(
                '<div class="disclaimer-box">'
                "<strong>Engine:</strong> Deterministic Rule-Based (JSON-Logic). "
                "All rules map directly to published clinical guidelines. No AI interpretation involved."
                "</div>",
                unsafe_allow_html=True,
            )

    # ── Clinical Summary ────────────────────────────────────────────────────
    elif feature == "📝 Clinical Summary":
        st.subheader("📝 Clinical Case Summary")
        st.caption("Powered by LLM (Google Gemini) — Requires Human Review")

        if st.button("Generate Clinical Summary", type="primary"):
            with st.spinner("AI is analyzing patient record..."):
                data = api_get(f"/api/patients/{selected_patient_id}/summary")

            if data and "summary" in data:
                summary = data["summary"]

                if "error" in summary:
                    st.error(f"LLM Error: {summary['error']}")
                else:
                    if summary.get("confidence_score"):
                        render_confidence(summary["confidence_score"])
                        if summary.get("confidence_rationale"):
                            st.caption(summary["confidence_rationale"])

                    st.divider()

                    st.markdown("#### Patient Overview")
                    st.write(summary.get("patient_overview", "N/A"))

                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("#### Active Problems")
                        for prob in summary.get("active_problems", []):
                            st.markdown(f"- {prob}")

                        st.markdown("#### Risk Factors")
                        for risk in summary.get("risk_factors", []):
                            st.markdown(f"- ⚠️ {risk}")

                    with col2:
                        st.markdown("#### Key Findings")
                        for finding in summary.get("key_findings", []):
                            st.markdown(f"- {finding}")

                        st.markdown("#### Data Gaps")
                        for gap in summary.get("data_gaps", []):
                            st.markdown(f"- ❓ {gap}")

                    st.markdown("#### Medications Review")
                    st.write(summary.get("medications_review", "N/A"))

                    st.markdown(
                        f'<div class="disclaimer-box">{summary.get("disclaimer", "")}</div>',
                        unsafe_allow_html=True,
                    )

    # ── SOAP Note Generator ─────────────────────────────────────────────────
    elif feature == "📄 SOAP Note Generator":
        st.subheader("📄 SOAP Note Generator")
        st.caption("Powered by LLM (Google Gemini) — Editable, Requires Human Review")

        consultation_notes = st.text_area(
            "Additional Consultation Notes (optional)",
            placeholder="Enter any additional notes from the current consultation...",
            height=100,
        )

        if st.button("Generate SOAP Note", type="primary"):
            with st.spinner("AI is generating SOAP note..."):
                data = api_post(
                    "/api/patients/soap",
                    {"patient_id": selected_patient_id, "consultation_notes": consultation_notes},
                )

            if data and "soap_note" in data:
                soap = data["soap_note"]

                if "error" in soap:
                    st.error(f"LLM Error: {soap['error']}")
                else:
                    if soap.get("confidence_score"):
                        render_confidence(soap["confidence_score"])

                    st.divider()

                    # Subjective
                    with st.expander("**S — Subjective**", expanded=True):
                        subj = soap.get("subjective", {})
                        if isinstance(subj, dict):
                            st.text_area("Chief Complaint", subj.get("chief_complaint", ""), key="s_cc")
                            st.text_area("History of Present Illness", subj.get("history_of_present_illness", ""), key="s_hpi")
                            st.text_area("Review of Systems", subj.get("review_of_systems", ""), key="s_ros")
                            st.text_area("Medication Adherence", subj.get("medication_adherence", ""), key="s_med")
                        else:
                            st.text_area("Subjective", str(subj), key="s_all")

                    # Objective
                    with st.expander("**O — Objective**", expanded=True):
                        obj = soap.get("objective", {})
                        if isinstance(obj, dict):
                            st.text_area("Vitals", obj.get("vitals", ""), key="o_vitals")
                            st.text_area("Physical Exam", obj.get("physical_exam_findings", ""), key="o_pe")
                            st.text_area("Lab Results", obj.get("lab_results", ""), key="o_labs")
                        else:
                            st.text_area("Objective", str(obj), key="o_all")

                    # Assessment
                    with st.expander("**A — Assessment**", expanded=True):
                        assess = soap.get("assessment", {})
                        if isinstance(assess, dict):
                            problems = assess.get("problem_list", [])
                            st.text_area("Problem List", "\n".join(problems) if isinstance(problems, list) else str(problems), key="a_problems")
                            st.text_area("Clinical Impression", assess.get("clinical_impression", ""), key="a_impression")
                        else:
                            st.text_area("Assessment", str(assess), key="a_all")

                    # Plan
                    with st.expander("**P — Plan**", expanded=True):
                        plan = soap.get("plan", {})
                        if isinstance(plan, dict):
                            dx = plan.get("diagnostic_workup", [])
                            st.text_area("Diagnostic Workup", "\n".join(dx) if isinstance(dx, list) else str(dx), key="p_dx")
                            tx = plan.get("therapeutic_changes", [])
                            st.text_area("Therapeutic Changes", "\n".join(tx) if isinstance(tx, list) else str(tx), key="p_tx")
                            edu = plan.get("patient_education", [])
                            st.text_area("Patient Education", "\n".join(edu) if isinstance(edu, list) else str(edu), key="p_edu")
                            st.text_area("Follow-up", plan.get("follow_up", ""), key="p_fu")
                        else:
                            st.text_area("Plan", str(plan), key="p_all")

                    st.markdown(
                        f'<div class="disclaimer-box">{soap.get("disclaimer", "")}</div>',
                        unsafe_allow_html=True,
                    )

    # ── Patient Education ───────────────────────────────────────────────────
    elif feature == "💬 Patient Education":
        st.subheader("💬 Patient Education Simplifier")
        st.caption("Converts medical information into simple, patient-friendly language")

        language = st.selectbox("Language", ["English", "Hindi (Transliterated)", "Tamil (Transliterated)"])

        if st.button("Generate Patient Education Material", type="primary"):
            with st.spinner("Creating patient-friendly summary..."):
                data = api_post(
                    "/api/patients/education",
                    {"patient_id": selected_patient_id, "language": language},
                )

            if data and "education" in data:
                edu = data["education"]

                if "error" in edu:
                    st.error(f"LLM Error: {edu['error']}")
                else:
                    st.markdown(f"### Hello, {edu.get('patient_name', 'Patient')}!")
                    st.write(edu.get("simple_summary", ""))

                    st.divider()

                    # Conditions explained
                    st.markdown("#### Your Health Conditions")
                    for cond in edu.get("conditions_explained", []):
                        with st.expander(f"**{cond.get('condition', '')}**"):
                            st.write(f"**What it means:** {cond.get('simple_explanation', '')}")
                            st.write(f"**Why it matters:** {cond.get('why_it_matters', '')}")

                    # Medication guide
                    st.markdown("#### Your Medicines")
                    for med in edu.get("medication_guide", []):
                        with st.expander(f"💊 {med.get('medicine', '')}"):
                            st.write(f"**What it does:** {med.get('purpose', '')}")
                            st.write(f"**How to take it:** {med.get('how_to_take', '')}")
                            st.write(f"**Important:** {med.get('important_tips', '')}")

                    # Lifestyle checklist
                    st.markdown("#### Daily Health Checklist")
                    for item in edu.get("lifestyle_checklist", []):
                        st.checkbox(item, key=f"lc_{item[:20]}")

                    # Warning signs
                    st.markdown("#### When to See Your Doctor Immediately")
                    for warning in edu.get("warning_signs", []):
                        st.warning(warning)

                    # Follow-up
                    if edu.get("next_appointment_reminder"):
                        st.info(f"📅 {edu['next_appointment_reminder']}")

                    st.markdown(
                        f'<div class="disclaimer-box">{edu.get("disclaimer", "")}</div>',
                        unsafe_allow_html=True,
                    )

    # ── System Transparency ─────────────────────────────────────────────────
    elif feature == "⚙️ System Transparency":
        st.subheader("⚙️ System Transparency & Rules")
        st.caption("Full transparency into how ClinicFlow AI works")

        data = api_get("/api/system/rules")
        if data:
            st.markdown(f"**Total Clinical Rules:** {data['total_rules']}")
            st.markdown(f"**Engine Type:** {data['engine_type']}")
            st.divider()

            # Group by category
            categories = {}
            for rule in data["rules"]:
                cat = rule["category"]
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(rule)

            for cat, rules in categories.items():
                with st.expander(f"**{cat}** ({len(rules)} rules)"):
                    for rule in rules:
                        st.markdown(
                            f'{render_severity_badge(rule["severity"])} '
                            f'**{rule["alert_name"]}** — *{rule["guideline_ref"]}*',
                            unsafe_allow_html=True,
                        )

            st.divider()
            st.markdown("#### Architecture Overview")
            st.markdown("""
            | Component | Technology | Purpose |
            |-----------|-----------|---------|
            | Rule Engine | JSON-Logic (Python) | Deterministic preventive care alerts |
            | LLM Engine | Google Gemini | Summarization, SOAP notes, patient education |
            | Backend | FastAPI | REST API with Swagger documentation |
            | Frontend | Streamlit | Interactive clinical dashboard |
            | Data | Synthetic JSON | 100% synthetic patient data |
            """)

            st.markdown("#### Guardrails")
            st.markdown("""
            1. **Non-Diagnostic**: System never uses "diagnosis is" language — only "findings suggest"
            2. **Confidence Scoring**: Every LLM output includes a confidence score
            3. **Human Review Required**: All AI outputs are flagged for mandatory clinician review
            4. **Deterministic Alerts**: Preventive care alerts use NO LLM — purely rule-based
            5. **Synthetic Data Only**: No real patient data is ever used
            6. **Transparency**: All rules and their guideline references are publicly visible
            """)

else:
    st.info("Please select a patient and feature from the sidebar to get started.")
