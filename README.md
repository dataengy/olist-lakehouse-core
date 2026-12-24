# olist-lakehouse-core

Общее ядро Olist Lakehouse: всё, что не зависит от стека. Установки (setups) подключают его git-подмодулем `core/`
и добавляют только своё — типы хранилища, загрузку сырых файлов, оркестрацию.

## Быстрый старт

Нужны: `make`, [`just`](https://just.systems), [`uv`](https://docs.astral.sh/uv/) (Python 3.11+ он поставит сам).

```bash
make init     # uv sync
make doctor   # что есть и чего не хватает
make test     # контракт + сборка dbt-пакета на DuckDB
```

`make help` показывает все команды. Настроек (`.env`) у ядра нет: значения передают установки.

## Структура

| Путь | Назначение |
|---|---|
| `contracts/olist.odcs.yaml` | контракт сырых таблиц (ODCS v3): файл, колонки, логические типы, первичные ключи |
| `olist_core/` | Python: `load_contract(path)` и `csv_path(data_dir, table)` — путь к CSV со сверкой заголовка с контрактом |
| `dbt/` | dbt-пакет `olist_core`: источник `olist_raw`, staging-модели, витрина `fct_orders`; только переносимый SQL |
| `tests/` | тесты на синтетических данных: контракт, сверка с dbt-источниками, сборка пакета на DuckDB |
| `Makefile`, `Justfile` | пользовательские команды и технические рецепты |

## Как установка подключает ядро

1. Подмодуль: `git submodule add https://github.com/dataengy/olist-lakehouse-core.git core`.
2. Python: зависимость `olist-core` с `[tool.uv.sources] olist-core = { path = "core", editable = true }`.
3. dbt: свой проект с `packages.yml` → `- local: ../core/dbt` и своим `profiles.yml`; настройки моделей ядра
   переопределяются в `dbt_project.yml` установки (`models: olist_core: …`).
4. `.env` установки: `OLIST_RAW_SCHEMA` — база/датасет сырых таблиц. Его читают и загрузчик установки, и dbt-источник.
5. Загрузка: для каждой таблицы контракта создать таблицу в `OLIST_RAW_SCHEMA` (типы — по своей карте
   «логический тип → тип хранилища») и целиком залить файл, который вернул `csv_path`.

Добавить таблицу: запись в контракте, строка в источнике `dbt/models/schema.yml` и staging-модель
(первые два сверяет тест).

## Границы

- Контракт покрывает 4 из 9 файлов Olist: `orders`, `order_items`, `order_payments`, `customers`.
- Данных Olist в репозитории нет; каталог с CSV задаёт установка (`OLIST_DATA_DIR`).
- Каталога `docs/` пока нет.

## Репозитории и связи

```mermaid
graph TD
  dc["olist-lakehouse-dagster-clickhouse (dataengy)"] -->|submodule core/| core["olist-lakehouse-core (dataengy)"]
  gcp["olist-lakehouse-gcp (dataengy)"] -->|submodule core/| core
  olist["Olist dataset, Kaggle (Olist)"] -.->|reference| core
```

| Репозиторий | Владелец / автор | Тип связи | Как подключён | Пин / версия |
|---|---|---|---|---|
| `olist-lakehouse-dagster-clickhouse` | dataengy | submodule (потребитель) | `core/` в его `.gitmodules` | коммит gitlink в потребителе |
| `olist-lakehouse-gcp` | dataengy | submodule (потребитель) | `core/` в его `.gitmodules` | коммит gitlink в потребителе |
| Olist dataset (Kaggle) | Olist | reference | в репозиторий не входит | — |

Типы связи: **submodule** — git-подмодуль, закреплён на коммите; **reference** — только источник данных, зависимости нет.
