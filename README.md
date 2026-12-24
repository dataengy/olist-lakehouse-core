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
| `contracts/olist.odcs.yaml` | контракт сырых таблиц (ODCS v3), все 9 файлов Olist: файл, колонки, логические типы, первичные ключи |
| `olist_core/` | Python: `load_contract(path)` и `csv_path(data_dir, table)` — путь к CSV со сверкой заголовка с контрактом |
| `dbt/` | dbt-пакет `olist_core`: источник `olist_raw`, слой `core` (`core_*`, по модели на сущность), слой `marts` (`fct_orders`, `fct_order_items`, `fct_daily_revenue`, `dim_customers`, `dim_sellers`, `dim_products`); только переносимый SQL |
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
   Логические типы: `string`, `integer`, `number` (сумма, 2 знака), `f64` (координаты), `timestamp` (без часового пояса).
   Загрузчик обязан понимать перевод строки внутри кавычек (`order_reviews`) и BOM в начале файла
   (`product_category_name_translation.csv`).
6. Левое соединение должно давать `NULL` для отсутствующей строки. В ClickHouse это не так по умолчанию:
   установка включает `join_use_nulls = 1` (см. `dbt/` в olist-lakehouse-dagster-clickhouse).

Добавить таблицу: запись в контракте, строка в источнике `dbt/models/schema.yml` и модель `core_*`
(первые два сверяет тест).

Правила переносимого SQL (проверены на DuckDB и ClickHouse): у каждой колонки из соединения есть псевдоним;
псевдоним агрегата не повторяет имя исходной колонки; итоги из левого соединения — через `coalesce`.

## Границы

- На BigQuery пакет ещё не запускался: проверены DuckDB (тесты) и ClickHouse (установка dagster-clickhouse).
- `core_geolocation` усредняет точки индекса как есть: выбросы в исходных координатах не отфильтрованы.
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
