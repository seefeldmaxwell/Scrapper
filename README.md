# Business Data Scraper

A comprehensive Python-based web scraper for collecting business data from multiple sources:
- **Google Maps** - Extract business listings with contact info, ratings, and reviews
- **White Pages** - Search businesses by name, city, and state
- **Yellow Pages** - Find businesses by category and location
- **SunBiz** - Florida business entities and corporation data

## Features

- Multi-source scraping capability
- Configurable search parameters
- CSV and JSON export formats
- Headless browser automation with Playwright
- Rate limiting and anti-detection measures
- Parallel scraping support
- Detailed logging and error handling

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd Scrapper
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install Playwright browsers:
```bash
playwright install chromium
```

## Configuration

Edit `config.json` to customize your scraping settings:

### Google Maps Configuration
```json
{
  "google_maps": {
    "enabled": true,
    "search_queries": [
      "restaurants in Miami, FL",
      "dentists in Orlando, FL"
    ],
    "max_results": 50
  }
}
```

### White Pages Configuration
```json
{
  "white_pages": {
    "enabled": true,
    "search_queries": [
      {
        "name": "Pizza",
        "city": "Miami",
        "state": "FL"
      }
    ],
    "max_results": 50
  }
}
```

### Yellow Pages Configuration
```json
{
  "yellow_pages": {
    "enabled": true,
    "search_queries": [
      {
        "what": "restaurants",
        "where": "Miami, FL"
      }
    ],
    "max_results": 50
  }
}
```

### SunBiz Configuration
```json
{
  "sunbiz": {
    "enabled": true,
    "search_queries": [
      {
        "name": "Company Name",
        "officer": "",
        "entity_number": ""
      }
    ],
    "max_results": 50
  }
}
```

### Output Configuration
```json
{
  "output": {
    "format": "csv",
    "directory": "output"
  },
  "scraping": {
    "delay_between_requests": 2,
    "timeout": 30,
    "headless": true,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
  }
}
```

## Usage

### Run All Scrapers
```bash
python main.py --source all
```

### Run Specific Scraper

**Google Maps:**
```bash
python main.py --source google_maps
```

**White Pages:**
```bash
python main.py --source white_pages
```

**Yellow Pages:**
```bash
python main.py --source yellow_pages
```

**SunBiz:**
```bash
python main.py --source sunbiz
```

### Use Custom Configuration File
```bash
python main.py --config my_config.json --source all
```

## Output

Results are saved in the `output/` directory:
- `google_maps_results.csv` - Google Maps data
- `white_pages_results.csv` - White Pages data
- `yellow_pages_results.csv` - Yellow Pages data
- `sunbiz_results.csv` - SunBiz data

### Data Fields

**Google Maps:**
- name, address, phone, website, rating, reviews_count, category, hours

**White Pages:**
- name, address, phone, website, category

**Yellow Pages:**
- name, address, phone, website, rating, reviews_count, category, years_in_business

**SunBiz:**
- name, entity_number, status, filing_date, entity_type, principal_address, mailing_address, registered_agent_name, registered_agent_address, officers

## Tips for Effective Scraping

1. **Rate Limiting**: Adjust `delay_between_requests` to avoid being blocked
2. **Headless Mode**: Set `headless: false` for debugging
3. **Max Results**: Limit results to avoid long scraping sessions
4. **User Agent**: Rotate user agents for better anti-detection
5. **Error Handling**: Check logs for failed requests

## Troubleshooting

### Common Issues

**Playwright Installation:**
```bash
playwright install chromium
```

**Timeout Errors:**
Increase timeout value in config:
```json
"scraping": {
  "timeout": 60
}
```

**Rate Limiting:**
Increase delay between requests:
```json
"scraping": {
  "delay_between_requests": 5
}
```

## Legal Considerations

- Respect robots.txt and terms of service
- Use reasonable rate limits
- Only scrape publicly available data
- Consider API alternatives when available
- Ensure compliance with data protection laws (GDPR, CCPA, etc.)

## Project Structure

```
Scrapper/
├── main.py                 # Main entry point
├── config.json             # Configuration file
├── requirements.txt        # Python dependencies
├── README.md              # Documentation
├── scrapers/              # Scraper modules
│   ├── __init__.py
│   ├── base_scraper.py    # Base scraper class
│   ├── google_maps_scraper.py
│   ├── white_pages_scraper.py
│   ├── yellow_pages_scraper.py
│   └── sunbiz_scraper.py
└── output/                # Output directory
```

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is provided as-is for educational and research purposes.

## Disclaimer

This tool is for educational purposes only. Users are responsible for ensuring their use complies with applicable laws and website terms of service. The authors are not responsible for misuse of this software.
