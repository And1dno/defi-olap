import logging
import time

import requests

from ingestion.base import BaseAdapter

logger = logging.getLogger(__name__)


class CoinGeckoAdapter(BaseAdapter):
    BASE_URL = "https://api.coingecko.com/api/v3"

    def __init__(self, raw_data_dir: str = "data/raw") -> None:
        super().__init__(source_name="coingecko", raw_data_dir=raw_data_dir)

    def fetch_protocols(self) -> list[dict]:
        logger.warning("CoinGecko не поддерживает список протоколов DeFi")
        return []

    def fetch_tvl_history(self, slug: str) -> list[dict]:
        logger.warning("CoinGecko не поддерживает историю TVL протоколов")
        return []

    def fetch_volumes(self, protocol: str) -> list[dict]:
        logger.warning("CoinGecko не поддерживает объёмы торгов протоколов")
        return []

    def fetch_prices(self, assets: list[str], date: str) -> dict:
        """Получение цен по списку тикеров (BTC, ETH и т.д.)."""
        result = {}
        for asset in assets:
            try:
                url = f"{self.BASE_URL}/simple/price"
                params = {"ids": asset.lower(), "vs_currencies": "usd"}
                resp = requests.get(url, params=params, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    result[asset] = data.get(asset.lower(), {}).get("usd", 0.0)
                elif resp.status_code == 429:
                    logger.warning("CoinGecko rate limit hit. Sleeping 10s...")
                    time.sleep(10)
            except Exception as e:
                logger.error(f"Ошибка при получении цены {asset}: {e}")

        self._save_raw_response("prices", result)
        return result
