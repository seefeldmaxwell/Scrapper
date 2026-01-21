#!/bin/bash

# Business Data Scraper - Quick Run Script

echo "=========================================="
echo "Business Data Scraper"
echo "=========================================="
echo ""
echo "Select a source to scrape:"
echo "1. All sources"
echo "2. Google Maps"
echo "3. White Pages"
echo "4. Yellow Pages"
echo "5. SunBiz"
echo ""
read -p "Enter choice (1-5): " choice

case $choice in
    1)
        echo "Running all scrapers..."
        python main.py --source all
        ;;
    2)
        echo "Running Google Maps scraper..."
        python main.py --source google_maps
        ;;
    3)
        echo "Running White Pages scraper..."
        python main.py --source white_pages
        ;;
    4)
        echo "Running Yellow Pages scraper..."
        python main.py --source yellow_pages
        ;;
    5)
        echo "Running SunBiz scraper..."
        python main.py --source sunbiz
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "=========================================="
echo "Scraping completed! Check the output/ directory"
echo "=========================================="
