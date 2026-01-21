"""
Google Maps Business Scraper
Scrapes business information from Google Maps
"""

import logging
from typing import List, Dict, Any
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class GoogleMapsScraper(BaseScraper):
    """Scraper for Google Maps business data"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.max_results = config.get('google_maps', {}).get('max_results', 50)

    def scrape(self, query: str) -> List[Dict[str, Any]]:
        """
        Scrape Google Maps for business data

        Args:
            query: Search query (e.g., "restaurants in Miami, FL")

        Returns:
            List of business data dictionaries
        """
        logger.info(f"Scraping Google Maps for: {query}")
        results = []

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=self.headless)
                context = browser.new_context(
                    user_agent=self.user_agent,
                    viewport={'width': 1920, 'height': 1080}
                )
                page = context.new_page()

                # Navigate to Google Maps
                search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
                page.goto(search_url, timeout=self.timeout * 1000)
                page.wait_for_timeout(3000)

                # Scroll to load more results
                scrollable_div = page.locator('div[role="feed"]').first
                previous_height = 0

                for _ in range(10):  # Scroll multiple times to load more results
                    try:
                        scrollable_div.evaluate("element => element.scrollTop = element.scrollHeight")
                        page.wait_for_timeout(2000)

                        current_height = scrollable_div.evaluate("element => element.scrollHeight")
                        if current_height == previous_height or len(results) >= self.max_results:
                            break
                        previous_height = current_height
                    except:
                        break

                # Extract business information
                listings = page.locator('div[role="article"]').all()

                for listing in listings[:self.max_results]:
                    try:
                        business_data = self._extract_business_data(listing, page)
                        if business_data:
                            results.append(business_data)
                            self.add_result(business_data)
                            logger.info(f"Scraped: {business_data.get('name', 'Unknown')}")
                    except Exception as e:
                        logger.error(f"Error extracting business data: {e}")
                        continue

                browser.close()

        except Exception as e:
            logger.error(f"Error scraping Google Maps: {e}")

        logger.info(f"Scraped {len(results)} businesses from Google Maps")
        return results

    def _extract_business_data(self, listing, page) -> Dict[str, Any]:
        """Extract business data from a listing element"""
        try:
            # Click to get details
            listing.click()
            page.wait_for_timeout(2000)

            data = {
                'source': 'Google Maps',
                'name': '',
                'address': '',
                'phone': '',
                'website': '',
                'rating': '',
                'reviews_count': '',
                'category': '',
                'hours': '',
                'plus_code': ''
            }

            # Extract name
            try:
                name_elem = page.locator('h1').first
                data['name'] = name_elem.inner_text() if name_elem else ''
            except:
                pass

            # Extract address
            try:
                address_button = page.locator('button[data-item-id="address"]').first
                if address_button:
                    data['address'] = address_button.get_attribute('aria-label', '').replace('Address: ', '')
            except:
                pass

            # Extract phone
            try:
                phone_button = page.locator('button[data-item-id*="phone"]').first
                if phone_button:
                    data['phone'] = phone_button.get_attribute('aria-label', '').replace('Phone: ', '')
            except:
                pass

            # Extract website
            try:
                website_link = page.locator('a[data-item-id="authority"]').first
                if website_link:
                    data['website'] = website_link.get_attribute('href', '')
            except:
                pass

            # Extract rating and reviews
            try:
                rating_elem = page.locator('div.F7nice span[aria-hidden="true"]').first
                if rating_elem:
                    rating_text = rating_elem.inner_text()
                    data['rating'] = rating_text.split('(')[0].strip() if rating_text else ''
                    if '(' in rating_text:
                        data['reviews_count'] = rating_text.split('(')[1].replace(')', '').strip()
            except:
                pass

            # Extract category
            try:
                category_button = page.locator('button[jsaction*="category"]').first
                if category_button:
                    data['category'] = category_button.inner_text()
            except:
                pass

            return data

        except Exception as e:
            logger.error(f"Error extracting business data: {e}")
            return None
