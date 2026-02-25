#!/usr/bin/env python3
"""
Run googlemaps spider, then email extractor spider sequentially.
"""

import sys
import os

# Install asyncio reactor before importing twisted.internet.reactor
from twisted.internet import asyncioreactor

asyncioreactor.install()
from twisted.internet import reactor, defer
from scrapy.crawler import CrawlerRunner
from scrapy.utils.project import get_project_settings

# Add project to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def run_spiders():
    @defer.inlineCallbacks
    def crawl():
        # First spider: googlemaps (skip if results.json already exists)
        if not os.path.exists("results.json"):
            print("Running googlemaps spider...")
            settings = get_project_settings()
            settings.set("FEED_URI", "results.json")
            settings.set("FEED_FORMAT", "json")
            runner = CrawlerRunner(settings)
            yield runner.crawl("googlemaps")
            print("Googlemaps spider finished.")
        else:
            print("results.json already exists, skipping googlemaps spider.")
        # Second spider: emailextractor (reads results.json)
        print("Running email extractor spider...")
        settings2 = get_project_settings()
        settings2.set("FEED_URI", "emails.json")
        settings2.set("FEED_FORMAT", "json")
        runner2 = CrawlerRunner(settings2)
        yield runner2.crawl("emailextractor", input_file="results.json")
        print("Email extractor spider finished.")
        reactor.stop()

    crawl()
    reactor.run()


if __name__ == "__main__":
    run_spiders()
