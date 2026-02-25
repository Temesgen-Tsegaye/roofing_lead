# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class GoogleMapsItem(scrapy.Item):
    company_name = scrapy.Field()
    location = scrapy.Field()
    website = scrapy.Field()
    phone = scrapy.Field()
    rating = scrapy.Field()
    reviews = scrapy.Field()
    category = scrapy.Field()
    hours = scrapy.Field()


class EmailItem(scrapy.Item):
    company_name = scrapy.Field()
    website = scrapy.Field()
    emails = scrapy.Field()
