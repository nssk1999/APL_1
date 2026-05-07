from typing import Dict
from models import DecisionSubmit
from simulation import simulator

# In-memory leaderboard
# Format: {"user123": 150}
leaderboard_data: Dict[str, int] = {}

# Rules for scoring
SCORING_RULES = {
    "bowler_change": {
        "exact_match": 50,
        "similar_profile": 20  # e.g., both fast bowlers (simplified for MVP)
    },
    "field_placement": {
         "exact_match": 30,
         "strategic_match": 10
    }
}

# Simplified Profiles for MVP
BOWLER_PROFILES = {
    "Siraj": "fast",
    "Yash Dayal": "fast",
    "Karn Sharma": "spin",
    "Maxwell": "spin"
}

def process_decision(decision: DecisionSubmit):
    actual_value = simulator.get_actual_decision(decision.over_number, decision.decision_type)
    
    if not actual_value:
        return {"status": "error", "message": "Could not verify decision yet or invalid over."}

    points_awarded = 0
    
    if decision.decision_value.lower() == actual_value.lower():
        points_awarded = SCORING_RULES[decision.decision_type]["exact_match"]
    elif decision.decision_type == "bowler_change":
        # Check profile
        user_profile = BOWLER_PROFILES.get(decision.decision_value, "unknown")
        actual_profile = BOWLER_PROFILES.get(actual_value, "unknown")
        if user_profile == actual_profile and user_profile != "unknown":
             points_awarded = SCORING_RULES[decision.decision_type]["similar_profile"]

    # Update leaderboard
    user_id = decision.user_id
    if user_id not in leaderboard_data:
        leaderboard_data[user_id] = 0
    leaderboard_data[user_id] += points_awarded

    return {
        "status": "success", 
        "points_awarded": points_awarded, 
        "actual_decision": actual_value,
        "new_total": leaderboard_data[user_id]
    }

def get_leaderboard():
    sorted_lb = sorted(leaderboard_data.items(), key=lambda item: item[1], reverse=True)
    return [{"user_id": k, "score": v} for k, v in sorted_lb]
