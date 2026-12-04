import glob
import json
import logging
import os
from datetime import datetime, timedelta

import clickhouse_connect

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def get_client():
    # При запуске из локального venv подключаемся к localhost
    return clickhouse_connect.get_client(
        host="localhost", port=8123, username="default", password="clickhouse"
    )


def seed_dims():
    client = get_client()

    logger.info("Заполнение dim_metric...")
    client.command("TRUNCATE TABLE dim_metric")
    metrics = [
        (1, "tvl", "USD"),
        (2, "apr", "PERCENT"),
        (3, "volume", "USD"),
        (4, "fees", "USD"),
    ]
    client.insert(
        "dim_metric", metrics, column_names=["metric_key", "metric_name", "unit"]
    )

    logger.info("Заполнение dim_chain...")
    client.command("TRUNCATE TABLE dim_chain")
    chains = [
        (1, "Ethereum", "EVM"),
        (2, "Solana", "Non-EVM"),
        (3, "BNB Chain", "EVM"),
        (4, "Arbitrum", "EVM"),
        (5, "Optimism", "EVM"),
        (6, "Base", "EVM"),
    ]
    client.insert(
        "dim_chain", chains, column_names=["chain_key", "chain_name", "ecosystem"]
    )

    logger.info("Заполнение dim_date (на 10 лет)...")
    client.command("TRUNCATE TABLE dim_date")
    dates = []
    start_date = datetime.now() - timedelta(days=365 * 5)  # Начинаем с истории
    for i in range(365 * 10):
        d = start_date + timedelta(days=i)
        dates.append((d.date(), d.year, d.month, d.isocalendar()[1]))
    client.insert("dim_date", dates, column_names=["date_key", "year", "month", "week"])

    logger.info("Заполнение dim_protocol (из скачанных данных)...")
    client.command("TRUNCATE TABLE dim_protocol")
    protocols_data = []

    # Ищем последний скачанный файл со списком протоколов
    files = glob.glob("data/raw/defillama/protocols/*.json")
    if files:
        latest_file = max(files, key=os.path.getctime)
        with open(latest_file, "r", encoding="utf-8") as f:
            raw_protocols = json.load(f)

            for idx, p in enumerate(raw_protocols[:100]):
                # Fallback: если slug нет, берем name в нижнем регистре (часто совпадает)
                slug = p.get("slug") or p.get("name", "").lower().replace(" ", "-")
                name = p.get("name", "Unknown")
                category = p.get("category", "Unknown")

                protocols_data.append(
                    (idx + 1, slug, name, category, 1, datetime.now().date())
                )
        client.insert(
            "dim_protocol",
            protocols_data,
            column_names=[
                "protocol_key",
                "slug",
                "name",
                "category",
                "is_active",
                "first_seen",
            ],
        )
        logger.info(f"Загружено {len(protocols_data)} протоколов.")
    else:
        logger.warning("Не найдены файлы протоколов в data/raw/defillama/protocols/")


if __name__ == "__main__":
    seed_dims()
