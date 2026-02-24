"""
ClinicFlow AI - Comprehensive Test Suite
Tests for the Rule Engine (backend/rule_engine.py) and Data Loader (backend/data_loader.py).

Run with:
    pytest tests/test_rule_engine.py -v
"""

import pytest
from backend.rule_engine import run_preventive_engine, CLINICAL_RULES
from backend.data_loader import (
    load_all_patients,
    get_patient_by_id,
    get_patient_list,
    flatten_patient_for_rules,
)


# ---------------------------------------------------------------------------
# Fixtures — minimal patient_flat dicts reused across tests
# ---------------------------------------------------------------------------

@pytest.fixture
def base_patient_flat():
    """Return a 'clean' patient_flat dict with safe defaults that should
    trigger no (or almost no) alerts."""
    return {
        "age": 30,
        "gender": "Male",
        "conditions": [],
        "medications": [],
        "bp_systolic": 120,
        "bp_diastolic": 78,
        "heart_rate": 72,
        "weight_kg": 70,
        "spo2": 98,
        "bmi": 22,
        "hba1c_value": 0,
        "hba1c_months_ago": 0,
        "ldl": 0,
        "hdl": 0,
        "triglycerides": 0,
        "total_cholesterol": 0,
        "lipid_months_ago": 0,
        "creatinine": 0,
        "creatinine_months_ago": 0,
        "hemoglobin": 15.0,
        "hemoglobin_months_ago": 0,
        "tsh": 0,
        "tsh_months_ago": 0,
        "egfr": 0,
        "potassium": 0,
        "vitamin_d": 0,
        "ferritin": 0,
        "alt": 0,
        "ast": 0,
        "fasting_glucose": 0,
        "fev1_percent": 0,
        "spirometry_months_ago": 0,
    }


@pytest.fixture
def diabetic_patient_flat(base_patient_flat):
    """Diabetic patient with safe lab defaults."""
    flat = base_patient_flat.copy()
    flat["conditions"] = ["Type 2 Diabetes Mellitus"]
    return flat


# ---------------------------------------------------------------------------
# Helper to extract alert IDs from engine results
# ---------------------------------------------------------------------------

def _alert_ids(alerts: list[dict]) -> list[str]:
    return [a["id"] for a in alerts]


# =====================================================================
#  1. DATA LOADER TESTS
# =====================================================================

class TestDataLoader:
    """Tests for backend.data_loader functions."""

    def test_load_all_patients(self):
        """load_all_patients should return exactly 10 synthetic patients."""
        patients = load_all_patients()
        assert isinstance(patients, list)
        assert len(patients) == 10

    def test_get_patient_by_valid_id(self):
        """get_patient_by_id with a known ID returns the correct patient."""
        patient = get_patient_by_id("SYN-IND-9021")
        assert patient is not None
        assert patient["patient_id"] == "SYN-IND-9021"
        assert patient["demographics"]["name"] == "Rajesh Kumar"

    def test_get_patient_by_invalid_id(self):
        """get_patient_by_id with a non-existent ID returns None."""
        patient = get_patient_by_id("DOES-NOT-EXIST-0000")
        assert patient is None

    def test_get_patient_list(self):
        """get_patient_list returns simplified dicts with required keys."""
        patient_list = get_patient_list()
        assert isinstance(patient_list, list)
        assert len(patient_list) == 10
        required_keys = {"patient_id", "name", "age", "gender", "location", "conditions"}
        for p in patient_list:
            assert required_keys.issubset(p.keys()), (
                f"Patient entry missing keys: {required_keys - p.keys()}"
            )

    def test_get_patient_list_content(self):
        """get_patient_list entries contain plausible values."""
        patient_list = get_patient_list()
        ids = [p["patient_id"] for p in patient_list]
        assert "SYN-IND-9021" in ids
        first = next(p for p in patient_list if p["patient_id"] == "SYN-IND-9021")
        assert first["name"] == "Rajesh Kumar"
        assert first["age"] == 52
        assert first["gender"] == "Male"

    def test_flatten_patient(self):
        """flatten_patient_for_rules produces correct flat dict from raw patient."""
        patient = get_patient_by_id("SYN-IND-9021")
        assert patient is not None
        flat = flatten_patient_for_rules(patient)

        # Demographics
        assert flat["age"] == 52
        assert flat["gender"] == "Male"
        assert "Type 2 Diabetes Mellitus" in flat["conditions"]
        assert "Essential Hypertension" in flat["conditions"]
        assert "Metformin" in flat["medications"]

        # Vitals
        assert flat["bp_systolic"] == 145
        assert flat["bp_diastolic"] == 92
        assert flat["spo2"] == 97

        # Labs
        assert flat["hba1c_value"] == 7.8
        assert flat["hba1c_months_ago"] == 5
        assert flat["hemoglobin"] == 14.2


