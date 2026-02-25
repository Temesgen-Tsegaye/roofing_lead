import scrapy


class YelpSpider(scrapy.Spider):
    name = "yelp"
    allowed_domains = ["yelp.com"]
    start_urls = ["https://yelp.com"]

    def parse(self, response):
        pass
