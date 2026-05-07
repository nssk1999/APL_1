from pydantic import BaseModel
from typing import Optional, List, Dict

class MatchState(BaseModel):
    over: int
    ball: int
    runs: int
    wickets: int
    batsman_striker: str
    batsman_non_striker: str
    bowler: str
    status: str # 'active', 'over_completed', 'match_completed'
    current_field_position: Optional[str] = None

class DecisionSubmit(BaseModel):
    user_id: str
    decision_type: str # 'bowler_change', 'field_placement'
    decision_value: str
    over_number: int

class UserScore(BaseModel):
    user_id: str
    score: int

class Leaderboard(BaseModel):
    leaderboard: List[UserScore]
