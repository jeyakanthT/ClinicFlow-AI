# ClinicFlow AI – System Design Document

## 1. High-Level Architecture

```
┌─────────────────────────────────────────┐
│         Frontend Layer                  │
│    (React / Streamlit)                  │
│  - Patient Dashboard                    │
│  - Summary View                         │
│  - SOAP Generator                       │
│  - Alerts Panel                         │
└──────────────┬──────────────────────────┘
               │ REST API
               ▼
┌─────────────────────────────────────────┐
│         FastAPI Backend                 │
│  - Request Validation                   │
│  - Authentication                       │
│  - Response Formatting                  │
└──────────────┬──────────────────────────┘
               │
       ┌───────┼───────┐
       ▼       ▼       ▼
┌──────────┐ ┌────┐ ┌──────────┐
│Summarizer│ │SOAP│ │Education │
│  Engine  │ │Eng.│ │  Engine  │
└─────┬────┘ └──┬─┘ └────┬─────┘
      │         │        │
      └─────────┼────────┘
                ▼
┌─────────────────────────────────────────┐
│      LLM API Integration Layer          │
│  - Prompt Templates                     │
│  - Structured JSON Output               │
│  - Token Management                     │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│    Validation & Guardrails Layer        │
│  - Output Validation                    │
│  - Confidence Scoring                   │
│  - Safety Checks                        │
└──────────────┬──────────────────────────┘
               │
       ┌───────┼───────┐
       ▼       ▼       ▼
┌──────────┐ ┌────────┐ ┌──────────┐
│Synthetic │ │ Rules  │ │  Cache   │
│   EMR    │ │ Engine │ │  Layer   │
│    DB    │ │        │ │          │
└──────────┘ └────────┘ └──────────┘
```

## 2. System Components

### 2.1 Frontend Layer

**Technology**: React (preferred) or Streamlit (rapid prototyping)

**Key Features**:
- Patient list dashboard with search and filters
- Patient detail view with comprehensive medical history
- "Generate Summary" button with loading states
- "Generate SOAP Note" button
- Preventive alerts panel with priority indicators
- Patient education content viewer
- Disclaimer banner ("Not a medical device")

**UI Components**:
- `PatientList`: Displays all synthetic patients
- `PatientDetail`: Shows individual patient data
- `SummaryPanel`: Renders AI-generated summaries
- `SOAPNoteViewer`: Displays structured SOAP notes
- `AlertsWidget`: Shows preventive care reminders
- `EducationPanel`: Patient-friendly explanations

### 2.2 API Layer (FastAPI)

**Core Endpoints**:

```python
POST /api/v1/summarize
  Request: { patient_id: string }
  Response: { summary: string, confidence: float, timestamp: string }

POST /api/v1/generate-soap
  Request: { patient_id: string, encounter_context: object }
  Response: { soap: { S, O, A, P }, confidence: float }

POST /api/v1/generate-education
  Request: { patient_id: string, topic: string }
  Response: { content: string, reading_level: int }

GET /api/v1/patients
  Response: { patients: array }

GET /api/v1/patients/{patient_id}
  Response: { patient: object }

GET /api/v1/alerts/{patient_id}
  Response: { alerts: array, priority_count: object }
```

**Middleware**:
- Request validation (Pydantic models)
- Rate limiting
- Error handling and logging
- CORS configuration

### 2.3 AI Engine Layer

#### 2.3.1 Summarizer Engine

**Purpose**: Generate concise clinical summaries from patient data

**Process**:
1. Fetch patient demographics, conditions, labs, medications
2. Build structured prompt with patient context
3. Call LLM API with JSON schema enforcement
4. Parse and validate response
5. Calculate confidence score
6. Return formatted summary

**Prompt Template**:
```
You are a clinical documentation assistant. Generate a concise summary.

Patient Data:
- Age: {age}, Gender: {gender}
- Conditions: {conditions}
- Recent Labs: {labs}
- Medications: {medications}

Requirements:
- Do NOT diagnose
- Highlight risk factors
- Suggest follow-up actions
- Output JSON: { summary, risk_flags, follow_ups, confidence }
```

#### 2.3.2 SOAP Engine

**Purpose**: Generate structured SOAP notes

