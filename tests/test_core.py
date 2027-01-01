"""The contract, its agreement with the dbt sources, and a real build of the dbt package on DuckDB."""

import os
import subprocess
from datetime import date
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
DUCKDB_TYPES = {
    "string": "VARCHAR",
    "integer": "BIGINT",
    "number": "DECIMAL(18,2)",
    "f64": "DOUBLE",
    "timestamp": "TIMESTAMP",
}


def test_csv_header_is_checked_against_the_contract(tmp_path):
    for table in CONTRACT:  # includes the file that starts with a byte order mark
        assert csv_path(FIXTURES, table).name == table.file

    orders = CONTRACT[0]
    (tmp_path / orders.file).write_text("order_id,unexpected\n")
    with pytest.raises(ValueError, match=f"{orders.file}: header .*unexpected.* does not match contract .*customer_id"):
        csv_path(tmp_path, orders)
    (tmp_path / orders.file).write_text("")
    with pytest.raises(ValueError, match="does not match contract"):
        csv_path(tmp_path, orders)


def test_keys_and_types_follow_the_contract():
    tables = {t.name: t for t in CONTRACT}
    assert len(tables) == 9  # every file of the Olist dataset
    assert tables["orders"].primary_key == ("order_id",)
    assert tables["order_items"].primary_key == ("order_id", "order_item_id")
    assert tables["geolocation"].primary_key == ()
    types = {c.name: c.type for c in tables["geolocation"].columns}
    assert types["geolocation_lat"] == "f64"  # number + logicalTypeOptions.format
    assert {c.type for c in tables["order_items"].columns} == {"string", "integer", "timestamp", "number"}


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

    rows = duckdb.connect(str(db)).execute
    assert rows(
        "select order_id, items_count, items_value, freight_total, payment_total, is_delivered_late "
        "from fct_orders order by order_id"
    ).fetchall() == [
        ("o1", 2, Decimal("150.00"), Decimal("15.75"), Decimal("165.75"), False),  # delivered at noon of the promised day
        ("o2", 1, Decimal("20.00"), Decimal("7.00"), Decimal("27.00"), True),  # delivered after the estimate
        ("o3", 0, Decimal("0"), Decimal("0"), Decimal("0"), None),  # canceled: no items, no payments, not delivered
    ]
    assert rows("select count(*), sum(price) from fct_order_items").fetchall() == [(3, Decimal("170.00"))]
    assert rows(  # the canceled o3 is not revenue
        "select purchase_date, orders_count, items_revenue, payments_received from fct_daily_revenue order by 1"
    ).fetchall() == [
        (date(2018, 1, 1), 1, Decimal("150.00"), Decimal("165.75")),
        (date(2018, 1, 3), 1, Decimal("20.00"), Decimal("27.00")),
    ]
    assert rows("select customer_unique_id, city, lat, orders_count from dim_customers order by 1").fetchall() == [
        ("u1", "campinas", -23.0, 2),  # address of the latest of two orders; the point is the average of two
        ("u2", "rio de janeiro", None, 1),  # zip code prefix without a known point
    ]
    assert rows("select seller_id, lat, lng from dim_sellers order by 1").fetchall() == [
        ("s1", -23.0, -47.25),
        ("s2", None, None),
    ]
    assert rows("select product_id, category_name_english, volume_cm3 from dim_products order by 1").fetchall() == [
        ("p1", "perfumery", 2240),  # the translation file starts with a byte order mark
        ("p2", None, 3000),  # category without a translation
    ]
    assert rows("select comment_message from core_order_reviews where review_id = 'r1'").fetchall() == [
        ("fast delivery,\nwell packed",)  # a line break inside quotes stays inside the field
    ]
    # one comment is missing, the other is a single space
    assert rows("select count(*) from core_order_reviews where comment_message is null").fetchall() == [(2,)]
