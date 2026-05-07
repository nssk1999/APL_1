import asyncio
import logging
from typing import List, Dict
from models import MatchState
from scraper import live_scraper

logger = logging.getLogger(__name__)

# Mock Data for RCB vs SRH Thriller (Fallback)
mock_match_events = [
    # 19th Over - Bowler: Mohammed Siraj
    {"over": 18, "ball": 1, "runs": 1, "wickets": 0, "striker": "Klaasen", "non_striker": "Head", "bowler": "Siraj", "actual_field": "deep_point"},
    {"over": 18, "ball": 2, "runs": 6, "wickets": 0, "striker": "Head", "non_striker": "Klaasen", "bowler": "Siraj", "actual_field": "long_on"},
    {"over": 18, "ball": 3, "runs": 4, "wickets": 0, "striker": "Head", "non_striker": "Klaasen", "bowler": "Siraj", "actual_field": "deep_mid_wicket"},
    {"over": 18, "ball": 4, "runs": 1, "wickets": 0, "striker": "Head", "non_striker": "Klaasen", "bowler": "Siraj", "actual_field": "sweeper_cover"},
    {"over": 18, "ball": 5, "runs": 2, "wickets": 0, "striker": "Klaasen", "non_striker": "Head", "bowler": "Siraj", "actual_field": "long_off"},
    {"over": 18, "ball": 6, "runs": 1, "wickets": 0, "striker": "Klaasen", "non_striker": "Head", "bowler": "Siraj", "actual_field": "deep_square_leg"},
    
    # 20th Over
    {"over": 19, "ball": 1, "runs": 0, "wickets": 1, "striker": "Head", "non_striker": "Klaasen", "bowler": "Yash Dayal", "actual_field": "fine_leg_up"},
    {"over": 19, "ball": 2, "runs": 1, "wickets": 0, "striker": "Samad", "non_striker": "Klaasen", "bowler": "Yash Dayal", "actual_field": "third_man_up"},
    {"over": 19, "ball": 3, "runs": 6, "wickets": 0, "striker": "Klaasen", "non_striker": "Samad", "bowler": "Yash Dayal", "actual_field": "long_on_back"},
    {"over": 19, "ball": 4, "runs": 6, "wickets": 0, "striker": "Klaasen", "non_striker": "Samad", "bowler": "Yash Dayal", "actual_field": "deep_mid_wicket"},
    {"over": 19, "ball": 5, "runs": 4, "wickets": 0, "striker": "Klaasen", "non_striker": "Samad", "bowler": "Yash Dayal", "actual_field": "point_back"},
    {"over": 19, "ball": 6, "runs": 0, "wickets": 1, "striker": "Klaasen", "non_striker": "Samad", "bowler": "Yash Dayal", "actual_field": "long_off_up"}
]

class MatchSimulation:
    def __init__(self):
        self.current_event_index = 0
        self.total_runs = 230
        self.total_wickets = 4
        self.is_running = False
        self.state: MatchState = None
        self.use_live_data = True
        self._initialize_state()

    def _initialize_state(self):
        self._update_from_mock()

    async def run(self):
        self.is_running = True
        while self.is_running:
            if self.use_live_data:
                live_data = live_scraper.fetch_live_match_data()
                if live_data:
                    logger.info(f"Using Live Data: {live_data['raw_score']}")
                    self.state = MatchState(
                        over=live_data['over'],
                        ball=live_data['ball'],
                        runs=live_data['runs'],
                        wickets=live_data['wickets'],
                        batsman_striker=f"{live_data['team1']} vs {live_data['team2']} - {live_data['raw_score']}",
                        batsman_non_striker="Live data active",
                        bowler="Live data active",
                        status=live_data['status']
                    )
                else:
                    logger.warning("Live data failed, falling back to mock progression")
                    self.use_live_data = False
                    
            if not self.use_live_data:
                if self.current_event_index < len(mock_match_events):
                    self.progress_match_mock()
                else:
                    self.state.status = "match_completed"
            
            await asyncio.sleep(5)

    def _update_from_mock(self):
        if len(mock_match_events) > 0:
            first_event = mock_match_events[0]
            self.state = MatchState(
                over=first_event["over"],
                ball=0,
                runs=self.total_runs,
                wickets=self.total_wickets,
                batsman_striker=first_event["striker"],
                batsman_non_striker=first_event["non_striker"],
                bowler=first_event["bowler"],
                status="active",
                current_field_position=first_event.get("actual_field")
            )

    def progress_match_mock(self):
        event = mock_match_events[self.current_event_index]
        self.total_runs += event["runs"]
        self.total_wickets += event["wickets"]
        
        next_index = self.current_event_index + 1
        if next_index < len(mock_match_events):
            next_event = mock_match_events[next_index]
            self.state = MatchState(
                over=next_event["over"],
                ball=next_event["ball"] - 1,
                runs=self.total_runs,
                wickets=self.total_wickets,
                batsman_striker=next_event["striker"],
                batsman_non_striker=next_event["non_striker"],
                bowler=next_event["bowler"],
                status="active",
                current_field_position=next_event.get("actual_field")
            )
        else:
             self.state.over = event["over"]
             self.state.ball = event["ball"]
             self.state.runs = self.total_runs
             self.state.wickets = self.total_wickets
             self.state.status = "match_completed"
             self.state.current_field_position = None

        self.current_event_index += 1

    def get_current_state(self) -> MatchState:
        return self.state

    def get_actual_decision(self, over: int, decision_type: str) -> str:
        # Since live decisions require complex play-by-play parsing which is out of scope for MVP,
        # we will use the mock events for scoring even if the dashboard shows live scores.
        for event in mock_match_events:
            if event["over"] == over:
                if decision_type == "bowler_change":
                    return event["bowler"]
        return None

simulator = MatchSimulation()