# =====================================================================
#  2. RULE ENGINE TESTS — individual rules
# =====================================================================

class TestRuleEngineRules:
    """Tests that verify individual clinical rules trigger (or don't)."""

    # --- Diabetes: HbA1c Overdue ---

    def test_diabetes_hba1c_overdue(self, diabetic_patient_flat):
        """Diabetic patient with hba1c_months_ago=5 should trigger DM-HBA1C-OVERDUE."""
        diabetic_patient_flat["hba1c_months_ago"] = 5
        alerts = run_preventive_engine(diabetic_patient_flat)
        assert "DM-HBA1C-OVERDUE" in _alert_ids(alerts)

    def test_diabetes_hba1c_recent(self, diabetic_patient_flat):
        """Diabetic patient with hba1c_months_ago=2 should NOT trigger DM-HBA1C-OVERDUE."""
        diabetic_patient_flat["hba1c_months_ago"] = 2
        alerts = run_preventive_engine(diabetic_patient_flat)
        assert "DM-HBA1C-OVERDUE" not in _alert_ids(alerts)

    # --- Diabetes: Uncontrolled ---

    def test_diabetes_uncontrolled(self, diabetic_patient_flat):
        """hba1c_value=8.5 in a diabetic patient triggers DM-HBA1C-UNCONTROLLED."""
        diabetic_patient_flat["hba1c_value"] = 8.5
        alerts = run_preventive_engine(diabetic_patient_flat)
        assert "DM-HBA1C-UNCONTROLLED" in _alert_ids(alerts)

    def test_diabetes_controlled(self, diabetic_patient_flat):
        """hba1c_value=6.5 in a diabetic patient should NOT trigger DM-HBA1C-UNCONTROLLED."""
        diabetic_patient_flat["hba1c_value"] = 6.5
        alerts = run_preventive_engine(diabetic_patient_flat)
        assert "DM-HBA1C-UNCONTROLLED" not in _alert_ids(alerts)

    # --- Diabetes: Renal Screening ---

    def test_diabetes_renal_screen_overdue(self, diabetic_patient_flat):
        """Diabetic patient with creatinine_months_ago=14 triggers DM-RENAL-SCREEN."""
        diabetic_patient_flat["creatinine_months_ago"] = 14
        alerts = run_preventive_engine(diabetic_patient_flat)
        assert "DM-RENAL-SCREEN" in _alert_ids(alerts)

    def test_diabetes_renal_screen_recent(self, diabetic_patient_flat):
        """Diabetic patient with creatinine_months_ago=6 should NOT trigger DM-RENAL-SCREEN."""
        diabetic_patient_flat["creatinine_months_ago"] = 6
        alerts = run_preventive_engine(diabetic_patient_flat)
        assert "DM-RENAL-SCREEN" not in _alert_ids(alerts)

    # --- Hypertension: BP Elevated ---

    def test_hypertension_elevated_systolic(self, base_patient_flat):
        """bp_systolic=150 triggers HTN-BP-ELEVATED."""
        base_patient_flat["bp_systolic"] = 150
        alerts = run_preventive_engine(base_patient_flat)
        assert "HTN-BP-ELEVATED" in _alert_ids(alerts)

    def test_hypertension_elevated_diastolic(self, base_patient_flat):
        """bp_diastolic=95 triggers HTN-BP-ELEVATED (OR condition)."""
        base_patient_flat["bp_diastolic"] = 95
        alerts = run_preventive_engine(base_patient_flat)
        assert "HTN-BP-ELEVATED" in _alert_ids(alerts)

    def test_hypertension_normal(self, base_patient_flat):
        """bp_systolic=120, bp_diastolic=78 should NOT trigger HTN-BP-ELEVATED."""
        base_patient_flat["bp_systolic"] = 120
        base_patient_flat["bp_diastolic"] = 78
        alerts = run_preventive_engine(base_patient_flat)
        assert "HTN-BP-ELEVATED" not in _alert_ids(alerts)

    # --- Lipid: Annual Panel Overdue ---

    def test_lipid_annual_overdue(self, base_patient_flat):
        """age=55 and lipid_months_ago=15 triggers LIPID-ANNUAL-DUE."""
        base_patient_flat["age"] = 55
        base_patient_flat["lipid_months_ago"] = 15
        alerts = run_preventive_engine(base_patient_flat)
        assert "LIPID-ANNUAL-DUE" in _alert_ids(alerts)

    def test_lipid_annual_recent(self, base_patient_flat):
        """age=55 and lipid_months_ago=6 should NOT trigger LIPID-ANNUAL-DUE."""
        base_patient_flat["age"] = 55
        base_patient_flat["lipid_months_ago"] = 6
        alerts = run_preventive_engine(base_patient_flat)
        assert "LIPID-ANNUAL-DUE" not in _alert_ids(alerts)

    def test_lipid_annual_young_patient(self, base_patient_flat):
        """age=25 with lipid_months_ago=15 should NOT trigger (age < 40)."""
        base_patient_flat["age"] = 25
        base_patient_flat["lipid_months_ago"] = 15
        alerts = run_preventive_engine(base_patient_flat)
        assert "LIPID-ANNUAL-DUE" not in _alert_ids(alerts)

    # --- Lipid: LDL High ---

    def test_lipid_ldl_high(self, base_patient_flat):
        """ldl=155 and age=45 triggers LIPID-LDL-HIGH."""
        base_patient_flat["ldl"] = 155
        base_patient_flat["age"] = 45
        alerts = run_preventive_engine(base_patient_flat)
        assert "LIPID-LDL-HIGH" in _alert_ids(alerts)

    def test_lipid_ldl_normal(self, base_patient_flat):
        """ldl=100 should NOT trigger LIPID-LDL-HIGH."""
        base_patient_flat["ldl"] = 100
        base_patient_flat["age"] = 45
        alerts = run_preventive_engine(base_patient_flat)
        assert "LIPID-LDL-HIGH" not in _alert_ids(alerts)

    # --- Anemia: Female ---

    def test_anemia_female(self, base_patient_flat):
        """Female with hemoglobin=10 triggers ANEMIA-FEMALE."""
        base_patient_flat["gender"] = "Female"
        base_patient_flat["hemoglobin"] = 10.0
        alerts = run_preventive_engine(base_patient_flat)
        assert "ANEMIA-FEMALE" in _alert_ids(alerts)

    def test_no_anemia_female(self, base_patient_flat):
        """Female with hemoglobin=13 should NOT trigger ANEMIA-FEMALE."""
        base_patient_flat["gender"] = "Female"
        base_patient_flat["hemoglobin"] = 13.0
        alerts = run_preventive_engine(base_patient_flat)
        assert "ANEMIA-FEMALE" not in _alert_ids(alerts)

    # --- Anemia: Male ---

    def test_anemia_male(self, base_patient_flat):
        """Male with hemoglobin=12 triggers ANEMIA-MALE."""
        base_patient_flat["gender"] = "Male"
        base_patient_flat["hemoglobin"] = 12.0
        alerts = run_preventive_engine(base_patient_flat)
        assert "ANEMIA-MALE" in _alert_ids(alerts)

    def test_no_anemia_male(self, base_patient_flat):
        """Male with hemoglobin=14 should NOT trigger ANEMIA-MALE."""
        base_patient_flat["gender"] = "Male"
        base_patient_flat["hemoglobin"] = 14.0
        alerts = run_preventive_engine(base_patient_flat)
        assert "ANEMIA-MALE" not in _alert_ids(alerts)

    # --- Thyroid ---

    def test_thyroid_followup_due(self, base_patient_flat):
        """tsh=5, tsh_months_ago=8 triggers THYROID-TSH-FOLLOWUP."""
        base_patient_flat["tsh"] = 5.0
        base_patient_flat["tsh_months_ago"] = 8
        alerts = run_preventive_engine(base_patient_flat)
        assert "THYROID-TSH-FOLLOWUP" in _alert_ids(alerts)

    def test_thyroid_followup_recent(self, base_patient_flat):
        """tsh=5, tsh_months_ago=3 should NOT trigger THYROID-TSH-FOLLOWUP."""
        base_patient_flat["tsh"] = 5.0
        base_patient_flat["tsh_months_ago"] = 3
        alerts = run_preventive_engine(base_patient_flat)
        assert "THYROID-TSH-FOLLOWUP" not in _alert_ids(alerts)

    # --- CKD: eGFR ---

    def test_ckd_low_egfr(self, base_patient_flat):
        """egfr=35 triggers CKD-EGFR-LOW."""
        base_patient_flat["egfr"] = 35
        alerts = run_preventive_engine(base_patient_flat)
        assert "CKD-EGFR-LOW" in _alert_ids(alerts)

    def test_ckd_normal_egfr(self, base_patient_flat):
        """egfr=90 should NOT trigger CKD-EGFR-LOW."""
        base_patient_flat["egfr"] = 90
        alerts = run_preventive_engine(base_patient_flat)
        assert "CKD-EGFR-LOW" not in _alert_ids(alerts)

    # --- CKD: Potassium ---

    def test_high_potassium(self, base_patient_flat):
        """potassium=5.5 triggers CKD-POTASSIUM-HIGH."""
        base_patient_flat["potassium"] = 5.5
        alerts = run_preventive_engine(base_patient_flat)
        assert "CKD-POTASSIUM-HIGH" in _alert_ids(alerts)

    def test_normal_potassium(self, base_patient_flat):
        """potassium=4.0 should NOT trigger CKD-POTASSIUM-HIGH."""
        base_patient_flat["potassium"] = 4.0
        alerts = run_preventive_engine(base_patient_flat)
        assert "CKD-POTASSIUM-HIGH" not in _alert_ids(alerts)

    # --- Respiratory: SpO2 ---

    def test_low_spo2(self, base_patient_flat):
        """spo2=91 triggers RESP-SPO2-LOW."""
        base_patient_flat["spo2"] = 91
        alerts = run_preventive_engine(base_patient_flat)
        assert "RESP-SPO2-LOW" in _alert_ids(alerts)

    def test_normal_spo2(self, base_patient_flat):
        """spo2=98 should NOT trigger RESP-SPO2-LOW."""
        base_patient_flat["spo2"] = 98
        alerts = run_preventive_engine(base_patient_flat)
        assert "RESP-SPO2-LOW" not in _alert_ids(alerts)

    # --- Respiratory: Spirometry ---

    def test_spirometry_overdue(self, base_patient_flat):
        """fev1_percent=78, spirometry_months_ago=14 triggers RESP-SPIROMETRY-DUE."""
        base_patient_flat["fev1_percent"] = 78
        base_patient_flat["spirometry_months_ago"] = 14
        alerts = run_preventive_engine(base_patient_flat)
        assert "RESP-SPIROMETRY-DUE" in _alert_ids(alerts)

    def test_spirometry_recent(self, base_patient_flat):
        """fev1_percent=78, spirometry_months_ago=6 should NOT trigger."""
        base_patient_flat["fev1_percent"] = 78
        base_patient_flat["spirometry_months_ago"] = 6
        alerts = run_preventive_engine(base_patient_flat)
        assert "RESP-SPIROMETRY-DUE" not in _alert_ids(alerts)

    # --- Liver ---

    def test_elevated_liver_enzymes_alt(self, base_patient_flat):
        """alt=55 triggers LIVER-ENZYMES-ELEVATED."""
        base_patient_flat["alt"] = 55
        alerts = run_preventive_engine(base_patient_flat)
        assert "LIVER-ENZYMES-ELEVATED" in _alert_ids(alerts)

    def test_elevated_liver_enzymes_ast(self, base_patient_flat):
        """ast=50 triggers LIVER-ENZYMES-ELEVATED (OR condition)."""
        base_patient_flat["ast"] = 50
        alerts = run_preventive_engine(base_patient_flat)
        assert "LIVER-ENZYMES-ELEVATED" in _alert_ids(alerts)

    def test_normal_liver_enzymes(self, base_patient_flat):
        """alt=25, ast=30 should NOT trigger LIVER-ENZYMES-ELEVATED."""
        base_patient_flat["alt"] = 25
        base_patient_flat["ast"] = 30
        alerts = run_preventive_engine(base_patient_flat)
        assert "LIVER-ENZYMES-ELEVATED" not in _alert_ids(alerts)

    # --- Prediabetes ---

    def test_prediabetes(self, base_patient_flat):
        """fasting_glucose=110 triggers PREDIABETES-SCREEN."""
        base_patient_flat["fasting_glucose"] = 110
        alerts = run_preventive_engine(base_patient_flat)
        assert "PREDIABETES-SCREEN" in _alert_ids(alerts)

    def test_no_prediabetes_normal(self, base_patient_flat):
        """fasting_glucose=85 should NOT trigger PREDIABETES-SCREEN."""
        base_patient_flat["fasting_glucose"] = 85
        alerts = run_preventive_engine(base_patient_flat)
        assert "PREDIABETES-SCREEN" not in _alert_ids(alerts)

    def test_no_prediabetes_diabetic_range(self, base_patient_flat):
        """fasting_glucose=130 (diabetic range, >=126) should NOT trigger PREDIABETES-SCREEN."""
        base_patient_flat["fasting_glucose"] = 130
        alerts = run_preventive_engine(base_patient_flat)
        assert "PREDIABETES-SCREEN" not in _alert_ids(alerts)

    # --- Vitamin D ---

    def test_vitamin_d_deficiency(self, base_patient_flat):
        """vitamin_d=15 triggers VITD-DEFICIENCY."""
        base_patient_flat["vitamin_d"] = 15
        alerts = run_preventive_engine(base_patient_flat)
        assert "VITD-DEFICIENCY" in _alert_ids(alerts)

    def test_vitamin_d_sufficient(self, base_patient_flat):
        """vitamin_d=35 should NOT trigger VITD-DEFICIENCY."""
        base_patient_flat["vitamin_d"] = 35
        alerts = run_preventive_engine(base_patient_flat)
        assert "VITD-DEFICIENCY" not in _alert_ids(alerts)

    # --- Obesity ---

    def test_obesity(self, base_patient_flat):
        """bmi=32 triggers OBESITY-BMI."""
        base_patient_flat["bmi"] = 32
        alerts = run_preventive_engine(base_patient_flat)
        assert "OBESITY-BMI" in _alert_ids(alerts)

    def test_normal_bmi(self, base_patient_flat):
        """bmi=24 should NOT trigger OBESITY-BMI."""
        base_patient_flat["bmi"] = 24
        alerts = run_preventive_engine(base_patient_flat)
        assert "OBESITY-BMI" not in _alert_ids(alerts)


