import scrapy
import json
import re
import os


class EmailExtractorSpider(scrapy.Spider):
    name = "emailextractor"
    allowed_domains = []  # dynamic
    custom_settings = {
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 1,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
    }

    def start_requests(self):
        # Read previous spider output
        input_file = getattr(self, "input_file", "results.json")
        self.logger.info(f"Reading input from {input_file}")
        if not os.path.exists(input_file):
            self.logger.error(f"{input_file} not found. Run googlemaps spider first.")
            return

        with open(input_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        for company in data:
            website = company.get("website")
            company_name = company.get("company_name")
            if not website:
                print("not web site") 
                continue
            # Ensure URL has scheme
            if not website.startswith(("http://", "https://")):
                website = "https://" + website
            yield scrapy.Request(
                url=website,
                callback=self.parse,
                meta={"company_name": company_name, "website": website},
                errback=self.handle_error,
            )

    def parse(self, response):
        company_name = response.meta.get("company_name")
        website = response.meta.get("website")
        # Email regex
        emails = set(
            re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", response.text)
        )
        # Extract mailto links
        mailto_emails = response.css("a[href^='mailto:']::attr(href)").getall()
        for mailto in mailto_emails:
            mailto = mailto.strip()
            if mailto.startswith("mailto:"):
                # Extract email before query parameters
                email_part = mailto[7:].split("?")[0].split("&")[0].strip()
                if email_part and re.match(
                    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", email_part
                ):
                    emails.add(email_part)
        # Filter out obvious false positives and deduplicate case-insensitively
        filtered = []
        seen_lower = set()
        for email in emails:
            email_lower = email.lower()
            if "example" in email_lower or "test" in email_lower:
                continue
            if email_lower in seen_lower:
                continue
            seen_lower.add(email_lower)
            filtered.append(email)
        yield {"company_name": company_name, "website": website, "emails": filtered}

    def handle_error(self, failure):
        self.logger.error(f"Request failed: {failure.request.url}")
