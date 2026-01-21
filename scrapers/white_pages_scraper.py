"""
White Pages Business Scraper
Scrapes business information from WhitePages.com
"""

import logging
from typing import List, Dict, Any
from playwright.sync_api import sync_playwright
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class WhitePagesScraper(BaseScraper):
    """Scraper for White Pages business data"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.max_results = config.get('white_pages', {}).get('max_results', 50)

    def scrape(self, query: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Scrape White Pages for business data

        Args:
            query: Dictionary with 'name', 'city', 'state' keys

        Returns:
            List of business data dictionaries
        """
        name = query.get('name', '')
        city = query.get('city', '')
        state = query.get('state', '')

        logger.info(f"Scraping White Pages for: {name} in {city}, {state}")
        results = []

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=self.headless)
                context = browser.new_context(
                    user_agent=self.user_agent,
                    viewport={'width': 1920, 'height': 1080}
                )
                page = context.new_page()

                # Build search URL
                if name:
                    search_url = f"https://www.whitepages.com/business/{state}/{city}/{name.replace(' ', '-')}"
                else:
                    search_url = f"https://www.whitepages.com/business/{state}/{city}"

                page.goto(search_url, timeout=self.timeout * 1000)
                page.wait_for_timeout(3000)

                # Extract business listings
                listings = page.locator('div.listing').all()

                for listing in listings[:self.max_results]:
                    try:
                        business_data = self._extract_business_data(listing)
                        if business_data:
                            results.append(business_data)
                            self.add_result(business_data)
                            logger.info(f"Scraped: {business_data.get('name', 'Unknown')}")
                    except Exception as e:
                        logger.error(f"Error extracting business data: {e}")
                        continue

                browser.close()

        except Exception as e:
            logger.error(f"Error scraping White Pages: {e}")

        logger.info(f"Scraped {len(results)} businesses from White Pages")
        return results

    def _extract_business_data(self, listing) -> Dict[str, Any]:
        """Extract business data from a listing element"""
        try:
            data = {
                'source': 'White Pages',
                'name': '',
                'address': '',
                'phone': '',
                'website': '',
                'category': ''
            }

            # Extract name
            try:
                name_elem = listing.locator('h3.business-name, a.business-name').first
                data['name'] = name_elem.inner_text().strip() if name_elem else ''
            except:
                pass

            # Extract address
            try:
                address_elem = listing.locator('div.adr, span.adr').first
                if address_elem:
                    data['address'] = address_elem.inner_text().strip()
            except:
                pass

            # Extract phone
            try:
                phone_elem = listing.locator('a.phone, span.phone').first
                if phone_elem:
                    data['phone'] = phone_elem.inner_text().strip()
            except:
                pass

            # Extract website
            try:
                website_elem = listing.locator('a[href*="http"]').first
                if website_elem:
                    data['website'] = website_elem.get_attribute('href', '')
            except:
                pass

            # Extract category
            try:
                category_elem = listing.locator('div.category, span.category').first
                if category_elem:
                    data['category'] = category_elem.inner_text().strip()
            except:
                pass

            return data if data['name'] else None

        except Exception as e:
            logger.error(f"Error extracting business data: {e}")
            return None
