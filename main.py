#!/usr/bin/env python3
"""
Business Data Scraper - Main Entry Point
Orchestrates scraping from multiple sources
"""

import json
import logging
import argparse
from pathlib import Path
from typing import Dict, Any
from colorama import init, Fore, Style
from scrapers import (
    GoogleMapsScraper,
    WhitePagesScraper,
    YellowPagesScraper,
    SunBizScraper
)

# Initialize colorama for colored output
init(autoreset=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BusinessDataScraper:
    """Main orchestrator for business data scraping"""

    def __init__(self, config_path: str = 'config.json'):
        """
        Initialize the scraper with configuration

        Args:
            config_path: Path to configuration file
        """
        self.config = self._load_config(config_path)
        self.scrapers = {}
        self._initialize_scrapers()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            logger.info(f"Loaded configuration from {config_path}")
            return config
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {config_path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing configuration file: {e}")
            raise

    def _initialize_scrapers(self):
        """Initialize all enabled scrapers"""
        if self.config.get('google_maps', {}).get('enabled', False):
            self.scrapers['google_maps'] = GoogleMapsScraper(self.config)
            logger.info("Initialized Google Maps scraper")

        if self.config.get('white_pages', {}).get('enabled', False):
            self.scrapers['white_pages'] = WhitePagesScraper(self.config)
            logger.info("Initialized White Pages scraper")

        if self.config.get('yellow_pages', {}).get('enabled', False):
            self.scrapers['yellow_pages'] = YellowPagesScraper(self.config)
            logger.info("Initialized Yellow Pages scraper")

        if self.config.get('sunbiz', {}).get('enabled', False):
            self.scrapers['sunbiz'] = SunBizScraper(self.config)
            logger.info("Initialized SunBiz scraper")

    def run_google_maps(self):
        """Run Google Maps scraper"""
        if 'google_maps' not in self.scrapers:
            logger.warning("Google Maps scraper is not enabled")
            return

        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}Starting Google Maps Scraper")
        print(f"{Fore.CYAN}{'='*60}\n")

        scraper = self.scrapers['google_maps']
        queries = self.config['google_maps'].get('search_queries', [])

        for query in queries:
            print(f"{Fore.YELLOW}Scraping: {query}")
            scraper.scrape(query)

        # Save results
        output_dir = self.config.get('output', {}).get('directory', 'output')
        output_format = self.config.get('output', {}).get('format', 'csv')

        if output_format == 'csv':
            scraper.save_to_csv('google_maps_results.csv', output_dir)
        else:
            scraper.save_to_json('google_maps_results.json', output_dir)

        print(f"{Fore.GREEN}Google Maps scraping completed!")

    def run_white_pages(self):
        """Run White Pages scraper"""
        if 'white_pages' not in self.scrapers:
            logger.warning("White Pages scraper is not enabled")
            return

        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}Starting White Pages Scraper")
        print(f"{Fore.CYAN}{'='*60}\n")

        scraper = self.scrapers['white_pages']
        queries = self.config['white_pages'].get('search_queries', [])

        for query in queries:
            print(f"{Fore.YELLOW}Scraping: {query}")
            scraper.scrape(query)

        # Save results
        output_dir = self.config.get('output', {}).get('directory', 'output')
        output_format = self.config.get('output', {}).get('format', 'csv')

        if output_format == 'csv':
            scraper.save_to_csv('white_pages_results.csv', output_dir)
        else:
            scraper.save_to_json('white_pages_results.json', output_dir)

        print(f"{Fore.GREEN}White Pages scraping completed!")

    def run_yellow_pages(self):
        """Run Yellow Pages scraper"""
        if 'yellow_pages' not in self.scrapers:
            logger.warning("Yellow Pages scraper is not enabled")
            return

        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}Starting Yellow Pages Scraper")
        print(f"{Fore.CYAN}{'='*60}\n")

        scraper = self.scrapers['yellow_pages']
        queries = self.config['yellow_pages'].get('search_queries', [])

        for query in queries:
            print(f"{Fore.YELLOW}Scraping: {query}")
            scraper.scrape(query)

        # Save results
        output_dir = self.config.get('output', {}).get('directory', 'output')
        output_format = self.config.get('output', {}).get('format', 'csv')

        if output_format == 'csv':
            scraper.save_to_csv('yellow_pages_results.csv', output_dir)
        else:
            scraper.save_to_json('yellow_pages_results.json', output_dir)

        print(f"{Fore.GREEN}Yellow Pages scraping completed!")

    def run_sunbiz(self):
        """Run SunBiz scraper"""
        if 'sunbiz' not in self.scrapers:
            logger.warning("SunBiz scraper is not enabled")
            return

        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}Starting SunBiz Scraper")
        print(f"{Fore.CYAN}{'='*60}\n")

        scraper = self.scrapers['sunbiz']
        queries = self.config['sunbiz'].get('search_queries', [])

        for query in queries:
            print(f"{Fore.YELLOW}Scraping: {query}")
            scraper.scrape(query)

        # Save results
        output_dir = self.config.get('output', {}).get('directory', 'output')
        output_format = self.config.get('output', {}).get('format', 'csv')

        if output_format == 'csv':
            scraper.save_to_csv('sunbiz_results.csv', output_dir)
        else:
            scraper.save_to_json('sunbiz_results.json', output_dir)

        print(f"{Fore.GREEN}SunBiz scraping completed!")

    def run_all(self):
        """Run all enabled scrapers"""
        print(f"\n{Fore.MAGENTA}{'='*60}")
        print(f"{Fore.MAGENTA}Business Data Scraper - Starting All Scrapers")
        print(f"{Fore.MAGENTA}{'='*60}\n")

        if 'google_maps' in self.scrapers:
            self.run_google_maps()

        if 'white_pages' in self.scrapers:
            self.run_white_pages()

        if 'yellow_pages' in self.scrapers:
            self.run_yellow_pages()

        if 'sunbiz' in self.scrapers:
            self.run_sunbiz()

        print(f"\n{Fore.GREEN}{'='*60}")
        print(f"{Fore.GREEN}All scraping tasks completed!")
        print(f"{Fore.GREEN}{'='*60}\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Business Data Scraper - Scrape business data from multiple sources'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config.json',
        help='Path to configuration file (default: config.json)'
    )
    parser.add_argument(
        '--source',
        type=str,
        choices=['all', 'google_maps', 'white_pages', 'yellow_pages', 'sunbiz'],
        default='all',
        help='Source to scrape (default: all)'
    )

    args = parser.parse_args()

    try:
        scraper = BusinessDataScraper(args.config)

        if args.source == 'all':
            scraper.run_all()
        elif args.source == 'google_maps':
            scraper.run_google_maps()
        elif args.source == 'white_pages':
            scraper.run_white_pages()
        elif args.source == 'yellow_pages':
            scraper.run_yellow_pages()
        elif args.source == 'sunbiz':
            scraper.run_sunbiz()

    except Exception as e:
        logger.error(f"Error running scraper: {e}")
        raise


if __name__ == '__main__':
    main()
