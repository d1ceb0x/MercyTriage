from app.models.schema import PatientInput, TriageOutput
from app.services.triage_engine import get_triage_decision
from fastapi import FastAPI

app = FastAPI(title="AI Triage Backend")


@app.post("/triage", response_model=TriageOutput)
def triage(patient: PatientInput):
    result = get_triage_decision(patient)
    return result
