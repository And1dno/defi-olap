import logging

from ingestion.base import BaseAdapter

logger = logging.getLogger(__name__)


class GraphAdapter(BaseAdapter):
    def __init__(
        self, api_key: str | None = None, raw_data_dir: str = "data/raw"
    ) -> None:
        super().__init__(source_name="the_graph", raw_data_dir=raw_data_dir)
        self.api_key = api_key

    def _check_key(self) -> bool:
        if not self.api_key:
            logger.warning(
                "GRAPH_API_KEY не задан. The Graph адаптер возвращает пустые данные."
            )
            return False
        return True

    def fetch_protocols(self) -> list[dict]:
        return [] if not self._check_key() else []

    def fetch_tvl_history(self, slug: str) -> list[dict]:
        return [] if not self._check_key() else []

    def fetch_volumes(self, protocol: str) -> list[dict]:
        return [] if not self._check_key() else []

    def fetch_prices(self, assets: list[str], date: str) -> dict:
        return {} if not self._check_key() else {}
