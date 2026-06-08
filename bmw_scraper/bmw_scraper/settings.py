BOT_NAME = "bmw_scraper"

SPIDER_MODULES = ["bmw_scraper.spiders"]
NEWSPIDER_MODULE = "bmw_scraper.spiders"

ROBOTSTXT_OBEY = False

DOWNLOADER_MIDDLEWARES = {
    "scrapy.downloadermiddlewares.useragent.UserAgentMiddleware": None,
    "bmw_scraper.middlewares.RandomUserAgentMiddleware": 400,
    "bmw_scraper.middlewares.CsrfMiddleware": 543,
}

ITEM_PIPELINES = {
    "bmw_scraper.pipelines.ValidationPipeline": 300,
    "bmw_scraper.pipelines.SqlitePipeline": 400,
}

LOG_LEVEL = "INFO"

REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"

SQLITE_DB_PATH = "bmw_cars.db"
