import scrapy


class LinkdinSpider(scrapy.Spider):
    name = "linkdin"
    allowed_domains = ["linkdin.com"]
    start_urls = ["https://linkdin.com"]

    def parse(self, response):
        pass
