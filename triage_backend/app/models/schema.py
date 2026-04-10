from typing import List, Optional

from pydantic import BaseModel


class PatientInput(BaseModel):
    age: int
    symptoms: List[str]
    pain_level: int  # 1-10
    has_chest_pain: bool = False
    shortness_of_breath: bool = False
    fever: bool = False
    language: Optional[str] = "en"


class TriageOutput(BaseModel):
    category: str
    urgency_score: int
    room: str
    estimated_wait_minutes: int
    questions_asked: List[str]