**Output Schema**:
```json
{
  "subjective": "Patient-reported symptoms and history",
  "objective": "Clinical findings, vitals, lab results",
  "assessment": "Clinical interpretation (non-diagnostic)",
  "plan": "Evidence-based recommendations",
  "confidence": 0.85
}
```

#### 2.3.3 Education Engine

**Purpose**: Convert medical terminology to plain language

**Features**:
- Readability scoring (target: grade 8-10)
- Bullet-point formatting
- Lifestyle recommendations
- Visual metaphors for complex concepts

### 2.4 Validation & Guardrails Layer

**Safety Checks**:
```python
def validate_output(text: str) -> tuple[bool, list[str]]:
    """Validate AI output for safety compliance"""
    violations = []
    
    # Check for diagnostic language
    diagnostic_terms = ["diagnosed with", "you have", "confirmed diagnosis"]
    if any(term in text.lower() for term in diagnostic_terms):
        violations.append("Contains diagnostic language")
    
    # Check for treatment recommendations without disclaimers
    treatment_terms = ["prescribe", "take this medication", "start treatment"]
    if any(term in text.lower() for term in treatment_terms):
        if "consult your doctor" not in text.lower():
            violations.append("Treatment recommendation without disclaimer")
    
    # Validate JSON structure
    try:
        json.loads(text)
    except:
        violations.append("Invalid JSON format")
    
    return len(violations) == 0, violations
```

**Confidence Scoring**:
- Based on data completeness
- LLM response consistency
- Rule-based validation results

## 3. Rule-Based Preventive Engine

**Purpose**: Generate evidence-based preventive care alerts

**Implementation**:

```python
class PreventiveEngine:
    def generate_alerts(self, patient: Patient) -> list[Alert]:
        alerts = []
        
        # Diabetes management
        if patient.has_condition("diabetes"):
            hba1c = patient.get_latest_lab("HbA1c")
            if hba1c and hba1c.value > 7.0:
                alerts.append(Alert(
                    priority="high",
                    message="HbA1c elevated. Repeat in 3 months.",
                    guideline="ADA 2024"
                ))
            
            if patient.age > 40:
                last_eye_exam = patient.get_last_procedure("retinal_exam")
                if not last_eye_exam or days_since(last_eye_exam) > 365:
                    alerts.append(Alert(
                        priority="medium",
                        message="Annual retinal exam recommended",
                        guideline="ADA 2024"
                    ))
        
        # Cardiovascular risk
        ldl = patient.get_latest_lab("LDL")
        if ldl and ldl.value > 160:
            alerts.append(Alert(
                priority="high",
                message="LDL elevated. Lipid management review required.",
                guideline="ACC/AHA 2023"
            ))
        
        # Preventive screenings by age
        if patient.age >= 50 and patient.age <= 75:
            last_colonoscopy = patient.get_last_procedure("colonoscopy")
            if not last_colonoscopy or years_since(last_colonoscopy) > 10:
                alerts.append(Alert(
                    priority="medium",
                    message="Colorectal cancer screening due",
                    guideline="USPSTF"
                ))
        
        return sorted(alerts, key=lambda x: x.priority)
```

**Benefits**:
- Deterministic, explainable logic
- No hallucination risk
- Guideline-based recommendations
- Easy to audit and update

## 4. Data Design

### 4.1 Database Schema

**Technology**: SQLite (development) / PostgreSQL (production)

```sql
-- Patients table
CREATE TABLE patients (
    id INTEGER PRIMARY KEY,
    age INTEGER NOT NULL,
    gender VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Conditions table
CREATE TABLE conditions (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    condition VARCHAR(255) NOT NULL,
    diagnosed_date DATE,
    status VARCHAR(20) DEFAULT 'active'
);

-- Labs table
CREATE TABLE labs (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    lab_name VARCHAR(100) NOT NULL,
    value FLOAT NOT NULL,
    unit VARCHAR(20),
    date DATE NOT NULL,
    reference_range VARCHAR(50)
);

-- Medications table
CREATE TABLE medications (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    medication VARCHAR(255) NOT NULL,
    dosage VARCHAR(100),
    frequency VARCHAR(50),
    start_date DATE,
    end_date DATE
);

-- Procedures table
CREATE TABLE procedures (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    procedure_name VARCHAR(255) NOT NULL,
    date DATE NOT NULL,
    notes TEXT
);

-- Generated summaries (cache)
CREATE TABLE summaries (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    summary_type VARCHAR(50),
    content TEXT NOT NULL,
    confidence FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 4.2 Synthetic Data Generation

**Approach**: Use Faker library + medical data templates

```python
from faker import Faker
import random

