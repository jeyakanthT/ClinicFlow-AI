# ClinicFlow AI -- Model Card / Transparency Note

**Version:** 1.0.0
**Document Date:** 2026-02-24
**Classification:** Educational Prototype / Research Demonstration
**Status:** Pre-production -- Not approved for clinical deployment

---

## Table of Contents

1. [Model Overview](#1-model-overview)
2. [Intended Use](#2-intended-use)
3. [Out-of-Scope Uses](#3-out-of-scope-uses)
4. [System Architecture and Components](#4-system-architecture-and-components)
5. [Training Data and Data Practices](#5-training-data-and-data-practices)
6. [Performance and Limitations](#6-performance-and-limitations)
7. [Ethical Considerations](#7-ethical-considerations)
8. [Evaluation Metrics](#8-evaluation-metrics)
9. [Risk Mitigation](#9-risk-mitigation)
10. [Regulatory and Compliance Notes](#10-regulatory-and-compliance-notes)
11. [Contact and Maintenance](#11-contact-and-maintenance)
12. [Changelog](#12-changelog)

---

## 1. Model Overview

| Field | Detail |
|---|---|
| **Name** | ClinicFlow AI |
| **Version** | 1.0.0 |
| **Type** | Hybrid AI System (Large Language Model + Deterministic Rule-Based Engine) |
| **Purpose** | Clinical workflow support and documentation assistance for small healthcare settings |
| **Target Geography** | Tier-2 and Tier-3 cities in India (Bharat) |
| **Developed By** | Sendrain Infotech (Educational / Prototype Initiative) |
| **Technology Stack** | Python, FastAPI, Streamlit, Google Gemini 2.0 Flash, JSON-Logic |

### What ClinicFlow AI Is

ClinicFlow AI is a **clinical workflow support tool** designed to help healthcare professionals save time on administrative and documentation tasks. It combines a deterministic rule-based engine for preventive care alerts with a large language model (LLM) for clinical summarization and documentation drafting.

### What ClinicFlow AI Is NOT

- **NOT a medical device** under any regulatory framework (FDA, CDSCO, EU MDR, or equivalent)
- **NOT a diagnostic tool** -- it does not diagnose diseases, conditions, or disorders
- **NOT a clinical decision support system (CDSS)** intended to replace clinical judgment
- **NOT approved for use with real patient data** in the current version
- **NOT a substitute for qualified medical professionals**

---

## 2. Intended Use

### 2.1 Primary Use Cases

| Use Case | Description | Engine Used |
|---|---|---|
| **Clinical Case Summarization** | Generates structured summaries from patient records to assist clinicians in quickly reviewing case details | LLM (Google Gemini) |
| **SOAP Note Drafting** | Produces structured Subjective-Objective-Assessment-Plan notes from patient data and consultation context | LLM (Google Gemini) |
| **Preventive Care Alerts** | Flags overdue screenings, abnormal lab values, and guideline-based recommendations using deterministic rules | Rule Engine (JSON-Logic) |
| **Patient Education Material** | Converts clinical information into simple, patient-friendly language suitable for health literacy outreach | LLM (Google Gemini) |

### 2.2 Target Users

- **Primary:** Licensed physicians, general practitioners, and specialist doctors in small-to-medium clinics
- **Secondary:** Nurses, clinic coordinators, and allied healthcare staff involved in documentation
- **Tertiary:** Medical educators and students (for learning clinical documentation workflows)

All users are expected to be qualified healthcare professionals who can independently verify and override AI-generated content.

### 2.3 Target Environment

- Small clinics and outpatient facilities in Tier-2 and Tier-3 cities across India
- Settings where electronic health record (EHR) adoption may be limited
- Environments where clinicians handle high patient volumes with limited administrative support
- Internet connectivity is required for LLM API calls; the rule engine operates offline

### 2.4 Supported Languages

- **Primary:** English
- **Secondary:** Hindi (transliterated), Tamil (transliterated)
- Language support for patient education material is provided through LLM prompting, not through dedicated translation models

---

## 3. Out-of-Scope Uses

The following uses are **explicitly prohibited** and fall outside the design boundaries of ClinicFlow AI:

| Prohibited Use | Rationale |
|---|---|
| **Medical Diagnosis** | The system is designed as non-diagnostic. It uses guardrailed language ("findings suggest," "consistent with") and never states "the diagnosis is." |
| **Treatment Decisions Without Human Oversight** | All outputs require mandatory review by a qualified healthcare professional before any clinical action is taken. |
| **Emergency Triage or Acute Care Decision-Making** | The system is not designed for time-critical clinical decisions. It has no real-time monitoring capability and depends on API latency. |
| **Prescription Generation** | The system does not generate, recommend, or modify prescriptions. Medication-related outputs are informational only. |
| **Processing Real Patient Data (Current Version)** | Version 1.0 operates exclusively on synthetic patient records. It has not been validated for use with real Protected Health Information (PHI). |
| **Autonomous Clinical Workflows** | The system must not be integrated into any workflow where AI output is acted upon without human review. |
| **Pediatric or Neonatal Care** | All synthetic patient profiles and clinical rules are designed for adult patients. Pediatric dosing, growth charts, and developmental guidelines are not included. |
| **Surgical or Procedural Planning** | No surgical, interventional, or procedural decision support is provided. |
| **Medico-Legal Documentation** | Outputs are drafts only and should not be used as final medico-legal records without thorough clinician review and editing. |

---

## 4. System Architecture and Components

ClinicFlow AI is a **hybrid system** that deliberately separates deterministic logic from generative AI to minimize risk and maximize transparency.

### 4.1 Architecture Overview

```
+-----------------------+       +-------------------+       +------------------+
|   Streamlit Frontend  | <---> |   FastAPI Backend  | <---> |  Synthetic Data  |
|   (app.py)            |       |   (api.py)         |       |  (patients.json) |
+-----------------------+       +-------------------+       +------------------+
                                       |          |
                                       v          v
                              +-----------+   +-------------+
                              | LLM Engine|   | Rule Engine  |
                              | (Gemini)  |   | (JSON-Logic) |
                              +-----------+   +-------------+
```

### 4.2 LLM Component

| Parameter | Value |
|---|---|
| **Model** | Google Gemini 2.0 Flash (`gemini-2.0-flash`) |
| **Provider** | Google (via `google-generativeai` SDK v0.8.3) |
| **Temperature** | 0.3 (low creativity, prioritizing factual consistency) |
| **Max Output Tokens** | 2,048 |
| **Output Format** | Structured JSON (enforced via prompt engineering) |
| **Fine-Tuning** | None -- uses the pre-trained Gemini model as-is |
| **System Prompt** | Includes explicit non-diagnostic guardrails (see Section 4.4) |

**Why Gemini 2.0 Flash?**
- Optimized for speed and cost-efficiency, suitable for prototype and clinic-scale deployments
- Supports structured output generation compatible with JSON parsing
- Adequate reasoning capability for clinical summarization tasks

### 4.3 Rule Engine Component

| Parameter | Value |
|---|---|
| **Engine** | JSON-Logic (`json-logic-qubit` v0.9.2) |
| **Total Rules** | 18 deterministic clinical rules |
| **Logic Type** | Pure Boolean logic -- no probabilistic reasoning, no ML |
| **Evaluation** | Each patient record is flattened and evaluated against all rules |
| **Sorting** | Triggered alerts are sorted by severity: HIGH > MEDIUM > LOW |

#### Complete Rule Inventory

| Rule ID | Category | Alert Name | Severity | Guideline Reference |
|---|---|---|---|---|
| DM-HBA1C-OVERDUE | Diabetes | HbA1c Test Overdue | HIGH | ADA Standards of Care 2024 -- Section 6 |
| DM-HBA1C-UNCONTROLLED | Diabetes | Uncontrolled Diabetes (HbA1c > 8%) | HIGH | ADA Standards of Care 2024 -- Section 9 |
| DM-RENAL-SCREEN | Diabetes | Annual Renal Screening Due for Diabetic Patient | MEDIUM | KDIGO 2024 Guidelines |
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

**Clinical categories covered:** Diabetes, Hypertension, Cardiovascular, Preventive, Endocrine, Renal, Respiratory, Hepatic, Metabolic, Nutritional.

### 4.4 System Prompt and Guardrails

The LLM operates under a mandatory system prompt that enforces the following rules at all times:

1. **Non-Diagnostic Identity:** The system is instructed: "You are NOT a doctor. You do NOT diagnose. Never say 'The diagnosis is X'."
2. **Guarded Language:** Outputs must use phrases like "Possible considerations for clinical review" instead of definitive diagnostic statements.
3. **Workflow-Only Scope:** All outputs are framed as workflow support to help healthcare professionals save time.
4. **Uncertainty Flagging:** The system must explicitly state when data is incomplete or missing.
5. **No Fabrication:** The system must never invent symptoms, conditions, or lab values not present in the input data.
6. **Synthetic Data Acknowledgment:** The system is reminded that all patient data is synthetic and for development purposes only.
7. **Human Verification Reminder:** Every output includes a reminder that AI content requires human verification.

### 4.5 Disclaimers

Every LLM-generated output includes the following disclaimer:

> *"DISCLAIMER: This is an AI-generated summary for clinical workflow support only. It does NOT constitute a medical diagnosis. All outputs must be reviewed and validated by a qualified healthcare professional before any clinical action."*

Patient education material includes an additional simplified disclaimer:

> *"This is an AI-generated health summary written in simple language. It is meant to help you understand your health better, but it is NOT medical advice. Always follow your doctor's instructions and ask them if you have questions."*

---

## 5. Training Data and Data Practices

### 5.1 LLM Training Data

| Aspect | Detail |
|---|---|
| **Pre-training Data** | Google Gemini is pre-trained by Google on a broad corpus of text data. ClinicFlow AI has no visibility into or control over the pre-training dataset. |
| **Fine-Tuning** | **None.** The Gemini model is used as-is with no task-specific fine-tuning. |
| **Prompt Engineering** | All task-specific behavior is achieved through structured system prompts and output format instructions. |

### 5.2 Application Data

| Aspect | Detail |
|---|---|
| **Patient Records** | 100% synthetic -- 10 patient profiles generated for development and demonstration purposes |
| **Real Patient Data** | **None.** No real PHI, no HIPAA-covered data, no data from actual clinical encounters |
| **Data Format** | JSON files stored locally (`data/patients.json`) |
| **Data Scope** | Common chronic conditions prevalent in India: Type 2 Diabetes, Hypertension, COPD, CKD, Anemia, Hypothyroidism, PCOS, Rheumatoid Arthritis, NAFLD, Depression, Migraine, Asthma, Osteoporosis |
| **Geographic Diversity** | Synthetic patients represent locations across Tamil Nadu, Madhya Pradesh, Uttar Pradesh, Rajasthan, Telangana, Gujarat, Punjab, Kerala, Karnataka, and West Bengal |
| **Demographic Range** | Ages 28-70, Male and Female, Tier-1/2/3 cities and rural settings |

### 5.3 Data Privacy Statement

- No real patient data is collected, stored, processed, or transmitted at any point in the system
- The synthetic dataset contains no identifiers that map to real individuals
- No user analytics, telemetry, or usage data is collected by the application
- LLM API calls transmit synthetic patient data to Google's Gemini API; users should review Google's data processing policies before any production consideration

---

## 6. Performance and Limitations

### 6.1 Rule Engine Performance

| Metric | Expected Performance | Rationale |
|---|---|---|
| **Accuracy** | 100% (deterministic) | Rules use Boolean logic with fixed thresholds derived from published clinical guidelines. Given correct input data, rule evaluation is deterministic and reproducible. |
| **Latency** | < 10 ms per patient | Pure in-memory computation with no external API dependencies. |
| **Coverage** | 18 rules across 10 clinical categories | Covers common chronic condition management scenarios relevant to Indian primary care. |
| **False Positives** | Possible if input data is stale or incorrect | Rules evaluate data at face value -- they cannot validate whether input lab values are accurate or current. |
| **False Negatives** | Possible for conditions outside the 18 rules | The rule set is intentionally limited; conditions not covered will produce no alerts. |

### 6.2 LLM Performance

| Metric | Status | Notes |
|---|---|---|
| **Factual Accuracy** | Not formally benchmarked | Subject to hallucination risk inherent in all LLMs. Mitigated by structured prompts, low temperature (0.3), and JSON output enforcement. |
| **Confidence Scores** | Self-reported by the LLM | Confidence scores (0.0-1.0) are included in every output but are **not externally calibrated**. They reflect the model's self-assessment of data completeness, not a validated probability. |
| **Structured Output Compliance** | High (observed) | JSON parsing fallback handles cases where the LLM produces malformed output. |
| **Latency** | Variable (1-10 seconds typical) | Dependent on Google Gemini API response times and network conditions. |
| **Availability** | Dependent on internet and API | Requires active internet connection and a valid Gemini API key. |

### 6.3 Known Limitations

| Limitation | Impact | Mitigation |
|---|---|---|
| **LLM Hallucination Risk** | The model may generate clinically plausible but incorrect statements, particularly for rare or complex conditions | Low temperature setting (0.3), structured JSON output, mandatory human review, explicit prompt instructions against fabrication |
| **Self-Reported Confidence Scores** | Confidence values may not accurately reflect true output reliability | Scores should be treated as informational only; clinicians must apply independent judgment |
| **Limited Language Support** | Full support for English only; Hindi and Tamil are provided through transliteration in LLM prompts, not through dedicated NLP pipelines | Language outputs should be reviewed by native speakers before patient distribution |
| **No Offline LLM Capability** | Clinical summarization, SOAP notes, and patient education features require internet connectivity | Rule engine operates fully offline; LLM features degrade gracefully with error messages when offline |
| **Limited Condition Coverage (Rules)** | Only 18 rules covering 10 clinical categories; many conditions and guidelines are not represented | The rule set is designed for common chronic conditions in Indian primary care; it is not comprehensive |
| **No Image or Signal Processing** | Cannot interpret medical images (X-rays, ECGs, pathology slides) or waveform data | System is text/data-only by design |
| **No Drug-Drug Interaction Checking** | Medication lists are summarized but not analyzed for interactions | Out of scope for current version; dedicated pharmacology databases should be used |
| **No Temporal Reasoning** | The system evaluates the latest snapshot of patient data; it does not track trends over time | Clinicians should review longitudinal trends independently |
| **Single Patient Context** | Each query processes one patient at a time; no cross-patient analysis or population health features | Designed for individual encounter-level support |

---

## 7. Ethical Considerations

### 7.1 Non-Diagnostic Design

ClinicFlow AI is **non-diagnostic by design**. This principle is enforced at multiple levels:

- **System prompt** explicitly forbids diagnostic language
- **Output structure** uses "findings suggest" and "consistent with" framing
- **Disclaimer** is appended to every AI-generated output
- **API responses** include `requires_human_review: true` flags
- **Frontend UI** displays disclaimers and synthetic data notices prominently

### 7.2 Human-in-the-Loop (Mandatory)

The system is designed with the assumption that a qualified healthcare professional will:

1. **Review** all AI-generated content before any clinical use
2. **Edit** SOAP notes and summaries as needed (the UI provides editable text fields)
3. **Override** any AI recommendation based on their clinical judgment
4. **Verify** all preventive care alerts against the patient's actual clinical context

There is no pathway in the system for AI-generated content to reach a patient or influence a clinical decision without human intermediation.

### 7.3 Transparency

- All 18 clinical rules are **fully visible** through the System Transparency feature in the UI and the `/api/system/rules` API endpoint
- Every rule includes its **clinical guideline reference** so clinicians can verify the source
- The **engine type** (LLM vs. Rule-Based) is clearly labeled on every output
- The system's **architecture, guardrails, and limitations** are documented in this Model Card

### 7.4 Bias Considerations

| Aspect | Current Status | Future Work |
|---|---|---|
| **Demographic Bias in LLM** | Google Gemini may carry biases from its pre-training data. No bias audit has been performed on ClinicFlow AI outputs. | Systematic bias testing across patient demographics (age, gender, geography, socioeconomic status) is planned for future versions. |
| **Rule Engine Bias** | Rules are based on published international and Indian clinical guidelines. Some guidelines may not fully account for Indian population-specific thresholds (e.g., BMI cutoffs for South Asian populations). | Review and adapt thresholds using India-specific epidemiological data (e.g., ICMR revised BMI categories). |
| **Language and Cultural Bias** | English-first design may disadvantage non-English-speaking clinicians and patients. Hindi/Tamil transliteration is LLM-generated and may not be clinically precise. | Expand language support with validated medical translations and regional language NLP capabilities. |
| **Socioeconomic Bias** | Synthetic patient profiles attempt to represent diverse Indian settings (rural, Tier-1/2/3), but may not capture the full spectrum of healthcare access disparities. | Include synthetic profiles reflecting a wider range of socioeconomic conditions and healthcare access patterns. |

### 7.5 Cultural Sensitivity

The system incorporates Indian healthcare context in the following ways:

- **Indian clinical guidelines** (IHG-III, ICMR) are used alongside international standards (ADA, ACC/AHA, WHO)
- **Indian dietary context** is considered in patient education (e.g., rice-heavy meals, Indian food examples in lifestyle recommendations)
- **Indian geographic diversity** is represented in synthetic patient profiles (10 states/regions)
- **Tier-2/3 clinic context** informs the system design, acknowledging limited EHR infrastructure

### 7.6 Consent and Autonomy

- The current version uses only synthetic data, so patient consent is not applicable
- If adapted for real patient data in the future, appropriate informed consent mechanisms must be implemented
- Healthcare professionals using the system should understand its capabilities and limitations (this Model Card serves that purpose)

---

## 8. Evaluation Metrics

### 8.1 Prototype Validation Framework

The following metrics are defined for evaluating ClinicFlow AI during the prototype validation phase:

| Metric | Measurement Method | Target | Status |
|---|---|---|---|
| **Time Saved (SOAP Notes)** | Compare time to write a SOAP note manually vs. using AI-assisted generation (edit-to-final) | 50% reduction in documentation time | Pending -- requires user study |
| **Time Saved (Clinical Summary)** | Compare time to manually synthesize a case summary vs. reviewing and editing an AI draft | 40% reduction | Pending -- requires user study |
| **Rule Engine Accuracy** | Verify all 18 rules trigger correctly on known test data with expected lab values and conditions | 100% (deterministic) | Expected -- verifiable through unit testing |
| **Rule Engine Coverage** | Assess percentage of common chronic condition guidelines represented by the rule set | Baseline: 18 rules across 10 categories | Established |
| **LLM Output Structure Compliance** | Percentage of LLM responses that parse as valid JSON matching the expected schema | > 95% | Pending -- requires systematic testing |
| **Hallucination Rate** | Manual clinician review of LLM outputs to identify fabricated symptoms, conditions, or lab values | < 5% of outputs contain any fabricated content | Pending -- requires expert review |
| **Disclaimer Presence** | Verify that every AI-generated output includes the required disclaimer | 100% | Implemented in code |
| **Guardrail Compliance** | Review LLM outputs for diagnostic language violations (e.g., "the diagnosis is") | 0 violations per 100 outputs | Pending -- requires systematic audit |
| **Patient Education Readability** | Assess reading level of patient education output using standard readability metrics | 6th grade reading level | Pending -- requires readability analysis |
| **System Availability** | Uptime of the API backend and LLM API connectivity | > 99% (backend), dependent on Google API (LLM) | Backend: controllable; LLM: external dependency |

### 8.2 Evaluation Limitations

- No formal clinical validation has been performed with real patients or in real clinical settings
- Hallucination assessment requires manual expert review -- no automated hallucination detection is currently implemented
- Confidence score calibration has not been validated against ground truth
- Time-saving metrics require controlled user studies with practicing clinicians

---

## 9. Risk Mitigation

### 9.1 Risk Assessment Matrix

| Risk | Severity | Likelihood | Impact Description | Mitigation Strategy |
|---|---|---|---|---|
| **LLM Hallucination** | High | Medium | AI generates clinically plausible but incorrect information (e.g., fabricated lab values, incorrect drug names) | Low temperature (0.3); structured JSON output; system prompt forbids fabrication; mandatory human review; confidence scoring; disclaimer on every output |
| **Clinical Over-Reliance** | High | Medium | Clinician treats AI output as authoritative without independent verification, leading to clinical errors | Prominent disclaimers; "requires_human_review" flags in API responses; editable SOAP notes (not auto-finalized); training and awareness documentation (this Model Card) |
| **Data Privacy Breach** | High | Low (current version) | Real patient data is inadvertently processed through the LLM API, exposing PHI to third-party services | Current version uses only synthetic data; no real data input pathways exist; future versions must implement data anonymization, encryption, and HIPAA/DPDPA compliance before processing real data |
| **Bias in Clinical Recommendations** | Medium | Medium | LLM outputs or rule thresholds may not account for population-specific variations, leading to inappropriate recommendations for certain demographics | Rules cite published guidelines; Indian-specific guidelines (IHG-III, ICMR) included; bias testing planned for future versions; clinician review serves as bias check |
| **System Unavailability** | Medium | Medium | Internet outage or Gemini API downtime renders LLM features unusable during patient encounters | Rule engine operates fully offline; LLM features degrade gracefully with error messages; clinicians should not depend on AI availability for critical workflows |
| **Prompt Injection** | Medium | Low | Malicious or adversarial input in consultation notes could manipulate LLM output | Input is passed through structured prompts with strong system instructions; future versions should implement input sanitization and validation |
| **Outdated Clinical Guidelines** | Medium | Low | Rule thresholds or guideline references become outdated as medical knowledge evolves | All rules include explicit guideline references with publication years; periodic review schedule should be established |
| **Misuse as Diagnostic Tool** | High | Low | System is deployed or marketed as a diagnostic tool despite explicit disclaimers | Non-diagnostic design is enforced at system prompt, API, and UI levels; this Model Card documents prohibited uses; licensing terms should restrict diagnostic use |
| **Patient Misunderstanding** | Medium | Medium | Patients receiving AI-generated education material misinterpret content as personalized medical advice | Patient education includes simplified disclaimer; material is intended to be reviewed by clinician before distribution; warm but cautious language is enforced |

### 9.2 Incident Response

For the prototype phase:
- Any identified hallucination, guardrail violation, or incorrect rule trigger should be documented and reported
- LLM prompt adjustments can be made without system redeployment (configuration-level change)
- Rule engine updates require code changes and should be reviewed against current clinical guidelines

---

## 10. Regulatory and Compliance Notes

### 10.1 Current Regulatory Status

ClinicFlow AI v1.0 is a **prototype/educational tool** and has not been submitted for regulatory approval under any jurisdiction. It does not meet the definition of a medical device under:

- **India:** Central Drugs Standard Control Organisation (CDSCO) / Medical Device Rules 2017
- **USA:** FDA Software as a Medical Device (SaMD) framework
- **EU:** EU Medical Device Regulation (MDR) 2017/745

### 10.2 Compliance Considerations for Future Versions

If ClinicFlow AI is developed toward production deployment with real patient data, the following compliance areas must be addressed:

| Area | Requirement |
|---|---|
| **India DPDPA (2023)** | Data Protection Impact Assessment; consent management for patient data; data localization requirements |
| **HIPAA (if US patients)** | Business Associate Agreements with Google (Gemini API); PHI encryption at rest and in transit; access controls and audit logging |
| **ABDM Integration** | Alignment with Ayushman Bharat Digital Mission (ABDM) standards for interoperability if integrated into India's health digital ecosystem |
| **Clinical Validation** | Prospective clinical validation study with IRB/Ethics Committee approval before deployment with real patients |
| **Explainability** | Enhanced explainability features for LLM outputs beyond confidence scores |

---

## 11. Contact and Maintenance

| Field | Detail |
|---|---|
| **Developed By** | Sendrain Infotech |
| **Purpose** | Educational prototype and research demonstration |
| **Version** | 1.0.0 |
| **Repository** | ClinicFlowAI |
| **Technology Dependencies** | Python 3.x, FastAPI 0.115.0, Streamlit 1.38.0, Google Generative AI SDK 0.8.3, json-logic-qubit 0.9.2 |
| **Maintenance Cadence** | As-needed for prototype iteration; no production SLA |

### Responsibility Statement

This system is provided as-is for educational and demonstration purposes. The developers do not assume liability for any clinical decisions made based on the system's output. Users are solely responsible for verifying all AI-generated content against their professional clinical judgment and applicable standards of care.

---

## 12. Changelog

| Version | Date | Changes |
|---|---|---|
| 1.0.0 | 2026-02-24 | Initial release -- Hybrid AI system with 18 clinical rules, LLM integration (Gemini 2.0 Flash), Streamlit dashboard, 10 synthetic patient profiles |

---

*This Model Card follows the structure recommended by [Mitchell et al., 2019 ("Model Cards for Model Reporting")](https://arxiv.org/abs/1810.03993) and is informed by [Microsoft's Transparency Note guidelines](https://learn.microsoft.com/en-us/azure/ai-services/responsible-use-of-ai-overview) and [Google's Model Card framework](https://modelcards.withgoogle.com/about). It is intended to provide clear, accessible documentation of the system's capabilities, limitations, and responsible use expectations.*
