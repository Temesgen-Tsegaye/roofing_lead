# Roofing Lead Scraper

Scrapy project for scraping roofing company leads from Google Maps and extracting contact emails via separate spider.

## Architecture

This project consists of two independent spiders that can be run manually:

1. **Google Maps Spider** (`googlemaps`) - Scrapes roofing companies from Google Maps search results.
   - Outputs company name, website, phone, rating, reviews, category, hours, location.
   - Uses Playwright for JavaScript rendering and scrolling.

2. **CleanGoogleMapsPipeline** - Cleans and deduplicates items.
   - Strips whitespace from all fields.
   - Removes duplicates based on company name and phone.

3. **Email Extractor Spider** (`emailextractor`) - Extracts emails from company websites.
   - Reads the output file from the Google Maps spider (default: `results.json`).
   - Visits each website and extracts emails using regex and mailto links.
   - Configurable input file via `-a input_file=filename.json`.

The spiders are designed to be run manually with user input, linking between them via file output/input.

## Usage

### Run Google Maps spider:
```bash
scrapy crawl googlemaps -o results.json
```

### Run Email Extractor spider (requires output from Google Maps spider):
```bash
scrapy crawl emailextractor -a input_file=results.json -o emails.json
```

You can specify a different input file for the email extractor spider using the `-a input_file=filename.json` argument.

### Sequential run (optional):
If you prefer to run both spiders sequentially, you can use the provided script:
```bash
python run_sequential.py
```

This script will run the googlemaps spider (if results.json doesn't exist) then the email extractor spider.

## Configuration

Settings in `settings.py`:
- `ITEM_PIPELINES`: Only `CleanGoogleMapsPipeline` is enabled by default.
- `DOWNLOADER_MIDDLEWARES`: Random user agent middleware is configured.
- `PLAYWRIGHT_LAUNCH_OPTIONS`: Headless browser configuration.

## Output Format

### Google Maps spider output:
Each item includes:
```json
{
  "company_name": "Example Roofing",
  "website": "https://example.com",
  "phone": "+1 234-567-8900",
  "rating": "4.8",
  "reviews": "50",
  "category": "Roofing contractor",
  "hours": "Closed · Opens 8 AM",
  "location": "123 Main St"
}
```

### Email extractor spider output:
Each item includes:
```json
{
  "company_name": "Example Roofing",
  "website": "https://example.com",
  "emails": ["contact@example.com", "info@example.com"]
}
```

The email extractor spider reads the Google Maps spider output and adds email addresses.

## Requirements

- Python 3.9+ (for `asyncio.to_thread`)
- Scrapy
- Scrapy-Playwright
- Playwright (install via `playwright install`)

Install dependencies:
```bash
pip install scrapy scrapy-playwright
playwright install
```

## Notes

- The googlemaps spider targets residential roofing in Seattle, WA. Modify `start_urls` in `googlemaps.py` for other locations.
- Email extraction respects `robots.txt` by default (Google Maps spider sets `ROBOTSTXT_OBEY=True`).
- Email extraction may produce false positives; filtering is applied.
- Use responsibly and respect website terms of service.