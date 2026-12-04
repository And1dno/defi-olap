import glob
import json
import os
from datetime import datetime

import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()

# Определяем хост: внутри Docker это 'clickhouse', локально - 'localhost'
CH_HOST = os.getenv("CLICKHOUSE_HOST", "localhost")


def main():
    client = clickhouse_connect.get_client(
        host=CH_HOST, port=8123, username="default", password="clickhouse"
    )

    client.command("""
    CREATE TABLE IF NOT EXISTS raw_tvl_history (
        slug String, date Date, tvl Float64
    ) ENGINE = MergeTree() ORDER BY date;
    """)

    files = glob.glob("/opt/airflow/data/raw/defillama/protocol_*/*.json")
    if not files:
        # Fallback для локального запуска
        files = glob.glob("data/raw/defillama/protocol_*/*.json")

    for file in files:
        slug = file.split("protocol_")[1].split(os.sep)[0].split("/")[0]
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict) and "tvl" in data:
                rows = []
                for item in data["tvl"]:
                    date = datetime.fromtimestamp(item["date"]).date()
                    rows.append((slug, date, float(item["totalLiquidityUSD"])))

                if rows:
                    # Очищаем старые данные для этого протокола, чтобы не было дублей
                    client.command(
                        f"ALTER TABLE raw_tvl_history DELETE WHERE slug = '{slug}'"
                    )
                    client.insert(
                        "raw_tvl_history", rows, column_names=["slug", "date", "tvl"]
                    )
                    print(f"Загружено {len(rows)} строк для {slug}")


if __name__ == "__main__":
    main()
