import sqlite3
from pathlib import Path

from itemadapter import ItemAdapter


class ValidationPipeline:
    """Validate and clean scraped items before database storage."""

    REQUIRED_FIELDS = ("model", "name", "registration")

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)

        for field in self.REQUIRED_FIELDS:
            value = adapter.get(field)
            if value is None or str(value).strip() == "":
                spider.logger.warning(
                    "Dropping item with missing required field '%s': %s",
                    field,
                    dict(adapter),
                )
                return None

        mileage = adapter.get("mileage")
        if mileage is not None and mileage != "":
            adapter["mileage"] = int(str(mileage).replace(",", ""))

        fuel = adapter.get("fuel")
        if fuel:
            adapter["fuel"] = str(fuel).strip().lower()

        return item


class SqlitePipeline:
    """Store validated items in a SQLite database."""

    DB_FILENAME = "bmw_cars.db"

    def open_spider(self, spider):
        db_path = Path(spider.settings.get("SQLITE_DB_PATH", self.DB_FILENAME))
        self.connection = sqlite3.connect(db_path)
        self.cursor = self.connection.cursor()
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS cars (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model TEXT NOT NULL,
                name TEXT NOT NULL,
                mileage INTEGER,
                registered TEXT,
                engine TEXT,
                range_value TEXT,
                exterior TEXT,
                fuel TEXT,
                transmission TEXT,
                registration TEXT NOT NULL UNIQUE,
                upholstery TEXT
            )
            """
        )
        self.connection.commit()

    def close_spider(self, spider):
        self.connection.commit()
        self.connection.close()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        try:
            self.cursor.execute(
                """
                INSERT INTO cars (
                    model, name, mileage, registered, engine, range_value,
                    exterior, fuel, transmission, registration, upholstery
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    adapter.get("model"),
                    adapter.get("name"),
                    adapter.get("mileage"),
                    adapter.get("registered"),
                    adapter.get("engine"),
                    adapter.get("range"),
                    adapter.get("exterior"),
                    adapter.get("fuel"),
                    adapter.get("transmission"),
                    adapter.get("registration"),
                    adapter.get("upholstery"),
                ),
            )
            self.connection.commit()
        except sqlite3.IntegrityError:
            spider.logger.info(
                "Skipping duplicate registration plate: %s",
                adapter.get("registration"),
            )
        return item
