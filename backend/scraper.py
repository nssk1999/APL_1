import requests
from bs4 import BeautifulSoup
import logging
from typing import Dict, Any, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LiveMatchScraper:
    def __init__(self):
        self.base_url = "https://www.cricbuzz.com/cricket-match/live-scores"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def fetch_live_match_data(self) -> Optional[Dict[str, Any]]:
        """
        Attempts to scrape a live match score from Cricbuzz.
        Returns a dictionary with match state or None if it fails.
        """
        try:
            response = requests.get(self.base_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # This is a very simplified and fragile scraping logic for MVP purposes.
            # It tries to find the first live match card.
            live_match_cards = soup.find_all('div', class_='cb-mtch-lst cb-col cb-col-100 cb-tms-itm')
            
            if not live_match_cards:
                logger.warning("No live match cards found on page.")
                return None
                
            first_match = live_match_cards[0]
            
            # Extract basic info (highly dependent on current HTML structure)
            teams_elem = first_match.find_all('div', class_='cb-hm-text')
            if len(teams_elem) < 2:
                return None
                
            team1_name = teams_elem[0].text.strip()
            team2_name = teams_elem[1].text.strip()
            
            score_elem = first_match.find('div', class_='cb-scr-wll-chvrn')
            if not score_elem:
                return None
                
            score_text = score_elem.text.strip()
            
            # Try to parse score (e.g., "150/4 (18.2 Ovs)")
            # This parsing is extremely basic and will fail on edge cases.
            runs = 0
            wickets = 0
            over = 0
            ball = 0
            
            if '/' in score_text:
                parts = score_text.split()[0].split('/')
                if len(parts) == 2:
                    runs = int(parts[0])
                    wickets = int(parts[1])
            
            # Returning a generic state
            return {
                "team1": team1_name,
                "team2": team2_name,
                "raw_score": score_text,
                "runs": runs,
                "wickets": wickets,
                "over": over,
                "ball": ball,
                "batsman_striker": "Live Striker",
                "batsman_non_striker": "Live Non-Striker",
                "bowler": "Live Bowler",
                "status": "active"
            }

        except Exception as e:
            logger.error(f"Error scraping live data: {e}")
            return None

live_scraper = LiveMatchScraper()
