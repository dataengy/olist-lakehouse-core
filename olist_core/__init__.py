"""Stack-independent reading of the Olist data contract (ODCS v3).

A setup maps `Column.type` to its own warehouse types and bulk-loads the file
returned by `csv_path`; nothing here knows about a particular stack.
"""

import csv
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Column:
    name: str
    type: str  # ODCS logicalType: string | integer | number | timestamp; f64 for a number with that format
    required: bool


@dataclass(frozen=True)
class Table:
    name: str
    file: str
    columns: tuple[Column, ...]
    primary_key: tuple[str, ...]


def load_contract(path) -> list[Table]:
    """Tables of the ODCS contract at `path`, in file order."""
    tables = []
    for obj in yaml.safe_load(Path(path).read_text(encoding="utf-8"))["schema"]:
        props = obj["properties"]
        keys = sorted((p for p in props if p.get("primaryKey")), key=lambda p: p["primaryKeyPosition"])
        tables.append(
            Table(
                name=obj["name"],
                file=obj["physicalName"],
                columns=tuple(Column(p["name"], _type(p), p["required"]) for p in props),
                primary_key=tuple(p["name"] for p in keys),
            )
        )
    return tables


def _type(prop) -> str:
    """`number` is a 2-decimal amount unless logicalTypeOptions.format says otherwise (f64 for coordinates)."""
    if prop["logicalType"] == "number" and "logicalTypeOptions" in prop:
        return prop["logicalTypeOptions"]["format"]
    return prop["logicalType"]


def csv_path(data_dir, table: Table) -> Path:
    """Path of the table's CSV in `data_dir`.

    Raises ValueError when the file's header differs from the contract: every
    setup loads by position after skipping the header, so drift would silently
    put values into the wrong columns.
    """
    path = Path(data_dir).expanduser() / table.file
    with path.open(newline="", encoding="utf-8-sig") as f:
        header = next(csv.reader(f), [])
    expected = [c.name for c in table.columns]
    if header != expected:
        raise ValueError(f"{path}: header {header} does not match contract {expected}")
    return path
