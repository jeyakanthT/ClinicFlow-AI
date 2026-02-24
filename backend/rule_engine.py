"""ClinicFlow AI - Preventive Care Rule Engine (Deterministic)

This module implements a purely rule-based clinical alert system.
NO LLM is used here — all logic is deterministic and based on
standard clinical guidelines to eliminate hallucination risk.
"""

from json_logic import jsonLogic

# Clinical Rules based on standard Indian and international guidelines
CLINICAL_RULES = [
    # --- Diabetes Management ---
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
        "guideline_ref": "ADA Standards of Care 2024 — Section 6"
    },
    {
        "id": "DM-HBA1C-UNCONTROLLED",
        "category": "Diabetes",
        "alert_name": "Uncontrolled Diabetes (HbA1c > 8%)",
        "severity": "HIGH",
        "logic": {
            "and": [
                {"in": ["Type 2 Diabetes Mellitus", {"var": "conditions"}]},
                {">": [{"var": "hba1c_value"}, 8.0]}
            ]
        },
        "recommendation": "HbA1c above 8% indicates poor glycemic control. Consider medication review and intensified lifestyle counseling.",
        "guideline_ref": "ADA Standards of Care 2024 — Section 9"
    },
    {
        "id": "DM-RENAL-SCREEN",
        "category": "Diabetes",
        "alert_name": "Annual Renal Screening Due for Diabetic Patient",
        "severity": "MEDIUM",
        "logic": {
            "and": [
                {"in": ["Type 2 Diabetes Mellitus", {"var": "conditions"}]},
                {">": [{"var": "creatinine_months_ago"}, 12]}
            ]
        },
        "recommendation": "Annual serum creatinine and urine albumin-to-creatinine ratio (UACR) recommended for diabetic patients.",
        "guideline_ref": "KDIGO 2024 Guidelines"
    },

    # --- Hypertension ---
    {
        "id": "HTN-BP-ELEVATED",
        "category": "Hypertension",
        "alert_name": "Blood Pressure Above Target",
        "severity": "HIGH",
        "logic": {
            "or": [
                {">": [{"var": "bp_systolic"}, 140]},
                {">": [{"var": "bp_diastolic"}, 90]}
            ]
        },
        "recommendation": "BP exceeds 140/90 mmHg. Review antihypertensive medication dosage and adherence. Consider adding/switching agents.",
        "guideline_ref": "Indian Hypertension Guidelines III (IHG-III)"
    },

    # --- Lipid Management ---
    {
        "id": "LIPID-ANNUAL-DUE",
        "category": "Preventive",
        "alert_name": "Annual Lipid Panel Overdue",
        "severity": "MEDIUM",
        "logic": {
            "and": [
                {">=": [{"var": "age"}, 40]},
                {">": [{"var": "lipid_months_ago"}, 12]}
            ]
        },
        "recommendation": "Fasting lipid panel recommended annually for patients aged 40+ years. Last test was over 12 months ago.",
        "guideline_ref": "ACC/AHA Cholesterol Guidelines 2018"
    },
    {
        "id": "LIPID-LDL-HIGH",
        "category": "Cardiovascular",
        "alert_name": "LDL Cholesterol Elevated",
        "severity": "MEDIUM",
        "logic": {
            "and": [
                {">": [{"var": "ldl"}, 130]},
                {">=": [{"var": "age"}, 30]}
            ]
        },
        "recommendation": "LDL > 130 mg/dL. Evaluate cardiovascular risk and consider statin therapy if not already prescribed.",
        "guideline_ref": "ACC/AHA 2018"
    },

    # --- Anemia Screening ---
    {
        "id": "ANEMIA-FEMALE",
        "category": "Preventive",
        "alert_name": "Anemia Screening Recommended",
        "severity": "MEDIUM",
        "logic": {
            "and": [
                {"==": [{"var": "gender"}, "Female"]},
                {"<": [{"var": "hemoglobin"}, 12.0]}
            ]
        },
        "recommendation": "Hemoglobin below 12 g/dL in female patient. Evaluate for iron deficiency anemia — check ferritin, iron studies.",
        "guideline_ref": "WHO Hemoglobin Thresholds for Anemia"
    },
    {
        "id": "ANEMIA-MALE",
        "category": "Preventive",
        "alert_name": "Anemia Detected in Male Patient",
        "severity": "MEDIUM",
        "logic": {
            "and": [
                {"==": [{"var": "gender"}, "Male"]},
                {"<": [{"var": "hemoglobin"}, 13.0]}
            ]
        },
        "recommendation": "Hemoglobin below 13 g/dL in male patient. Investigate cause — consider GI evaluation, renal function check.",
        "guideline_ref": "WHO Hemoglobin Thresholds for Anemia"
    },

    # --- Thyroid ---
    {
        "id": "THYROID-TSH-FOLLOWUP",
        "category": "Endocrine",
        "alert_name": "Thyroid Function Follow-up Due",
        "severity": "LOW",
        "logic": {
            "and": [
                {">": [{"var": "tsh"}, 0]},
                {">": [{"var": "tsh_months_ago"}, 6]}
            ]
        },
        "recommendation": "TSH was last checked over 6 months ago. Recheck recommended for patients on thyroid medication or with known thyroid disease.",
        "guideline_ref": "ATA Guidelines for Hypothyroidism"
    },

    # --- Kidney Function ---
    {
        "id": "CKD-EGFR-LOW",
        "category": "Renal",
        "alert_name": "Reduced Kidney Function (eGFR < 45)",
        "severity": "HIGH",
        "logic": {
            "and": [
                {">": [{"var": "egfr"}, 0]},
                {"<": [{"var": "egfr"}, 45]}
            ]
        },
        "recommendation": "eGFR below 45 indicates Stage 3b CKD or worse. Avoid nephrotoxic drugs. Consider nephrology referral. Monitor potassium and phosphate.",
        "guideline_ref": "KDIGO CKD Guidelines 2024"
    },
    {
        "id": "CKD-POTASSIUM-HIGH",
        "category": "Renal",
        "alert_name": "Elevated Potassium Level",
        "severity": "HIGH",
        "logic": {
            "and": [
                {">": [{"var": "potassium"}, 5.0]}
            ]
        },
        "recommendation": "Potassium above 5.0 mEq/L. Dietary potassium restriction advised. Review medications (ACE inhibitors, ARBs, potassium-sparing diuretics).",
        "guideline_ref": "KDIGO Electrolyte Management"
    },

    # --- Respiratory ---
    {
        "id": "RESP-SPO2-LOW",
        "category": "Respiratory",
        "alert_name": "Low Oxygen Saturation",
        "severity": "HIGH",
        "logic": {
            "and": [
                {">": [{"var": "spo2"}, 0]},
                {"<": [{"var": "spo2"}, 94]}
            ]
        },
        "recommendation": "SpO2 below 94%. Evaluate respiratory status. Consider ABG, chest X-ray, or pulmonary function testing.",
        "guideline_ref": "BTS Oxygen Guidelines"
    },
    {
        "id": "RESP-SPIROMETRY-DUE",
        "category": "Respiratory",
        "alert_name": "Spirometry Review Due",
        "severity": "LOW",
        "logic": {
            "and": [
                {">": [{"var": "fev1_percent"}, 0]},
                {">": [{"var": "spirometry_months_ago"}, 12]}
            ]
        },
        "recommendation": "Spirometry was last performed over 12 months ago. Annual lung function review recommended for asthma/COPD patients.",
        "guideline_ref": "GINA Asthma Guidelines 2024"
    },

    # --- Liver ---
    {
        "id": "LIVER-ENZYMES-ELEVATED",
        "category": "Hepatic",
        "alert_name": "Elevated Liver Enzymes",
        "severity": "MEDIUM",
        "logic": {
            "or": [
                {">": [{"var": "alt"}, 40]},
                {">": [{"var": "ast"}, 40]}
            ]
        },
        "recommendation": "ALT/AST above normal limits. If on hepatotoxic medications (e.g., Methotrexate, statins), review dosage. Consider hepatology workup.",
        "guideline_ref": "ACG Clinical Guidelines for Liver Enzymes"
    },

    # --- Prediabetes ---
    {
        "id": "PREDIABETES-SCREEN",
        "category": "Preventive",
        "alert_name": "Prediabetes Risk — Fasting Glucose Elevated",
        "severity": "MEDIUM",
        "logic": {
            "and": [
                {">=": [{"var": "fasting_glucose"}, 100]},
                {"<": [{"var": "fasting_glucose"}, 126]}
            ]
        },
        "recommendation": "Fasting glucose 100-125 mg/dL indicates prediabetes. Recommend oral glucose tolerance test (OGTT) and lifestyle intervention.",
        "guideline_ref": "ADA Prediabetes Screening Criteria"
    },

    # --- Vitamin D ---
    {
        "id": "VITD-DEFICIENCY",
        "category": "Nutritional",
        "alert_name": "Vitamin D Deficiency",
        "severity": "LOW",
        "logic": {
            "and": [
                {">": [{"var": "vitamin_d"}, 0]},
                {"<": [{"var": "vitamin_d"}, 20]}
            ]
        },
        "recommendation": "Vitamin D below 20 ng/mL. Continue or initiate supplementation (60,000 IU weekly for 8 weeks, then maintenance).",
        "guideline_ref": "Endocrine Society Guidelines"
    },

    # --- Obesity ---
    {
        "id": "OBESITY-BMI",
        "category": "Metabolic",
        "alert_name": "Obesity Detected (BMI >= 30)",
        "severity": "MEDIUM",
        "logic": {
            "and": [
                {">": [{"var": "bmi"}, 0]},
                {">=": [{"var": "bmi"}, 30]}
            ]
        },
        "recommendation": "BMI >= 30 indicates obesity. Structured weight management plan recommended — dietary counseling, physical activity, and metabolic screening.",
        "guideline_ref": "ICMR Guidelines for Obesity in India"
    },
]


def run_preventive_engine(patient_flat: dict) -> list[dict]:
    """
    Evaluate a flattened patient record against all clinical rules.

    Args:
        patient_flat: Flattened patient data dict (from data_loader.flatten_patient_for_rules)

    Returns:
        List of triggered alerts with severity, recommendation, and guideline reference.
    """
    triggered_alerts = []
    for rule in CLINICAL_RULES:
        try:
            if jsonLogic(rule["logic"], patient_flat):
                triggered_alerts.append({
                    "id": rule["id"],
                    "category": rule["category"],
                    "alert_name": rule["alert_name"],
                    "severity": rule["severity"],
                    "recommendation": rule["recommendation"],
                    "guideline_ref": rule["guideline_ref"],
                })
        except Exception:
            # Skip rules that can't be evaluated due to missing data
            continue

    # Sort by severity: HIGH > MEDIUM > LOW
    severity_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    triggered_alerts.sort(key=lambda x: severity_order.get(x["severity"], 3))

    return triggered_alerts
