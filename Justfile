# Технические операции olist-lakehouse-core. Пользовательские команды — в Makefile (`make help`).
# Настроек нет: ядро не читает .env — значения передают установки (setups).

set shell := ["bash", "-euo", "pipefail", "-c"]
set positional-arguments

default:
    @just --list --unsorted

# Установить зависимости
init:
    uv sync

# Проверка окружения: что есть, чего не хватает
doctor:
    #!/usr/bin/env bash
    set -uo pipefail
    bad=0
    for c in bash git uv; do command -v "$c" >/dev/null && echo "  [ok]   $c" || { echo "  [MISS] $c"; bad=1; }; done
    exit $bad

# Тесты: контракт, сверка с dbt-источниками, сборка пакета на DuckDB
test:
    uv run pytest
