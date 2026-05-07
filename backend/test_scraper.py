import logging
from scraper import live_scraper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_scraper():
    logger.info("Starting scraper test...")
    data = live_scraper.fetch_live_match_data()
    
    if data:
        logger.info("Successfully fetched live match data!")
        logger.info("--- Data Output ---")
        for key, value in data.items():
            logger.info(f"{key}: {value}")
    else:
        logger.warning("Scraper returned None. Either no live matches match the format or scraping was blocked/failed.")
        
if __name__ == "__main__":
    test_scraper()
