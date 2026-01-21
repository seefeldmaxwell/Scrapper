"""
Base Scraper Class
All scrapers inherit from this base class
"""

import time
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any
import pandas as pd
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Base class for all scrapers"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the scraper with configuration

        Args:
            config: Configuration dictionary for the scraper
        """
        self.config = config
        self.results = []
        self.delay = config.get('scraping', {}).get('delay_between_requests', 2)
        self.timeout = config.get('scraping', {}).get('timeout', 30)
        self.headless = config.get('scraping', {}).get('headless', True)
        self.user_agent = config.get('scraping', {}).get('user_agent', '')

    @abstractmethod
    def scrape(self, query: Any) -> List[Dict[str, Any]]:
        """
        Scrape data based on the query

        Args:
            query: Search query parameters

        Returns:
            List of dictionaries containing scraped data
        """
        pass

    def add_result(self, data: Dict[str, Any]):
        """Add a result to the results list"""
        self.results.append(data)

    def get_results(self) -> List[Dict[str, Any]]:
        """Get all scraped results"""
        return self.results

    def clear_results(self):
        """Clear all results"""
        self.results = []

    def save_to_csv(self, filename: str, output_dir: str = 'output'):
        """Save results to CSV file"""
        if not self.results:
            logger.warning(f"No results to save for {filename}")
            return

        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        df = pd.DataFrame(self.results)
        filepath = output_path / filename
        df.to_csv(filepath, index=False)
        logger.info(f"Saved {len(self.results)} results to {filepath}")

    def save_to_json(self, filename: str, output_dir: str = 'output'):
        """Save results to JSON file"""
        if not self.results:
            logger.warning(f"No results to save for {filename}")
            return

        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        df = pd.DataFrame(self.results)
        filepath = output_path / filename
        df.to_json(filepath, orient='records', indent=2)
        logger.info(f"Saved {len(self.results)} results to {filepath}")

    def wait(self):
        """Wait between requests to avoid rate limiting"""
        time.sleep(self.delay)
