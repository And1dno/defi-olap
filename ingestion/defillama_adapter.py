import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ingestion.base import BaseAdapter

logger = logging.getLogger(__name__)


class DefiLlamaAdapter(BaseAdapter):
    """Адаптер для DeFi Llama (https://defillama.com/docs/api)."""

    BASE_URL = "https://api.llama.fi"

    def __init__(self, raw_data_dir: str = "data/raw") -> None:
        super().__init__(source_name="defillama", raw_data_dir=raw_data_dir)
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Создает сессию с retry-политикой (экспоненциальная задержка)."""
        session = requests.Session()
        retries = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        session.mount("https://", HTTPAdapter(max_retries=retries))
        return session

    def _get(self, endpoint: str, params: dict | None = None) -> dict | list:
        url = f"{self.BASE_URL}{endpoint}"
        logger.info(f"GET {url}")
        try:
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            self._save_raw_response(endpoint, data)
            return data
        except requests.RequestException as e:
            logger.error(f"Ошибка при запросе к DeFi Llama: {e}")
            raise

    def fetch_protocols(self) -> list[dict]:
        return self._get("/protocols")

    def fetch_tvl_history(self, slug: str) -> list[dict]:
        return self._get(f"/protocol/{slug}")

    def fetch_volumes(self, protocol: str) -> list[dict]:
        # Заглушка для объемов
        return self._get(f"/summary/dexs/{protocol}")

    def fetch_prices(self, assets: list[str], date: str) -> dict:
        coins = ",".join(assets)
        data = self._get(f"/prices/current/{coins}")
        return data.get("coins", {})
