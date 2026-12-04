import logging
import os

from ingestion.defillama_adapter import DefiLlamaAdapter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    logger.info("Запуск загрузки исторических данных...")
    adapter = DefiLlamaAdapter()

    # 1. Получаем список протоколов
    protocols = adapter.fetch_protocols()
    max_protocols = int(os.getenv("MAX_PROTOCOLS", 10))  # Для теста возьмем 10

    logger.info(
        f"Найдено протоколов: {len(protocols)}. Загружаем топ-{max_protocols}..."
    )

    # 2. Проходим по топу протоколов
    for p in protocols[:max_protocols]:
        slug = p.get("slug")
        if not slug:
            continue
        logger.info(f"Загрузка TVL для {slug}...")
        try:
            history = adapter.fetch_tvl_history(slug)
            logger.info(f"Успешно загружено {len(history)} точек для {slug}")
        except Exception as e:
            logger.error(f"Ошибка для {slug}: {e}")


if __name__ == "__main__":
    main()
