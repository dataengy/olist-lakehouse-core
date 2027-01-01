[EN](README.md) | **RU**

# olist-lakehouse-core

Общее ядро Olist Lakehouse: всё, что не зависит от стека. Сетап подключает его git-сабмодулем `core/` и
добавляет только своё: типы хранилища, загрузку сырых файлов, оркестрацию. Почему это отдельный
репозиторий: ADR-0009 в родительском проекте [olist-lakehouse](https://github.com/dataengy/olist-lakehouse).

## Быстрый старт

Нужны `make`, [`just`](https://just.systems) и [`uv`](https://docs.astral.sh/uv/) (Python 3.11+ он поставит сам).

```bash
make init     # uv sync
make doctor   # что есть и чего не хватает
make test     # контракт и сборка dbt-пакета на DuckDB
```

`make help` показывает все команды. Настроек (`.env`) у ядра нет: значения передают сетапы.

## Структура

| Путь | Что это |
|---|---|
| `contracts/olist.odcs.yaml` | Контракт сырых таблиц (ODCS v3), все 9 файлов Olist: файл, колонки, логические типы, первичные ключи |
| `olist_core/` | Python: `load_contract(path)` и `csv_path(data_dir, table)`, который возвращает путь к CSV после сверки заголовка с контрактом |
| `dbt/` | dbt-пакет `olist_core`: источник `olist_raw`, слой `core` (`core_*`, по модели на сущность), слой `marts` (`fct_orders`, `fct_order_items`, `fct_daily_revenue`, `dim_customers`, `dim_sellers`, `dim_products`); только переносимый SQL |
| `tests/` | Тесты на синтетических данных: контракт, сверка с dbt-источниками, сборка пакета на DuckDB |
| [`specs/001-shared-core/spec.ru.md`](specs/001-shared-core/spec.ru.md) | Спецификация ядра, написана после кода |
| `Makefile`, `Justfile` | Пользовательские команды и технические рецепты |

## Как сетап подключает ядро

1. Сабмодуль: `git submodule add https://github.com/dataengy/olist-lakehouse-core.git core`.
2. Python: зависимость `olist-core` с `[tool.uv.sources] olist-core = { path = "core", editable = true }`.
3. dbt: свой проект с `packages.yml` → `- local: ../core/dbt` и своим `profiles.yml`; настройки моделей ядра
   переопределяются в `dbt_project.yml` сетапа (`models: olist_core: …`).
4. `.env` сетапа: `OLIST_RAW_SCHEMA` — база или датасет сырых таблиц. Его читают и загрузчик сетапа, и dbt-источник.
5. Загрузка: для каждой таблицы контракта создать таблицу в `OLIST_RAW_SCHEMA` (типы — по своей карте
   «логический тип → тип хранилища») и целиком залить файл, который вернул `csv_path`.
   Логические типы: `string`, `integer`, `number` (сумма, 2 знака; с `logicalTypeOptions.format: f64` — координата), `timestamp` (без часового пояса).
   Загрузчик обязан понимать перевод строки внутри кавычек (`order_reviews`) и BOM в начале файла
   (`product_category_name_translation.csv`).
6. Левое соединение должно давать `NULL` для отсутствующей строки. В ClickHouse это не так по умолчанию:
   сетап включает `join_use_nulls = 1` (см. `dbt/` в olist-lakehouse-dagster-clickhouse).

Добавить таблицу: запись в контракте, строка в источнике `dbt/models/schema.yml` и модель `core_*`
(первые два сверяет тест).

Правила переносимого SQL (проверены на DuckDB и ClickHouse): у каждой колонки из соединения есть псевдоним;
псевдоним агрегата не повторяет имя исходной колонки; итоги из левого соединения — через `coalesce`;
день из времени, которое может быть пустым, берётся через `dbt.date_trunc`: ClickHouse не приводит `NULL` к дате.

## Границы

- На BigQuery пакет ещё не запускался: проверены только DuckDB (тесты) и ClickHouse (сетап dagster-clickhouse). Последний запуск в ClickHouse был 2026-12-25; изменения от 2027-01-01 запускались только в DuckDB.
- `core_geolocation` усредняет точки префикса индекса как есть: выбросы в исходных координатах не отфильтрованы.
- Данных Olist в репозитории нет; каталог с CSV задаёт сетап (`OLIST_DATA_DIR`).
- Комментарий отзыва из одних переводов строки (в опубликованном файле таких 18) на DuckDB считается комментарием,
  а `trim` в BigQuery, по документации, его удаляет.
- `dbt-core` ограничен версией ниже 2 для тестов ядра: dbt v2 вышел в пакетах `dbt` и `dbt-oss`, и с 2027-02-02
  `dbt-core` без пина ставит его, а `dbt-duckdb` — адаптер для v1.
- Тег выпуска один, `v0.2.0`; потребитель закрепляет коммит.

## Репозитории и связи

```mermaid
graph TD
  parent["olist-lakehouse (dataengy)"] -->|submodule core/| core["olist-lakehouse-core (dataengy)"]
  dc["olist-lakehouse-dagster-clickhouse (dataengy)"] -->|submodule core/| core
  other["the other five setups (dataengy)"] -.->|planned: submodule core/| core
  olist["Olist dataset, Kaggle (Olist)"] -.->|reference| core
```

| Репозиторий | Владелец / автор | Тип связи | Как подключён | Пин / версия |
|---|---|---|---|---|
| [olist-lakehouse](https://github.com/dataengy/olist-lakehouse) | dataengy | submodule (потребитель) | `core/` в его `.gitmodules` | коммит gitlink в потребителе |
| [olist-lakehouse-dagster-clickhouse](https://github.com/dataengy/olist-lakehouse-dagster-clickhouse) | dataengy | submodule (потребитель) | `core/` в его `.gitmodules` | коммит gitlink в потребителе |
| `olist-lakehouse-` `gcp`, `yandex-cloud`, `databricks-fe`, `sqlmesh-kestra-starrocks`, `dbt2-gcp-duckdb` | dataengy | submodule (потребитель), *план* | в их `main` ещё нет; код gcp — в ветке | — |
| Olist dataset (Kaggle) | Olist | reference | в репозиторий не входит | — |

Типы связи: **submodule** — git-сабмодуль, закреплён на коммите; **reference** — только источник данных, зависимости нет.
После изменения здесь обновите пин у каждого потребителя, который готов: `docs/runbooks/submodules.ru.md` в родителе.

[EN](README.md) | **RU**
