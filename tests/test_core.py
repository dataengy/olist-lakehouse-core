"""The contract, its agreement with the dbt sources, and a real build of the dbt package on DuckDB."""

import os
import subprocess
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest
import yaml

from olist_core import csv_path, load_contract

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"
CONTRACT = load_contract(ROOT / "contracts" / "olist.odcs.yaml")
# What a setup does with its own warehouse: contract type -> physical type.
DUCKDB_TYPES = {"string": "VARCHAR", "integer": "BIGINT", "number": "DECIMAL(18,2)", "timestamp": "TIMESTAMP"}


def test_csv_header_is_checked_against_the_contract(tmp_path):
    for table in CONTRACT:
        assert csv_path(FIXTURES, table).name == table.file

    orders = CONTRACT[0]
    (tmp_path / orders.file).write_text("order_id,unexpected\n")
    with pytest.raises(ValueError, match="does not match contract"):
        csv_path(tmp_path, orders)


def test_primary_key_follows_contract_positions():
    keys = {t.name: t.primary_key for t in CONTRACT}
    assert keys["orders"] == ("order_id",)
    assert keys["order_items"] == ("order_id", "order_item_id")


def test_contract_tables_are_the_dbt_sources():
    schema = yaml.safe_load((ROOT / "dbt" / "models" / "schema.yml").read_text())
    sources = {t["name"] for t in schema["sources"][0]["tables"]}
    assert sources == {t.name for t in CONTRACT}


def test_dbt_package_builds_on_duckdb(tmp_path):
    db = tmp_path / "olist.duckdb"
    con = duckdb.connect(str(db))
    con.execute("create schema olist_raw")
    for table in CONTRACT:
        columns = {c.name: DUCKDB_TYPES[c.type] for c in table.columns}  # dict repr is a DuckDB struct literal
        con.execute(
            f"create table olist_raw.{table.name} as "
            f"select * from read_csv('{csv_path(FIXTURES, table)}', header=true, columns={columns})"
        )
    con.close()

    subprocess.run(
        ["dbt", "build", "--project-dir", str(ROOT / "dbt"), "--profiles-dir", str(ROOT / "tests"),
         "--target-path", str(tmp_path / "target"), "--log-path", str(tmp_path / "logs")],
        env={**os.environ, "OLIST_RAW_SCHEMA": "olist_raw", "OLIST_CORE_TEST_DUCKDB": str(db)},
        check=True,
    )

    con = duckdb.connect(str(db))
    rows = con.execute(
        "select order_id, items_count, items_value, freight_total, payment_total, is_delivered_late "
        "from fct_orders order by order_id"
    ).fetchall()
    assert rows == [
        ("o1", 2, Decimal("150.00"), Decimal("15.75"), Decimal("165.75"), False),
        ("o2", 1, Decimal("20.00"), Decimal("7.00"), Decimal("27.00"), True),  # delivered after the estimate
        ("o3", 0, Decimal("0"), Decimal("0"), Decimal("0"), None),  # canceled: no items, no payments, not delivered
    ]
