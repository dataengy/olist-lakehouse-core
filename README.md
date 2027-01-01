**EN** | [RU](README.ru.md)

# olist-lakehouse-core

The shared core of Olist Lakehouse: everything that does not depend on a stack. A setup attaches it as
the git submodule `core/` and adds only its own part: warehouse types, the load of the raw files,
orchestration. Why it is a separate repository: ADR-0009 in the parent project
[olist-lakehouse](https://github.com/dataengy/olist-lakehouse).

## Quick start

You need `make`, [`just`](https://just.systems) and [`uv`](https://docs.astral.sh/uv/), which installs Python 3.11+ itself.

```bash
make init     # uv sync
make doctor   # what is there and what is missing
make test     # the contract and a build of the dbt package on DuckDB
```

`make help` lists all commands. The core has no settings (`.env`): the setups pass the values.

## Structure

| Path | What it is |
|---|---|
| `contracts/olist.odcs.yaml` | Contract of the raw tables (ODCS v3), all 9 Olist files: file, columns, logical types, primary keys |
| `olist_core/` | Python: `load_contract(path)` and `csv_path(data_dir, table)`, which returns the path of a CSV after comparing its header with the contract |
| `dbt/` | dbt package `olist_core`: source `olist_raw`, layer `core` (`core_*`, one model per entity), layer `marts` (`fct_orders`, `fct_order_items`, `fct_daily_revenue`, `dim_customers`, `dim_sellers`, `dim_products`); portable SQL only |
| `tests/` | Tests on synthetic data: the contract, its agreement with the dbt sources, a build of the package on DuckDB |
| [`specs/001-shared-core/spec.md`](specs/001-shared-core/spec.md) | Specification of the core, written after the code |
| `Makefile`, `Justfile` | User commands and technical recipes |

## How a setup attaches the core

1. Submodule: `git submodule add https://github.com/dataengy/olist-lakehouse-core.git core`.
2. Python: the dependency `olist-core` with `[tool.uv.sources] olist-core = { path = "core", editable = true }`.
3. dbt: an own project with `packages.yml` → `- local: ../core/dbt` and an own `profiles.yml`; settings of the
   core models are overridden in the `dbt_project.yml` of the setup (`models: olist_core: …`).
4. `.env` of the setup: `OLIST_RAW_SCHEMA`, the database or dataset of the raw tables. Both the loader of the
   setup and the dbt source read it.
5. Load: for every table of the contract, create a table in `OLIST_RAW_SCHEMA` (types from the setup's own map
   "logical type → warehouse type") and load the whole file returned by `csv_path`.
   Logical types: `string`, `integer`, `number` (an amount, 2 decimals; with `logicalTypeOptions.format: f64` it is a coordinate), `timestamp` (without a time zone).
   The loader must handle a line break inside quotes (`order_reviews`) and a byte order mark at the start of a file
   (`product_category_name_translation.csv`).
6. A left join must give `NULL` for a missing row. ClickHouse does not do that by default: the setup turns on
   `join_use_nulls = 1` (see `dbt/` in olist-lakehouse-dagster-clickhouse).

To add a table: an entry in the contract, a line in the source of `dbt/models/schema.yml` and a `core_*` model
(a test compares the first two).

Rules of portable SQL (checked on DuckDB and ClickHouse): every column of a join has an alias; the alias of an
aggregate does not repeat the name of a source column; totals from a left join go through `coalesce`; a day of a
nullable time comes from `dbt.date_trunc`, because ClickHouse does not cast `NULL` to a date.

## Limits

- The package has not been run on BigQuery: only DuckDB (tests) and ClickHouse (the dagster-clickhouse setup) are checked. The last run on ClickHouse was on 2026-12-25; the changes made on 2027-01-01 were run on DuckDB only.
- `core_geolocation` averages the points of a zip code prefix as they are: outliers of the source are not filtered out.
- There is no Olist data in the repository; the setup names the folder with the CSV files (`OLIST_DATA_DIR`).
- A review comment of line breaks only (18 in the published
  file) counts as a comment on DuckDB, while the `trim` of BigQuery is documented to remove it.
- `dbt-core` is capped below 2 for the tests of the core: dbt v2 is final as the packages `dbt` and `dbt-oss`, and from
  2027-02-02 an unpinned `dbt-core` installs it, while `dbt-duckdb` is an adapter for v1.
- There is one release tag, `v0.2.0`; a consumer pins a commit.

## Repositories and links

```mermaid
graph TD
  parent["olist-lakehouse (dataengy)"] -->|submodule core/| core["olist-lakehouse-core (dataengy)"]
  dc["olist-lakehouse-dagster-clickhouse (dataengy)"] -->|submodule core/| core
  other["the other five setups (dataengy)"] -.->|planned: submodule core/| core
  olist["Olist dataset, Kaggle (Olist)"] -.->|reference| core
```

| Repository | Owner / author | Link type | Connected as | Pin / version |
|---|---|---|---|---|
| [olist-lakehouse](https://github.com/dataengy/olist-lakehouse) | dataengy | submodule (consumer) | `core/` in its `.gitmodules` | gitlink commit in the consumer |
| [olist-lakehouse-dagster-clickhouse](https://github.com/dataengy/olist-lakehouse-dagster-clickhouse) | dataengy | submodule (consumer) | `core/` in its `.gitmodules` | gitlink commit in the consumer |
| `olist-lakehouse-` `gcp`, `yandex-cloud`, `databricks-fe`, `sqlmesh-kestra-starrocks`, `dbt2-gcp-duckdb` | dataengy | submodule (consumer), *planned* | not on their `main` yet; the code of gcp is on a branch | — |
| Olist dataset (Kaggle) | Olist | reference | not part of the repository | — |

Link types: **submodule**, a git submodule pinned to a commit; **reference**, only a source of data, no dependency.
After a change here, move the pin in each consumer that is ready: `docs/runbooks/submodules.md` in the parent.

**EN** | [RU](README.ru.md)
