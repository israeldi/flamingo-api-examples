# Keep Access export identifiers and empty notes intact in DuckDB

A digit-only part code is a text identifier. A price may need a fixed decimal scale. And a blank note can represent either a database null or an intentionally empty string. This DuckDB exercise shows how to define all three explicitly in a fictional Microsoft Access inventory export.

## Run the import

Use Python 3.10 or newer and [DuckDB for Python](https://duckdb.org/docs/stable/clients/python/overview). Clone or download [Flamingo API Examples](https://github.com/israeldi/flamingo-api-examples) and run this from the repository root. The program reads two bundled fixtures and runs locally without a Microsoft Access installation or an API key. The examples were checked with `duckdb==1.5.4`.

```python
import json
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import duckdb

fixtures = Path("access-export-formats")
typed = json.loads((fixtures / "synthetic-typed-export.json").read_text(encoding="utf-8"))

with ZipFile(fixtures / "synthetic-csv-export.zip") as archive, TemporaryDirectory() as folder:
    manifest = json.loads(archive.read("manifest.json"))
    part_table = next(table for table in manifest["tables"] if table["name"] == "Part Log, North")
    member = Path(folder) / "parts.csv"
    member.write_bytes(archive.read(part_table["csv_member"]))

    with duckdb.connect(":memory:") as database:
        observed = database.execute(
            """
            SELECT PartCode, UnitPrice, Note
            FROM read_csv(
                ?,
                header = true,
                columns = {'PartCode': 'VARCHAR', 'UnitPrice': 'DECIMAL(12,4)', 'Note': 'VARCHAR'},
                allow_quoted_nulls = false
            )
            ORDER BY PartCode
            """,
            [str(member)],
        ).fetchall()

    expected = sorted(
        (code, Decimal(price), note)
        for code, price, note in next(table["rows"] for table in typed["tables"] if table["id"] == part_table["id"])
    )
    assert len(observed) == part_table["rows"] == 3
    assert observed == expected

for code, price, note in observed:
    displayed_note = "NULL" if note is None else repr(note)
    print(f"{code}  {price:.4f}  {displayed_note}")
total = sum(price for _, price, _ in observed)
assert total == Decimal("15.5500")
print(f"Total: {total:.4f}")
```

Expected output

```text
0007  12.3400  NULL
0091  0.0100  ''
0103  3.2000  'Check, then mark "ready"\nRack B'
Total: 15.5500
```

## Why the result is different

On this exact file, DuckDB 1.5.4’s default CSV reader already kept the leading zeros. It inferred `DOUBLE` for the prices and returned SQL NULL for both blank notes. The explicit import above uses fixed decimals and preserves the quoted empty field. Use [DuckDB’s CSV options](https://duckdb.org/docs/stable/data/csv/overview) to set the types and null handling for your own file.

- `VARCHAR` preserves identifiers such as `0007`. `DECIMAL(12,4)` matches the precision needed for these sample prices. Choose precision and scale from your own data.
- The fixture has an unquoted blank for the missing note and a quoted empty field for the empty note. With `allow_quoted_nulls = false` and DuckDB’s default empty null marker, DuckDB preserves that difference. Check the original export or its documented encoding before relying on this behavior. Use typed JSON if the CSV writer emits both cases the same way.
- Let DuckDB parse the quoted field across lines. Compare the loaded row count with the manifest instead of counting physical lines in the CSV.

Start with the [free export fixtures and format comparison](README.md). When you need to export a real Access snapshot, review the [supported source files and limits in the operation guide](https://israeldi.github.io/flamingo-api-operations/#access-export).
