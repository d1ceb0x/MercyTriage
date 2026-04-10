import random
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Voice Triage Demo")

# ----------------------------
# CORS (frontend support)
# ----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------
# STATE
# ----------------------------
STATE = {
    "step": 0,
    "q1": None,
    "q2": None,
    "q3": None,
    "q4": None,
    "q5": None,
}

QUESTIONS = [
    "What is your main symptom?",
    "Where exactly is the pain or issue located?",
    "How would you describe it (sharp, dull, crushing, burning, etc.)?",
    "When did it start?",
    "Do you have any other symptoms (e.g. nausea, dizziness, arm/neck pain)?",
]


class VoiceInput(BaseModel):
    text: str


# ----------------------------
# HELPERS
# ----------------------------
def is_bad_input(text: str) -> bool:
    text = text.strip().lower()
    return len(text) < 2 or text in [
        "...",
        "?",
        "unknown",
        "uh",
        "huh",
        "no idea",
        "idk",
    ]


def reset_state():
    global STATE
    STATE = {
        "step": 0,
        "q1": None,
        "q2": None,
        "q3": None,
        "q4": None,
        "q5": None,
    }


def generate_ticket():
    return f"TRIAGE-{int(time.time())}-{random.randint(100, 999)}"


def estimate_eta(text_blob):
    text_blob = text_blob.lower()

    if any(
        x in text_blob
        for x in ["chest", "crushing", "radiating", "arm", "neck", "collapse"]
    ):
        return "0–5 min (Immediate)"
    elif any(x in text_blob for x in ["dizzy", "short", "breath"]):
        return "10–20 min"
    else:
        return "30–60 min"


# ----------------------------
# ENDPOINTS
# ----------------------------
@app.post("/voice")
def voice_endpoint(data: VoiceInput):
    global STATE

    text = data.text

    if is_bad_input(text):
        return {
            "status": "repeat",
            "step": STATE["step"],
            "question": QUESTIONS[STATE["step"]],
        }

    step = STATE["step"]

    # store answers per step
    if step == 0:
        STATE["q1"] = text
    elif step == 1:
        STATE["q2"] = text
    elif step == 2:
        STATE["q3"] = text
    elif step == 3:
        STATE["q4"] = text
    elif step == 4:
        STATE["q5"] = text

    STATE["step"] += 1

    # still collecting data
    if STATE["step"] < 5:
        return {
            "status": "next",
            "step": STATE["step"],
            "question": QUESTIONS[STATE["step"]],
        }

    # ----------------------------
    # FINAL REPORT (NO DIAGNOSIS)
    # ----------------------------
    full_text = " ".join([str(v or "") for v in STATE.values()])

    ticket = generate_ticket()
    eta = estimate_eta(full_text)

    record = {
        "ticket_id": ticket,
        "status": "intake_complete",
        "arrival_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "patient_responses": {
            "symptom": STATE["q1"],
            "location": STATE["q2"],
            "description": STATE["q3"],
            "onset_time": STATE["q4"],
            "additional_info": STATE["q5"],
        },
        "case_summary": {
            "total_inputs_collected": 5,
            "completeness": "complete",
            "triage_stage": "initial_intake",
        },
        "routing": {"estimated_wait_time": eta, "destination": "clinical_review_queue"},
    }

    return {"status": "complete", "ticket": ticket, "eta": eta, "record": record}


@app.get("/reset")
def reset():
    reset_state()
    return {"status": "reset"}
