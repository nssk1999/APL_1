"""
One-time script to seed Firestore with dummy IPL match data.
Run once: python seed_firestore.py
"""
from firebase_client import init_firebase, get_db, get_status

# Dummy match data
dummy_match = {
    "match_id": "rcb_vs_srh_2024_final",
    "team1": "Royal Challengers Bangalore",
    "team2": "Sunrisers Hyderabad",
    "venue": "M. Chinnaswamy Stadium, Bengaluru",
    "date": "2024-05-26",
    "status": "completed",
    "result": "SRH won by 4 runs"
}

dummy_players = {
    "rcb": [
        {"name": "Virat Kohli", "role": "batsman", "avg": 36.2, "sr": 130.0},
        {"name": "Faf du Plessis", "role": "batsman", "avg": 32.5, "sr": 135.2},
        {"name": "Glenn Maxwell", "role": "allrounder", "avg": 22.0, "sr": 155.0},
        {"name": "Mohammed Siraj", "role": "fast", "economy": 8.9, "wickets": 19},
        {"name": "Yash Dayal", "role": "fast", "economy": 9.5, "wickets": 12},
        {"name": "Karn Sharma", "role": "spin", "economy": 7.2, "wickets": 8},
    ],
    "srh": [
        {"name": "Travis Head", "role": "batsman", "avg": 45.8, "sr": 190.0},
        {"name": "Heinrich Klaasen", "role": "batsman", "avg": 42.3, "sr": 175.0},
        {"name": "Abdul Samad", "role": "allrounder", "avg": 21.0, "sr": 160.0},
        {"name": "Pat Cummins", "role": "fast", "economy": 8.2, "wickets": 17},
        {"name": "Bhuvneshwar Kumar", "role": "fast", "economy": 8.0, "wickets": 15},
        {"name": "Shahbaz Ahmed", "role": "spin", "economy": 7.8, "wickets": 10},
    ]
}

dummy_tactical_history = [
    {"over": 18, "actual_bowler": "Siraj", "context": "death_over", "wickets_in_over": 0, "runs_conceded": 15},
    {"over": 19, "actual_bowler": "Yash Dayal", "context": "death_over", "wickets_in_over": 2, "runs_conceded": 17},
]

def seed():
    init_firebase()
    if not get_status():
        print("Firebase not connected. Please provide serviceAccountKey.json first.")
        return

    db = get_db()

    # Seed match data
    db.collection("matches").document("rcb_vs_srh_2024_final").set(dummy_match)
    print("✓ Match document seeded.")

    # Seed players
    for team, players in dummy_players.items():
        for player in players:
            db.collection("players").document(f"{team}_{player['name'].replace(' ', '_')}").set({
                "team": team, **player
            })
    print("✓ Player documents seeded.")

    # Seed tactical history
    for event in dummy_tactical_history:
        db.collection("tactical_history").add(event)
    print("✓ Tactical history seeded.")

    print("\nAll done! Open Firebase Console to verify the data.")

if __name__ == "__main__":
    seed()
