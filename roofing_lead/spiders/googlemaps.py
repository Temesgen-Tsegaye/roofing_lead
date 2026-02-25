import re
import logging
from urllib.parse import urlparse, parse_qs
import scrapy
from scrapy_playwright.page import PageMethod
from roofing_lead.items import GoogleMapsItem


class GoogleMapsSpider(scrapy.Spider):
    name = "googlemaps"
    allowed_domains = ["google.com"]

    start_urls = [
        "https://www.google.com/maps/search/Residential+roofing+Seattle+WA/?hl=en"
    ]

    map_scroll_js = """
async () => {
    const feed = document.querySelector('div[role="feed"]');
    if (!feed) return;

    const targetCount = 20;
    let previousCount = 0;

    while (true) {
        feed.scrollBy(0, 2000);
        await new Promise(r => setTimeout(r, 2000));

        const currentCount = document.querySelectorAll('div[role="article"]').length;

        if (currentCount >= targetCount) break;
        if (currentCount === previousCount) break;

        previousCount = currentCount;
    }
}
"""

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url=url,
                meta={
                    "playwright": True,
                    "playwright_include_page": True,
                    "playwright_context_args": {
                        "locale": "en-US",
                    },
                    "playwright_page_goto_args": {
                        "wait_until": "networkidle",
                        "headers": {"Accept-Language": "en-US,en;q=0.9"},
                    },
                    "playwright_page_methods": [
                        PageMethod("wait_for_selector", "div[role='feed']"),
                        PageMethod("evaluate", self.map_scroll_js),
                    ],
                },
            )

    async def parse(self, response):

        def clean_website(href):
            if not href:
                return None
            # If href is a Google ad click link, ignore
            if "/aclk" in href:
                return None
            # If href is a Google redirect URL, extract the actual URL
            if href.startswith("/url?"):
                parsed = urlparse(href)
                query = parse_qs(parsed.query)
                if "q" in query:
                    return query["q"][0]
            return href

        page = response.meta["playwright_page"]

        cards = await page.query_selector_all("div[role='article']")

        for i, card in enumerate(cards):
            # Skip sponsored ads
            sponsored = await card.query_selector("div[aria-label*='Sponsored']")
            if sponsored:
                continue
            item = GoogleMapsItem()

            # Company name
            name_el = await card.query_selector(".qBF1Pd")
            item["company_name"] = await name_el.inner_text() if name_el else None

            # Website
            website_url = None
            # First try specific selectors
            selectors = [
                "a[data-value='Website']",
                "a[aria-label*='website']",
                "button[aria-label*='Website']",
            ]
            for selector in selectors:
                el = await card.query_selector(selector)
                if el:
                    href = await el.get_attribute("href")
                    if href:
                        href = clean_website(href)
                        if (
                            href
                            and isinstance(href, str)
                            and not (
                                "google.com/maps" in href or "maps.google.com" in href
                            )
                        ):
                            website_url = href
                            break
            # If not found, search all anchors for external links
            if not website_url:
                anchors = await card.query_selector_all("a[href*='://']")
                for anchor in anchors:
                    href = await anchor.get_attribute("href")
                    if href:
                        href = clean_website(href)
                        if (
                            href
                            and isinstance(href, str)
                            and not (
                                "google.com/maps" in href or "maps.google.com" in href
                            )
                        ):
                            website_url = href
                            break
            item["website"] = website_url
            if item["website"] is None and i < 2:
                html = await card.inner_html()
                logging.info(f"Card {i} HTML (no website found): {html[:500]}")

            # Phone
            phone_el = await card.query_selector(".UsdlK")
            item["phone"] = await phone_el.inner_text() if phone_el else None

            # Rating
            rating_el = await card.query_selector(".MW4etd")
            item["rating"] = await rating_el.inner_text() if rating_el else None

            # Reviews count
            reviews_el = await card.query_selector(".UY7F9")
            reviews_text = await reviews_el.inner_text() if reviews_el else None
            if reviews_text:
                match = re.search(r"\d+", reviews_text)
                item["reviews"] = match.group() if match else None
            else:
                item["reviews"] = None

            # Category
            category_el = await card.query_selector(
                ".W4Efsd > .W4Efsd:nth-child(1) span:nth-child(1)"
            )
            item["category"] = await category_el.inner_text() if category_el else None

            # Hours
            hours_el = await card.query_selector(
                ".W4Efsd > .W4Efsd:nth-child(2) span:nth-child(1)"
            )
            item["hours"] = await hours_el.inner_text() if hours_el else None

            # Location (street address)
            # Method 1: CSS selector for address span
            address_span = await card.query_selector(
                ".W4Efsd > .W4Efsd:nth-child(1) span:nth-child(2) span:last-child"
            )
            if address_span:
                item["location"] = await address_span.inner_text()
            else:
                # Method 2: Get first inner W4Efsd div and split by bullet
                first_inner = await card.query_selector(
                    ".W4Efsd > .W4Efsd:nth-child(1)"
                )
                if first_inner:
                    inner_text = await first_inner.inner_text()
                    parts = [p.strip() for p in inner_text.split("·")]
                    if len(parts) > 1:
                        item["location"] = parts[-1]
                    else:
                        item["location"] = None
                else:
                    item["location"] = None

            yield item

        await page.close()
