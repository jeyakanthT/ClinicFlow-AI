"""ClinicFlow AI - Synthetic Patient Data Loader"""

import json
from typing import Optional
from backend.config import PATIENTS_FILE


def load_all_patients() -> list[dict]:
    """Load all synthetic patient records from the JSON data file."""
    with open(PATIENTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_patient_by_id(patient_id: str) -> Optional[dict]:
    """Retrieve a single patient record by their ID."""
    patients = load_all_patients()
    for patient in patients:
        if patient["patient_id"] == patient_id:
            return patient
    return None


def get_patient_list() -> list[dict]:
    """Return a simplified list of patients for selection UI."""
    patients = load_all_patients()
    return [
        {
            "patient_id": p["patient_id"],
            "name": p["demographics"]["name"],
            "age": p["demographics"]["age"],
            "gender": p["demographics"]["gender"],
            "location": p["demographics"]["location"],
            "conditions": p["active_conditions"],
        }
        for p in patients
    ]


def flatten_patient_for_rules(patient: dict) -> dict:
    """Flatten a patient record into a simple dict for rule engine evaluation."""
    flat = {
        "age": patient["demographics"]["age"],
        "gender": patient["demographics"]["gender"],
        "conditions": patient["active_conditions"],
        "medications": [m["name"] for m in patient["current_medications"]],
    }

    # Flatten vitals
    vitals = patient.get("latest_vitals", {})
    flat["bp_systolic"] = vitals.get("bp_systolic", 0)
    flat["bp_diastolic"] = vitals.get("bp_diastolic", 0)
    flat["heart_rate"] = vitals.get("heart_rate", 0)
    flat["weight_kg"] = vitals.get("weight_kg", 0)
    flat["spo2"] = vitals.get("spo2", 100)
    flat["bmi"] = vitals.get("bmi", 0)

    # Flatten labs
    labs = patient.get("latest_labs", {})
    if "hba1c" in labs:
        flat["hba1c_value"] = labs["hba1c"].get("value", 0)
        flat["hba1c_months_ago"] = labs["hba1c"].get("last_tested_months_ago", 0)
    if "lipid_panel" in labs:
        flat["ldl"] = labs["lipid_panel"].get("ldl", 0)
        flat["hdl"] = labs["lipid_panel"].get("hdl", 0)
        flat["triglycerides"] = labs["lipid_panel"].get("triglycerides", 0)
        flat["total_cholesterol"] = labs["lipid_panel"].get("total_cholesterol", 0)
        flat["lipid_months_ago"] = labs["lipid_panel"].get("last_tested_months_ago", 0)
    if "creatinine" in labs:
        flat["creatinine"] = labs["creatinine"].get("value", 0)
        flat["creatinine_months_ago"] = labs["creatinine"].get("last_tested_months_ago", 0)
    if "hemoglobin" in labs:
        flat["hemoglobin"] = labs["hemoglobin"].get("value", 0)
        flat["hemoglobin_months_ago"] = labs["hemoglobin"].get("last_tested_months_ago", 0)
    if "tsh" in labs:
        flat["tsh"] = labs["tsh"].get("value", 0)
        flat["tsh_months_ago"] = labs["tsh"].get("last_tested_months_ago", 0)
    if "egfr" in labs:
        flat["egfr"] = labs["egfr"].get("value", 0)
    if "potassium" in labs:
        flat["potassium"] = labs["potassium"].get("value", 0)
    if "vitamin_d" in labs:
        flat["vitamin_d"] = labs["vitamin_d"].get("value", 0)
    if "ferritin" in labs:
        flat["ferritin"] = labs["ferritin"].get("value", 0)
    if "liver_function" in labs:
        flat["alt"] = labs["liver_function"].get("alt", 0)
        flat["ast"] = labs["liver_function"].get("ast", 0)
    if "fasting_glucose" in labs:
        flat["fasting_glucose"] = labs["fasting_glucose"].get("value", 0)
    if "spirometry_fev1_percent" in labs:
        flat["fev1_percent"] = labs["spirometry_fev1_percent"].get("value", 0)
        flat["spirometry_months_ago"] = labs["spirometry_fev1_percent"].get("last_tested_months_ago", 0)

    return flat
