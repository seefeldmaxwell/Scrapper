"""
Yellow Pages Business Scraper
Scrapes business information from YellowPages.com
"""

import logging
from typing import List, Dict, Any
from playwright.sync_api import sync_playwright
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class YellowPagesScraper(BaseScraper):
    """Scraper for Yellow Pages business data"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.max_results = config.get('yellow_pages', {}).get('max_results', 50)

    def scrape(self, query: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Scrape Yellow Pages for business data

        Args:
            query: Dictionary with 'what' and 'where' keys

        Returns:
            List of business data dictionaries
        """
        what = query.get('what', '')
        where = query.get('where', '')

        logger.info(f"Scraping Yellow Pages for: {what} in {where}")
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
                search_url = f"https://www.yellowpages.com/search?search_terms={what.replace(' ', '+')}&geo_location_terms={where.replace(' ', '+')}"

                page.goto(search_url, timeout=self.timeout * 1000)
                page.wait_for_timeout(3000)

                # Extract business listings
                page_num = 1
                while len(results) < self.max_results:
                    listings = page.locator('div.result, div.search-results div.v-card').all()

                    if not listings:
                        break

                    for listing in listings:
                        if len(results) >= self.max_results:
                            break

                        try:
                            business_data = self._extract_business_data(listing)
                            if business_data:
                                results.append(business_data)
                                self.add_result(business_data)
                                logger.info(f"Scraped: {business_data.get('name', 'Unknown')}")
                        except Exception as e:
                            logger.error(f"Error extracting business data: {e}")
                            continue

                    # Try to go to next page
                    try:
                        next_button = page.locator('a.next').first
                        if next_button and len(results) < self.max_results:
                            next_button.click()
                            page.wait_for_timeout(3000)
                            page_num += 1
                        else:
                            break
                    except:
                        break

                browser.close()

        except Exception as e:
            logger.error(f"Error scraping Yellow Pages: {e}")

        logger.info(f"Scraped {len(results)} businesses from Yellow Pages")
        return results

    def _extract_business_data(self, listing) -> Dict[str, Any]:
        """Extract business data from a listing element"""
        try:
            data = {
                'source': 'Yellow Pages',
                'name': '',
                'address': '',
                'phone': '',
                'website': '',
                'rating': '',
                'reviews_count': '',
                'category': '',
                'years_in_business': ''
            }

            # Extract name
            try:
                name_elem = listing.locator('a.business-name, h2.n a, a[class*="business-name"]').first
                data['name'] = name_elem.inner_text().strip() if name_elem else ''
            except:
                pass

            # Extract address
            try:
                street_elem = listing.locator('div.street-address, span.street-address').first
                locality_elem = listing.locator('div.locality, span.locality').first

                street = street_elem.inner_text().strip() if street_elem else ''
                locality = locality_elem.inner_text().strip() if locality_elem else ''
                data['address'] = f"{street}, {locality}".strip(', ')
            except:
                pass

            # Extract phone
            try:
                phone_elem = listing.locator('div.phones, a.phone, div[class*="phone"]').first
                if phone_elem:
                    data['phone'] = phone_elem.inner_text().strip()
            except:
                pass

            # Extract website
            try:
                website_elem = listing.locator('a[href*="website"], a.track-visit-website').first
                if website_elem:
                    data['website'] = website_elem.get_attribute('href', '')
            except:
                pass

            # Extract rating and reviews
            try:
                rating_elem = listing.locator('div.rating span, span.rating').first
                if rating_elem:
                    data['rating'] = rating_elem.inner_text().strip()

                reviews_elem = listing.locator('span.count, a.reviews').first
                if reviews_elem:
                    data['reviews_count'] = reviews_elem.inner_text().strip()
            except:
                pass

            # Extract category
            try:
                category_elem = listing.locator('div.categories a, span.categories').first
                if category_elem:
                    data['category'] = category_elem.inner_text().strip()
            except:
                pass

            # Extract years in business
            try:
                years_elem = listing.locator('div.years-in-business, span[class*="years"]').first
                if years_elem:
                    data['years_in_business'] = years_elem.inner_text().strip()
            except:
                pass

            return data if data['name'] else None

        except Exception as e:
            logger.error(f"Error extracting business data: {e}")
            return None
