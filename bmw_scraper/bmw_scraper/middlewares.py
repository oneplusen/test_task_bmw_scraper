import random

from scrapy import signals


USER_AGENTS = [
    (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) "
        "Gecko/20100101 Firefox/122.0"
    ),
    (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
        "(KHTML, like Gecko) Version/17.2 Safari/605.1.15"
    ),
    (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Edge/121.0.0.0 Safari/537.36"
    ),
]


class RandomUserAgentMiddleware:
    """Rotate User-Agent on every outgoing request."""

    @classmethod
    def from_crawler(cls, crawler):
        middleware = cls()
        crawler.signals.connect(middleware.spider_opened, signal=signals.spider_opened)
        return middleware

    def spider_opened(self, spider):
        spider.logger.debug("RandomUserAgentMiddleware enabled")

    def process_request(self, request, spider):
        user_agent = random.choice(USER_AGENTS)
        request.headers["User-Agent"] = user_agent
        spider.logger.debug("Selected User-Agent: %s", user_agent)


class CsrfMiddleware:
    """Attach CSRF token header for BMW API requests."""

    @classmethod
    def from_crawler(cls, crawler):
        return cls()

    def process_request(self, request, spider):
        csrf_token = request.meta.get("csrf_token")
        if csrf_token and "/vehicle/api/" in request.url:
            request.headers["X-CSRFToken"] = csrf_token
            request.headers["X-Requested-With"] = "XMLHttpRequest"
        return None
