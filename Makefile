# Пользовательские операции olist-lakehouse-core. Логику держит Justfile (make только делегирует).
# Настроек нет: ядро не читает .env — значения передают установки (setups). Справка: make help

.DEFAULT_GOAL := help
JUST ?= just
RUN   := $(JUST)

.PHONY: help init doctor test

help: ## Список команд
	@grep -hE '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-20s %s\n", $$1, $$2}'

init: ## Установить зависимости (uv sync)
	@$(RUN) init

doctor: ## Проверить окружение
	@$(RUN) doctor

test: ## Тесты: контракт и сборка dbt-пакета на DuckDB
	@$(RUN) test
