def next_question(state: dict):

    if not state.get("chest_pain"):
        return "Are you experiencing chest pain?"

    if state.get("chest_pain") and "pain_type" not in state:
        return "What type of chest pain? (sharp, dull, pressure)"

    if state.get("breathing_issue"):
        return "Are you struggling to breathe right now?"

    return "Do you have any other symptoms?"