# =====================================================================
#  2b. RULE ENGINE — structural & edge-case tests
# =====================================================================

class TestRuleEngineStructure:
    """Tests for overall rule engine behaviour, ordering, and edge cases."""

    def test_all_18_rules_defined(self):
        """The CLINICAL_RULES list should contain exactly 18 rules."""
        assert len(CLINICAL_RULES) == 18

    def test_all_rule_ids_unique(self):
        """Every rule must have a unique ID."""
        ids = [r["id"] for r in CLINICAL_RULES]
        assert len(ids) == len(set(ids)), "Duplicate rule IDs detected"

    def test_severity_ordering(self, base_patient_flat):
        """Alerts should be returned ordered HIGH -> MEDIUM -> LOW."""
        # Build a patient that triggers at least one HIGH, MEDIUM, and LOW alert.
        base_patient_flat["bp_systolic"] = 160            # HIGH - HTN-BP-ELEVATED
        base_patient_flat["fasting_glucose"] = 110        # MEDIUM - PREDIABETES-SCREEN
        base_patient_flat["vitamin_d"] = 10               # LOW - VITD-DEFICIENCY
        base_patient_flat["tsh"] = 4.0                    # (need >0 for thyroid)
        base_patient_flat["tsh_months_ago"] = 8           # LOW - THYROID-TSH-FOLLOWUP

        alerts = run_preventive_engine(base_patient_flat)
        severities = [a["severity"] for a in alerts]

        # Verify no HIGH appears after a MEDIUM or LOW, and no MEDIUM after a LOW.
        severity_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        numeric = [severity_order[s] for s in severities]
        assert numeric == sorted(numeric), (
            f"Alerts not in severity order. Got: {severities}"
        )

    def test_alert_dict_keys(self, base_patient_flat):
        """Each triggered alert must contain the expected keys."""
        base_patient_flat["bp_systolic"] = 160
        alerts = run_preventive_engine(base_patient_flat)
        assert len(alerts) > 0, "Expected at least one alert"
        expected_keys = {"id", "category", "alert_name", "severity", "recommendation", "guideline_ref"}
        for alert in alerts:
            assert expected_keys.issubset(alert.keys()), (
                f"Alert missing keys: {expected_keys - alert.keys()}"
            )

    def test_multiple_alerts(self, base_patient_flat):
        """Patient with many risk factors triggers multiple alerts."""
        base_patient_flat["conditions"] = ["Type 2 Diabetes Mellitus"]
        base_patient_flat["age"] = 55
        base_patient_flat["hba1c_value"] = 9.0
        base_patient_flat["hba1c_months_ago"] = 7
        base_patient_flat["bp_systolic"] = 160
        base_patient_flat["creatinine_months_ago"] = 14
        base_patient_flat["lipid_months_ago"] = 15
        base_patient_flat["egfr"] = 30
        base_patient_flat["potassium"] = 5.8
        base_patient_flat["spo2"] = 90
        base_patient_flat["bmi"] = 35

        alerts = run_preventive_engine(base_patient_flat)
        ids = _alert_ids(alerts)

        # Should trigger many rules simultaneously
        assert "DM-HBA1C-OVERDUE" in ids
        assert "DM-HBA1C-UNCONTROLLED" in ids
        assert "DM-RENAL-SCREEN" in ids
        assert "HTN-BP-ELEVATED" in ids
        assert "LIPID-ANNUAL-DUE" in ids
        assert "CKD-EGFR-LOW" in ids
        assert "CKD-POTASSIUM-HIGH" in ids
        assert "RESP-SPO2-LOW" in ids
        assert "OBESITY-BMI" in ids
        assert len(alerts) >= 9

    def test_healthy_patient(self, base_patient_flat):
        """A low-risk patient with safe defaults triggers no or very few alerts."""
        # base_patient_flat already has all safe defaults
        alerts = run_preventive_engine(base_patient_flat)
        # Should trigger zero alerts (all values are safe/zero).
        assert len(alerts) == 0, (
            f"Expected 0 alerts for healthy patient, got {len(alerts)}: "
            f"{_alert_ids(alerts)}"
        )

    def test_empty_conditions_no_diabetes_alerts(self, base_patient_flat):
        """Without 'Type 2 Diabetes Mellitus' in conditions, no DM rules fire."""
        base_patient_flat["hba1c_value"] = 9.0
        base_patient_flat["hba1c_months_ago"] = 12
        base_patient_flat["creatinine_months_ago"] = 18
        alerts = run_preventive_engine(base_patient_flat)
        ids = _alert_ids(alerts)
        assert "DM-HBA1C-OVERDUE" not in ids
        assert "DM-HBA1C-UNCONTROLLED" not in ids
        assert "DM-RENAL-SCREEN" not in ids

    def test_boundary_hba1c_exactly_8(self, diabetic_patient_flat):
        """hba1c_value exactly 8.0 should NOT trigger DM-HBA1C-UNCONTROLLED (> 8, not >=)."""
        diabetic_patient_flat["hba1c_value"] = 8.0
        alerts = run_preventive_engine(diabetic_patient_flat)
        assert "DM-HBA1C-UNCONTROLLED" not in _alert_ids(alerts)

    def test_boundary_bp_exactly_140(self, base_patient_flat):
        """bp_systolic exactly 140 should NOT trigger HTN-BP-ELEVATED (> 140, not >=)."""
        base_patient_flat["bp_systolic"] = 140
        base_patient_flat["bp_diastolic"] = 90
        alerts = run_preventive_engine(base_patient_flat)
        assert "HTN-BP-ELEVATED" not in _alert_ids(alerts)

    def test_boundary_bmi_exactly_30(self, base_patient_flat):
        """bmi exactly 30 SHOULD trigger OBESITY-BMI (>= 30)."""
        base_patient_flat["bmi"] = 30
        alerts = run_preventive_engine(base_patient_flat)
        assert "OBESITY-BMI" in _alert_ids(alerts)

    def test_boundary_fasting_glucose_100(self, base_patient_flat):
        """fasting_glucose exactly 100 SHOULD trigger PREDIABETES-SCREEN (>= 100)."""
        base_patient_flat["fasting_glucose"] = 100
        alerts = run_preventive_engine(base_patient_flat)
        assert "PREDIABETES-SCREEN" in _alert_ids(alerts)

    def test_boundary_fasting_glucose_126(self, base_patient_flat):
        """fasting_glucose exactly 126 should NOT trigger PREDIABETES-SCREEN (< 126)."""
        base_patient_flat["fasting_glucose"] = 126
        alerts = run_preventive_engine(base_patient_flat)
        assert "PREDIABETES-SCREEN" not in _alert_ids(alerts)


