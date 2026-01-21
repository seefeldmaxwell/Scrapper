"""
SunBiz Business Scraper
Scrapes business information from Florida's SunBiz database
"""

import logging
from typing import List, Dict, Any
from playwright.sync_api import sync_playwright
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class SunBizScraper(BaseScraper):
    """Scraper for SunBiz (Florida Division of Corporations) data"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.max_results = config.get('sunbiz', {}).get('max_results', 50)
        self.base_url = "https://dos.myflorida.com/sunbiz/search/"

    def scrape(self, query: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Scrape SunBiz for business data

        Args:
            query: Dictionary with 'name', 'officer', or 'entity_number' keys

        Returns:
            List of business data dictionaries
        """
        name = query.get('name', '')
        officer = query.get('officer', '')
        entity_number = query.get('entity_number', '')

        logger.info(f"Scraping SunBiz for: name={name}, officer={officer}, entity_number={entity_number}")
        results = []

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=self.headless)
                context = browser.new_context(
                    user_agent=self.user_agent,
                    viewport={'width': 1920, 'height': 1080}
                )
                page = context.new_page()

                # Navigate to search page
                page.goto(self.base_url, timeout=self.timeout * 1000)
                page.wait_for_timeout(2000)

                if entity_number:
                    results = self._search_by_entity_number(page, entity_number)
                elif officer:
                    results = self._search_by_officer(page, officer)
                elif name:
                    results = self._search_by_name(page, name)

                browser.close()

        except Exception as e:
            logger.error(f"Error scraping SunBiz: {e}")

        logger.info(f"Scraped {len(results)} businesses from SunBiz")
        return results

    def _search_by_name(self, page, name: str) -> List[Dict[str, Any]]:
        """Search by corporation name"""
        results = []

        try:
            # Fill in the search form
            page.fill('input[name="search_text"]', name)
            page.click('input[type="submit"]')
            page.wait_for_timeout(3000)

            # Extract results
            results = self._extract_search_results(page)

        except Exception as e:
            logger.error(f"Error searching by name: {e}")

        return results

    def _search_by_officer(self, page, officer: str) -> List[Dict[str, Any]]:
        """Search by officer/agent name"""
        results = []

        try:
            # Navigate to officer search
            page.click('a[href*="officer"]')
            page.wait_for_timeout(2000)

            # Fill in the search form
            page.fill('input[name="search_text"]', officer)
            page.click('input[type="submit"]')
            page.wait_for_timeout(3000)

            # Extract results
            results = self._extract_search_results(page)

        except Exception as e:
            logger.error(f"Error searching by officer: {e}")

        return results

    def _search_by_entity_number(self, page, entity_number: str) -> List[Dict[str, Any]]:
        """Search by entity/document number"""
        results = []

        try:
            # Fill in the entity number
            page.fill('input[name="search_text"]', entity_number)
            page.click('input[type="submit"]')
            page.wait_for_timeout(3000)

            # Extract details directly
            data = self._extract_entity_details(page)
            if data:
                results.append(data)
                self.add_result(data)

        except Exception as e:
            logger.error(f"Error searching by entity number: {e}")

        return results

    def _extract_search_results(self, page) -> List[Dict[str, Any]]:
        """Extract results from search results page"""
        results = []

        try:
            # Find all result rows
            rows = page.locator('table tr').all()

            for row in rows[:self.max_results]:
                try:
                    # Click on entity to get details
                    link = row.locator('a').first
                    if link:
                        link.click()
                        page.wait_for_timeout(2000)

                        data = self._extract_entity_details(page)
                        if data:
                            results.append(data)
                            self.add_result(data)
                            logger.info(f"Scraped: {data.get('name', 'Unknown')}")

                        # Go back to results
                        page.go_back()
                        page.wait_for_timeout(2000)

                except Exception as e:
                    logger.error(f"Error processing result row: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error extracting search results: {e}")

        return results

    def _extract_entity_details(self, page) -> Dict[str, Any]:
        """Extract detailed entity information"""
        try:
            data = {
                'source': 'SunBiz',
                'name': '',
                'entity_number': '',
                'status': '',
                'filing_date': '',
                'entity_type': '',
                'principal_address': '',
                'mailing_address': '',
                'registered_agent_name': '',
                'registered_agent_address': '',
                'officers': []
            }

            # Extract basic information
            try:
                name_elem = page.locator('span.corporationName, div.corporationName').first
                data['name'] = name_elem.inner_text().strip() if name_elem else ''
            except:
                pass

            # Extract details from document detail
            detail_rows = page.locator('div.detailSection tr, table.detailSection tr').all()

            for row in detail_rows:
                try:
                    label_elem = row.locator('td.label, th').first
                    value_elem = row.locator('td.value, td').last

                    if label_elem and value_elem:
                        label = label_elem.inner_text().strip().lower()
                        value = value_elem.inner_text().strip()

                        if 'document number' in label or 'entity number' in label:
                            data['entity_number'] = value
                        elif 'status' in label:
                            data['status'] = value
                        elif 'filing date' in label or 'date filed' in label:
                            data['filing_date'] = value
                        elif 'entity type' in label or 'corporation type' in label:
                            data['entity_type'] = value
                        elif 'principal address' in label:
                            data['principal_address'] = value
                        elif 'mailing address' in label:
                            data['mailing_address'] = value
                        elif 'registered agent name' in label:
                            data['registered_agent_name'] = value
                        elif 'registered agent address' in label:
                            data['registered_agent_address'] = value

                except:
                    continue

            # Extract officers
            try:
                officer_rows = page.locator('div.officerSection tr, table.officerSection tr').all()
                for officer_row in officer_rows[1:]:  # Skip header
                    try:
                        cells = officer_row.locator('td').all()
                        if len(cells) >= 2:
                            officer_info = {
                                'title': cells[0].inner_text().strip(),
                                'name': cells[1].inner_text().strip(),
                                'address': cells[2].inner_text().strip() if len(cells) > 2 else ''
                            }
                            data['officers'].append(officer_info)
                    except:
                        continue
            except:
                pass

            return data if data['name'] else None

        except Exception as e:
            logger.error(f"Error extracting entity details: {e}")
            return None
