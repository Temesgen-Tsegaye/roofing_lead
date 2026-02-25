# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem


class CleanGoogleMapsPipeline:
    def __init__(self):
        self.seen = set()

    def process_item(self, item, spider):

        for field in [
            "company_name",
            "location",
            "website",
            "phone",
            "rating",
            "reviews",
            "category",
            "hours",
        ]:
            if item.get(field):
                item[field] = item[field].strip()

        key = (item.get("company_name"), item.get("phone"))
        if key in self.seen:
            raise DropItem("Duplicate item found")

        self.seen.add(key)

        return item
