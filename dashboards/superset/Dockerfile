FROM apache/superset:4.0.2

USER root

# 1. Фиксируем совместимые версии Flask, Flask-SQLAlchemy и SQLAlchemy
RUN pip install --no-cache-dir --force-reinstall \
    flask==2.2.5 \
    werkzeug==2.2.3 \
    sqlalchemy==1.4.49 \
    flask-sqlalchemy==2.5.1

# 2. Устанавливаем драйвер ClickHouse с поддержкой SQLAlchemy 1.4
RUN pip install --no-cache-dir "clickhouse-connect[sqlalchemy]==0.13.0"

USER superset

COPY superset_config.py /app/pythonpath/superset_config.py