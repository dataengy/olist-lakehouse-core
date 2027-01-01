**EN** | [RU](spec.ru.md)

# 001 — Shared core

- Status: in review (written on 2026-12-25 after the code, version 0.2.0)
- Created: 2026-12-25
- Owner: repository owner
- Related: ADR-0009 (home of the core, layers), ADR-0006 (ODCS contracts) and ADR-0005 (metrics, proposed) in the parent
  project [olist-lakehouse](https://github.com/dataengy/olist-lakehouse)

## Why

Every setup of the project shows the same data path on another stack. If each setup described the
tables and the models itself, the answers would drift apart and could not be compared. This spec
defines what is written once. The code came first, against the rule "spec before code"; the spec
records what the code promises, so that the next change starts from it.

## Users and scenarios

### S1 — Attach the core to a setup (P1)

As an engineer who builds a setup, I want the tables, their checks and the models ready, so that I write
only what my stack needs.

Acceptance:
- Given the submodule `core/`, a type map and a loader, when dbt runs in the setup, then the `core_*` and mart
  models are built from the raw tables of the setup.

### S2 — Notice a changed source file (P1)

As an engineer, I want a load to stop when a file differs from the contract, so that values do not land
in the wrong columns.

Acceptance:
- Given a CSV whose header differs from the contract, when `csv_path` is called, then it raises an error that
  names the file and both headers.

### S3 — Change a model without a warehouse (P2)

As a maintainer of the core, I want to test a change on my machine without any warehouse.

Acceptance:
- Given a clean clone, when I run `make init` and `make test`, then the package is built on DuckDB from synthetic
  files and the values of the marts are compared with the expected ones.

## Requirements

- **FR-001** One ODCS contract describes all nine source files: file name, columns in order, logical types,
  required columns, primary keys.
- **FR-002** The contract names logical types only. A setup maps them to the types of its warehouse.
- **FR-003** The header of a file is compared with the contract before the file is loaded.
- **FR-004** The dbt sources and the tables of the contract are the same set.
- **FR-005** The layer `core` has one model per entity, the layer `marts` has facts and dimensions. A dbt test
  covers the key of every model: no duplicates and no missing values.
- **FR-006** The SQL runs unchanged on every supported engine; the core holds no code for a particular engine.
- **FR-007** The core reads no `.env`. The only value the package needs, `OLIST_RAW_SCHEMA`, comes from the setup.
- **FR-008** The repository holds no Olist data, only synthetic fixtures.

## Out of scope

- Loading, orchestration, storage engines, dashboards: they belong to the setups.
- Downloading the dataset.
- Metric definitions: they wait for ADR-0005 in the parent.

## Open questions

- [NEEDS CLARIFICATION: contracts of the marts. ADR-0006 asks for them; only the raw tables are covered.]
- [NEEDS CLARIFICATION: release tags or plain commits as pins. Default: commits; the tag `v0.2.0` exists.]
- [NEEDS CLARIFICATION: what "delivered late" means. Default: delivered after the promised day; the published estimate is always midnight.]
- [NEEDS CLARIFICATION: review comments of line breaks only. Default: kept as they are.]
- [NEEDS CLARIFICATION: outliers in the coordinates of the source. Default: averaged as they are.]
- [NEEDS CLARIFICATION: the move to dbt 2. The setup dbt2-gcp-duckdb needs it, `dbt-core` is pinned below 2; parent question 16.]

## Done when

- [x] `make test` passes on a clean copy: 4 tests, run on 2027-01-01.
- [x] The contract and the documented data model of the parent have the same tables, files and columns (script check, 2026-12-25).
- [x] The package is built on the full dataset on DuckDB: 38 of 38 nodes, 2027-01-01.
- [x] The package is built on the full dataset in dagster-clickhouse: on 2027-01-01 38 of 38 dbt steps passed on ClickHouse 25.8, with the CSV files loaded straight into ClickHouse.
- [ ] The package is built on BigQuery.
- [ ] Every model and source has a description.
- [ ] The owner accepts this spec.

**EN** | [RU](spec.ru.md)
