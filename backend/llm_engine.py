"""ClinicFlow AI - LLM Integration Engine (Google Gemini)

Handles all LLM-powered features:
1. Clinical Case Summarization
2. SOAP Note Generation
3. Patient Education Simplification
4. Confidence Scoring
"""

import json
import google.generativeai as genai
from backend.config import GEMINI_API_KEY, LLM_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS, DISCLAIMER


def _get_model():
    """Initialize and return Gemini model."""
    genai.configure(api_key=GEMINI_API_KEY)
    return genai.GenerativeModel(LLM_MODEL)


# ─── SYSTEM PROMPT (Guardrails) ────────────────────────────────────────────────

SYSTEM_PROMPT = """You are ClinicFlow AI, a responsible clinical workflow assistant.

CRITICAL RULES — you MUST follow these at all times:
1. You are NOT a doctor. You do NOT diagnose. Never say "The diagnosis is X".
2. Use phrases like "Possible considerations for clinical review" instead of diagnoses.
3. All outputs are for WORKFLOW SUPPORT ONLY — to help healthcare professionals save time.
4. Always flag uncertainty. If data is incomplete, explicitly state what is missing.
5. Never invent symptoms, conditions, or lab values not present in the input data.
6. All patient data you process is SYNTHETIC — for development purposes only.
7. Always remind the clinician that AI output requires human verification.
"""

# ─── 1. CLINICAL CASE SUMMARIZATION ───────────────────────────────────────────

def generate_clinical_summary(patient: dict) -> dict:
    """
    Generate a structured clinical summary from a patient record.

    Returns dict with: summary, risk_factors, key_findings, confidence, disclaimer
    """
    model = _get_model()

    prompt = f"""{SYSTEM_PROMPT}

TASK: Generate a structured clinical summary for the following synthetic patient record.

PATIENT DATA:
{json.dumps(patient, indent=2)}

OUTPUT FORMAT (respond with valid JSON only, no markdown):
{{
    "patient_overview": "Brief 2-3 sentence overview of the patient",
    "active_problems": ["List each active problem with current status"],
    "key_findings": ["List significant findings from vitals and labs"],
    "risk_factors": ["List identified risk factors"],
    "medications_review": "Brief assessment of current medication regimen",
    "data_gaps": ["List any missing or outdated data that should be obtained"],
    "confidence_score": 0.85,
    "confidence_rationale": "Explain why you assigned this confidence score"
}}

IMPORTANT:
- Do NOT diagnose. Use "findings suggest" or "consistent with" language.
- The confidence_score should be between 0.0 and 1.0 based on data completeness.
- Only reference data actually present in the input.
"""

    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=LLM_TEMPERATURE,
                max_output_tokens=LLM_MAX_TOKENS,
            ),
        )
        text = response.text.strip()
        # Strip markdown code fences if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
        if text.startswith("json"):
            text = text[4:]
        result = json.loads(text.strip())
        result["disclaimer"] = DISCLAIMER
        return result
    except json.JSONDecodeError:
        return {
            "error": "Failed to parse LLM response as JSON",
            "raw_response": response.text if 'response' in dir() else "No response",
            "disclaimer": DISCLAIMER,
        }
    except Exception as e:
        return {"error": str(e), "disclaimer": DISCLAIMER}


# ─── 2. SOAP NOTE GENERATION ──────────────────────────────────────────────────

