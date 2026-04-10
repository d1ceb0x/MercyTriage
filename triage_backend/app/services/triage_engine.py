from app.models.schema import PatientInput, TriageOutput


def get_triage_decision(patient: PatientInput):

    questions = []

    # --- Step 1: Critical symptoms (FLOWCHART LOGIC) ---
    if patient.shortness_of_breath:
        category = "EMERGENCY"
        urgency = 10
        room = "Resus"
        questions.append("Checked respiratory distress")

    elif patient.has_chest_pain and patient.pain_level >= 7:
        category = "URGENT"
        urgency = 8
        room = "Fast Track"
        questions.append("Chest pain severity assessed")

    elif patient.fever and patient.pain_level <= 5:
        category = "STANDARD"
        urgency = 4
        room = "General"
        questions.append("Fever assessed")

    else:
        category = "NON-URGENT"
        urgency = 2
        room = "Waiting Area"
        questions.append("Basic screening completed")

    wait_time = max(5, (10 - urgency) * 12)

    return TriageOutput(
        category=category,
        urgency_score=urgency,
        room=room,
        estimated_wait_minutes=wait_time,
        questions_asked=questions,
    )
