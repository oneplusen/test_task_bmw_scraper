import json
import re
from urllib.parse import urlencode

import scrapy

from bmw_scraper.items import BmwCarItem


class BmwCarsSpider(scrapy.Spider):
    name = "bmw_cars"
    allowed_domains = ["usedcars.bmw.co.uk"]

    start_urls = [
        "https://usedcars.bmw.co.uk/result/?payment_type=cash&size=23&source=home"
    ]
    list_api_url = "https://usedcars.bmw.co.uk/vehicle/api/list/"
    max_pages = 5
    list_params = {
        "payment_type": "cash",
        "size": "23",
        "source": "home",
    }

    custom_settings = {
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 1,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        "RETRY_HTTP_CODES": [429, 500, 502, 503, 504, 408],
    }

    def parse(self, response):
        csrf_token = self._extract_csrf_token(response)
        if not csrf_token:
            self.logger.error("Could not extract CSRF token from listing page")
            return

        params = {**self.list_params, "page": "1"}
        yield scrapy.Request(
            f"{self.list_api_url}?{urlencode(params)}",
            callback=self.parse_list,
            meta={
                "csrf_token": csrf_token,
                "page": 1,
                "referer": response.url,
            },
            headers={"Referer": response.url},
            dont_filter=True,
        )

    def parse_list(self, response):
        csrf_token = response.meta["csrf_token"]
        page = response.meta["page"]

        try:
            payload = response.json()
        except json.JSONDecodeError:
            self.logger.error("Invalid JSON from listing API on page %s", page)
            return

        for advert in payload.get("results", []):
            advert_id = advert.get("advert_id")
            if not advert_id:
                continue

            detail_url = response.urljoin(f"/vehicle/{advert_id}")
            yield scrapy.Request(
                detail_url,
                callback=self.parse_detail,
                meta={"referer": self.start_urls[0]},
                headers={"Referer": self.start_urls[0]},
            )

        if page < self.max_pages:
            next_page = page + 1
            params = {**self.list_params, "page": str(next_page)}
            yield scrapy.Request(
                f"{self.list_api_url}?{urlencode(params)}",
                callback=self.parse_list,
                meta={
                    "csrf_token": csrf_token,
                    "page": next_page,
                    "referer": self.start_urls[0],
                },
                headers={"Referer": self.start_urls[0]},
            )

    def parse_detail(self, response):
        vehicle = self._extract_vehicle_data(response)
        if not vehicle:
            self.logger.warning("Could not parse vehicle data from %s", response.url)
            return

        specification = vehicle.get("specification") or {}
        condition = vehicle.get("condition_and_state") or {}
        dates = vehicle.get("dates") or {}
        identification = vehicle.get("identification") or {}
        colour = vehicle.get("colour") or {}
        engine = vehicle.get("engine") or {}
        engine_size = engine.get("size") or {}
        battery = vehicle.get("battery") or {}
        battery_range = battery.get("range") or {}

        item = BmwCarItem()
        item["model"] = vehicle.get("title")
        item["name"] = specification.get("derivative") or vehicle.get("sale_title")
        item["mileage"] = self._format_mileage(condition.get("mileage"))
        item["registered"] = dates.get("registration")
        item["engine"] = self._format_engine(engine_size.get("cc"))
        item["range"] = self._format_range(battery_range, vehicle)
        item["exterior"] = self._format_exterior(colour)
        item["fuel"] = specification.get("raw_fuel_type")
        item["transmission"] = specification.get("transmission")
        item["registration"] = identification.get("registration")
        item["upholstery"] = specification.get("interior")

        yield item

    @staticmethod
    def _extract_csrf_token(response):
        csrf = response.request.cookies.get("csrftoken")
        if csrf:
            return csrf.decode() if isinstance(csrf, bytes) else csrf

        for header in response.headers.getlist("Set-Cookie"):
            match = re.search(rb"csrftoken=([^;]+)", header)
            if match:
                return match.group(1).decode()
        return None

    @staticmethod
    def _extract_vehicle_data(response):
        match = re.search(r"UVL\.AD\s*=\s*(\{.*?\});", response.text, re.DOTALL)
        if not match:
            return None

        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return None

    @staticmethod
    def _format_mileage(value):
        if value is None:
            return None
        return f"{int(value):,}"

    @staticmethod
    def _format_engine(cc):
        if not cc:
            return None
        return f"{int(cc):,} cc"

    @staticmethod
    def _format_range(battery_range, vehicle):
        if battery_range.get("value") is not None:
            unit = battery_range.get("unit") or "miles"
            return f"{battery_range['value']} {unit}"

        consumption = vehicle.get("consumption") or {}
        electric_range = consumption.get("range") or {}
        values = electric_range.get("values") or {}
        total = values.get("total")
        if total is not None:
            unit = electric_range.get("unit") or "miles"
            return f"{total} {unit}"
        return None

    @staticmethod
    def _format_exterior(colour):
        manufacturer_colour = colour.get("manufacturer_colour")
        finish = colour.get("finish")
        if manufacturer_colour and finish:
            return manufacturer_colour
        return manufacturer_colour or finish