def generate_synthetic_patient():
    fake = Faker()
    return {
        "age": random.randint(25, 85),
        "gender": random.choice(["Male", "Female"]),
        "conditions": random.sample([
            "Type 2 Diabetes",
            "Hypertension",
            "Hyperlipidemia",
            "Asthma"
        ], k=random.randint(1, 3)),
        "labs": generate_realistic_labs(),
        "medications": generate_medications()
    }
```

## 5. LLM Integration Strategy

**Provider Options**:
- OpenAI GPT-4 (primary)
- Anthropic Claude (alternative)
- AWS Bedrock (cost-effective)

**Optimization Techniques**:
- Prompt caching for repeated contexts
- Structured output mode (JSON schema)
- Token budget management
- Response streaming for better UX

**Example Integration**:

```python
import openai

class LLMService:
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)
    
    def generate_summary(self, patient_data: dict) -> dict:
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": format_patient_data(patient_data)}
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=500
        )
        
        return json.loads(response.choices[0].message.content)
```

## 6. Responsible AI Implementation

### 6.1 Guardrail Mechanisms

1. **Prompt Engineering**: Explicit instructions to avoid diagnosis
2. **Output Validation**: Post-processing checks for prohibited content
3. **Confidence Scoring**: Transparency about AI certainty
4. **Human-in-the-Loop**: All outputs require review before clinical use
5. **Disclaimer UI**: Persistent warning banners

### 6.2 Monitoring & Logging

```python
class AIMonitor:
    def log_generation(self, request, response, validation_result):
        log_entry = {
            "timestamp": datetime.now(),
            "patient_id": request.patient_id,
            "model": "gpt-4",
            "tokens_used": response.usage.total_tokens,
            "confidence": response.confidence,
            "validation_passed": validation_result.passed,
            "violations": validation_result.violations
        }
        # Store in monitoring database
```

## 7. Deployment Architecture (AWS)

### 7.1 Infrastructure Components

```
┌─────────────────────────────────────────┐
│     AWS Amplify (Frontend Hosting)      │
└──────────────┬──────────────────────────┘
               │ HTTPS
               ▼
┌─────────────────────────────────────────┐
│   API Gateway + Lambda (Backend)        │
│   - FastAPI on AWS Lambda               │
│   - Auto-scaling                        │
└──────────────┬──────────────────────────┘
               │
       ┌───────┼───────┐
       ▼       ▼       ▼
┌──────────┐ ┌────────┐ ┌──────────┐
│   RDS    │ │Secrets │ │CloudWatch│
│(Optional)│ │Manager │ │  Logs    │
└──────────┘ └────────┘ └──────────┘
```

### 7.2 Cost Optimization

- Use AWS Lambda for serverless compute (free tier: 1M requests/month)
- SQLite for development, RDS only if needed
- CloudWatch free tier for logging
- Amplify free tier for frontend hosting
- Minimize LLM API calls through caching

### 7.3 Security

- IAM roles with least privilege
- API Gateway authentication
- Secrets Manager for API keys
- VPC for database (if using RDS)
- HTTPS only

## 8. Testing Strategy

### 8.1 Unit Tests
- Individual engine components
- Validation functions
- Rule-based alert logic

### 8.2 Integration Tests
- End-to-end API workflows
- LLM integration mocking
- Database operations

### 8.3 Safety Tests
- Guardrail effectiveness
- Prohibited content detection
- Confidence score accuracy

## 9. Future Scalability

### 9.1 Phase 2 Enhancements
- EHR integration (HL7 FHIR)
- Multi-language support
- Voice input for clinical notes
- Mobile application

### 9.2 Phase 3 Vision
- Insurance documentation automation
- Research paper summarization
- Rural telemedicine expansion
- Real-time clinical decision support

## 10. Development Roadmap

**Week 1**: Backend + Database
- Set up FastAPI project
- Create synthetic data generator
- Implement database schema

**Week 2**: AI Integration
- LLM API integration
- Prompt engineering
- Guardrail implementation

**Week 3**: Frontend + Testing
- Build React UI
- Integration testing
- Safety validation

**Week 4**: Deployment + Demo
- AWS deployment
- Documentation
- Demo preparation