# =====================================================================
#  3. INTEGRATION TESTS — real patients end-to-end
# =====================================================================

class TestIntegration:
    """End-to-end tests: load real patient data, flatten, run engine."""

    def test_real_patient_rajesh(self):
        """SYN-IND-9021 (Rajesh Kumar) should trigger diabetes and hypertension alerts."""
        patient = get_patient_by_id("SYN-IND-9021")
        assert patient is not None
        flat = flatten_patient_for_rules(patient)
        alerts = run_preventive_engine(flat)
        ids = _alert_ids(alerts)

        # Rajesh: Diabetic, HbA1c 7.8, 5 months ago -> DM-HBA1C-OVERDUE
        assert "DM-HBA1C-OVERDUE" in ids
        # BP 145/92 -> HTN-BP-ELEVATED
        assert "HTN-BP-ELEVATED" in ids
        # Lipid panel last_tested_months_ago = 14, age 52 -> LIPID-ANNUAL-DUE
        assert "LIPID-ANNUAL-DUE" in ids
        # At least 3 alerts total
        assert len(alerts) >= 3

    def test_real_patient_mohammed(self):
        """SYN-IND-9023 (Mohammed Ansari) should trigger respiratory and diabetes alerts."""
        patient = get_patient_by_id("SYN-IND-9023")
        assert patient is not None
        flat = flatten_patient_for_rules(patient)
        alerts = run_preventive_engine(flat)
        ids = _alert_ids(alerts)

        # Mohammed: SpO2 92 -> RESP-SPO2-LOW
        assert "RESP-SPO2-LOW" in ids
        # Diabetic, HbA1c 8.2, 7 months ago -> DM-HBA1C-OVERDUE and DM-HBA1C-UNCONTROLLED
        assert "DM-HBA1C-OVERDUE" in ids
        assert "DM-HBA1C-UNCONTROLLED" in ids
        # Hemoglobin 12.8 Male -> < 13 -> ANEMIA-MALE
        assert "ANEMIA-MALE" in ids
        # At least 4 alerts
        assert len(alerts) >= 4

    def test_real_patient_priya(self):
        """SYN-IND-9022 (Priya Sharma) should trigger anemia and thyroid alerts."""
        patient = get_patient_by_id("SYN-IND-9022")
        assert patient is not None
        flat = flatten_patient_for_rules(patient)
        alerts = run_preventive_engine(flat)
        ids = _alert_ids(alerts)

        # Priya: Female, hemoglobin 9.8 -> ANEMIA-FEMALE
        assert "ANEMIA-FEMALE" in ids
        # TSH 6.2, tested 4 months ago -> tsh > 0 but tsh_months_ago=4 (NOT > 6),
        # so THYROID-TSH-FOLLOWUP should NOT trigger
        assert "THYROID-TSH-FOLLOWUP" not in ids

    def test_real_patient_ramesh(self):
        """SYN-IND-9029 (Ramesh Iyer) should trigger CKD, HTN, and anemia alerts."""
        patient = get_patient_by_id("SYN-IND-9029")
        assert patient is not None
        flat = flatten_patient_for_rules(patient)
        alerts = run_preventive_engine(flat)
        ids = _alert_ids(alerts)

        # Ramesh: eGFR 38 -> CKD-EGFR-LOW
        assert "CKD-EGFR-LOW" in ids
        # Potassium 5.2 -> CKD-POTASSIUM-HIGH
        assert "CKD-POTASSIUM-HIGH" in ids
        # BP 155/90 -> HTN-BP-ELEVATED
        assert "HTN-BP-ELEVATED" in ids
        # Hemoglobin 10.8, Male -> ANEMIA-MALE
        assert "ANEMIA-MALE" in ids
        # Diabetic, HbA1c 7.5, 3 months ago -> hba1c_months_ago NOT > 3
        assert "DM-HBA1C-OVERDUE" not in ids

    def test_real_patient_vikram(self):
        """SYN-IND-9027 (Vikram Singh) should trigger liver, lipid, prediabetes, and obesity alerts."""
        patient = get_patient_by_id("SYN-IND-9027")
        assert patient is not None
        flat = flatten_patient_for_rules(patient)
        alerts = run_preventive_engine(flat)
        ids = _alert_ids(alerts)

        # Vikram: ALT 68, AST 55 -> LIVER-ENZYMES-ELEVATED
        assert "LIVER-ENZYMES-ELEVATED" in ids
        # LDL 165, age 42 -> LIPID-LDL-HIGH
        assert "LIPID-LDL-HIGH" in ids
        # Fasting glucose 118 -> PREDIABETES-SCREEN
        assert "PREDIABETES-SCREEN" in ids
        # BMI 33.5 -> OBESITY-BMI
        assert "OBESITY-BMI" in ids

    def test_all_patients_no_crash(self):
        """Running all 10 patients through the engine should not raise any exceptions."""
        patients = load_all_patients()
        assert len(patients) == 10
        for patient in patients:
            flat = flatten_patient_for_rules(patient)
            alerts = run_preventive_engine(flat)
            # Each result should be a list (possibly empty)
            assert isinstance(alerts, list)
            # Every alert should be a dict with an 'id' key
            for alert in alerts:
                assert isinstance(alert, dict)
                assert "id" in alert
                assert "severity" in alert