def generate_soap_note(patient: dict, consultation_notes: str = "") -> dict:
    """
    Generate a structured SOAP note from patient data and consultation notes.

    Returns dict with: subjective, objective, assessment, plan, confidence, disclaimer
    """
    model = _get_model()

    visit_notes = ""
    if patient.get("visit_history"):
        latest_visit = patient["visit_history"][0]
        visit_notes = f"Visit Date: {latest_visit['date']}\nReason: {latest_visit['reason']}\nNotes: {latest_visit['notes']}"

    if consultation_notes:
        visit_notes += f"\n\nAdditional Consultation Notes: {consultation_notes}"

    prompt = f"""{SYSTEM_PROMPT}

TASK: Generate a structured SOAP note for this patient encounter.

PATIENT DATA:
{json.dumps(patient, indent=2)}

CONSULTATION CONTEXT:
{visit_notes}

OUTPUT FORMAT (respond with valid JSON only, no markdown):
{{
    "subjective": {{
        "chief_complaint": "Primary reason for visit",
        "history_of_present_illness": "Detailed HPI based on available notes",
        "review_of_systems": "Relevant ROS findings",
        "medication_adherence": "Patient's reported adherence"
    }},
    "objective": {{
        "vitals": "Formatted vital signs summary",
        "physical_exam_findings": "Relevant findings from available data",
        "lab_results": "Summary of recent lab results with interpretation"
    }},
    "assessment": {{
        "problem_list": ["Numbered problem list with current status"],
        "clinical_impression": "Overall clinical impression — use 'consistent with' not 'diagnosis is'"
    }},
    "plan": {{
        "diagnostic_workup": ["Recommended tests or studies"],
        "therapeutic_changes": ["Medication adjustments or new prescriptions to consider"],
        "patient_education": ["Key points to discuss with patient"],
        "follow_up": "Recommended follow-up timeline"
    }},
    "confidence_score": 0.80,
    "confidence_rationale": "Explanation of confidence level"
}}

IMPORTANT:
- Do NOT make definitive diagnoses. Use "findings suggest" language.
- Base the note ONLY on data provided — do not invent findings.
- The SOAP note should be clinically useful and ready for doctor review/editing.
"""

    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=LLM_TEMPERATURE,
                max_output_tokens=LLM_MAX_TOKENS,
            ),
        )
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
        if text.startswith("json"):
            text = text[4:]
        result = json.loads(text.strip())
        result["disclaimer"] = DISCLAIMER
        return result
    except json.JSONDecodeError:
        return {
            "error": "Failed to parse LLM response as JSON",
            "raw_response": response.text if 'response' in dir() else "No response",
            "disclaimer": DISCLAIMER,
        }
    except Exception as e:
        return {"error": str(e), "disclaimer": DISCLAIMER}


# ─── 3. PATIENT EDUCATION SIMPLIFIER ──────────────────────────────────────────

def generate_patient_education(patient: dict, language: str = "English") -> dict:
    """
    Convert clinical information into patient-friendly language.

    Returns dict with: summary, lifestyle_checklist, medication_guide, disclaimer
    """
    model = _get_model()

    prompt = f"""{SYSTEM_PROMPT}

TASK: Convert this patient's medical information into simple, patient-friendly language.
Target reading level: 6th grade. The patient or their family should easily understand this.
Language: {language}

PATIENT DATA:
{json.dumps(patient, indent=2)}

OUTPUT FORMAT (respond with valid JSON only, no markdown):
{{
    "patient_name": "{patient['demographics']['name']}",
    "simple_summary": "A warm, clear 3-4 sentence explanation of the patient's health situation in simple language. Avoid medical jargon.",
    "conditions_explained": [
        {{
            "condition": "Condition name",
            "simple_explanation": "What it means in plain language",
            "why_it_matters": "Why the patient should care about this"
        }}
    ],
    "medication_guide": [
        {{
            "medicine": "Medicine name",
            "purpose": "What it does in simple terms",
            "how_to_take": "Simple instructions",
            "important_tips": "Key things to remember"
        }}
    ],
    "lifestyle_checklist": [
        "Simple, actionable daily health tip"
    ],
    "warning_signs": [
        "When to call or visit the doctor immediately"
    ],
    "next_appointment_reminder": "Friendly reminder about follow-up"
}}

IMPORTANT:
- Use simple, warm, and encouraging language.
- Avoid ALL medical jargon — explain everything like you're talking to a family member.
- Make the checklist practical and culturally relevant for India.
- Include food examples relevant to Indian diet.
- Do NOT include dosage adjustments — only explain existing prescriptions simply.
"""

    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.4,  # Slightly higher for warmer tone
                max_output_tokens=LLM_MAX_TOKENS,
            ),
        )
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
        if text.startswith("json"):
            text = text[4:]
        result = json.loads(text.strip())
        result["disclaimer"] = (
            "This is an AI-generated health summary written in simple language. "
            "It is meant to help you understand your health better, but it is NOT medical advice. "
            "Always follow your doctor's instructions and ask them if you have questions."
        )
        return result
    except json.JSONDecodeError:
        return {
            "error": "Failed to parse LLM response as JSON",
            "raw_response": response.text if 'response' in dir() else "No response",
            "disclaimer": DISCLAIMER,
        }
    except Exception as e:
        return {"error": str(e), "disclaimer": DISCLAIMER}
