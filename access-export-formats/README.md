# Read an Access MDB or ACCDB CSV ZIP and compare it with typed JSON

An Access File Extractor CSV export puts the original table names in `manifest.json` and the rows in numbered members such as `tables/0.csv`. Follow each table's `csv_member` entry to match it with the right data file. Choose typed JSON when your next step needs to tell a database null from an empty text value.

[Download the CSV ZIP](synthetic-csv-export.zip?raw=1) · [Open the typed JSON](synthetic-typed-export.json) · [OpenAPI description](openapi.yaml) · [Watch Access File Extractor Compare CSV ZIP and Typed JSON](https://israeldi.github.io/products/access-file-extractor-demo/)

These two original fictional fixtures represent the same tables. They model the response shapes for an offline reading exercise. No database or hosted extraction is needed for this exercise.

| Original table | CSV member | Rows |
| --- | --- | ---: |
| Part Log, North | `tables/0.csv` | 3 |
| Retired Parts | `tables/1.csv` | 0 |

## Match each CSV file to the original Access table

Open `manifest.json` inside the ZIP. Each table supplies its name, column order, row count, and member path. A table with zero rows can still have a CSV member containing its column headers. In typed JSON, the corresponding table has an empty `rows` array.

In **Part Log, North**, the first two notes both read as empty strings through Python's standard CSV parser. In the typed JSON fixture, the first is `null` and the second is `""`. The third note contains a comma and a newline, so a physical CSV line count gives the wrong row count. The `UnitPrice` JSON values are strings such as `"12.3400"`, which keep the sample's exact decimal text. The text part codes include leading zeros.

## Verify the two sample exports offline

The [blank-note regression test on DEV](https://dev.to/israeldi/two-blank-csv-cells-can-represent-different-source-values-10kp) uses these same fixtures and explains how an explicit CSV quoting convention can preserve the source states.

Use the [keyless Access Postman Runtime replay](../postman/verify-receipts/#access-typed-json-replay) to see the published collection accept this modeled export and reject a row that disagrees with its manifest.

From the repository root, run the following with Python 3.10 or newer. The released client's `verify_output` checks the containers against their manifests. The rest of the example reads the sample values without unpacking the ZIP to disk.

```bash
python3 -B - <<'PY'
import csv
import io
import json
from pathlib import Path
from zipfile import ZipFile

from access_extract import verify_output

fixtures = Path("access-export-formats")
csv_path = fixtures / "synthetic-csv-export.zip"
json_data = (fixtures / "synthetic-typed-export.json").read_bytes()
csv_manifest = verify_output(csv_path.read_bytes(), "csv")
json_manifest = verify_output(json_data, "json")
assert csv_manifest["total_rows"] == json_manifest["total_rows"] == 3

with ZipFile(csv_path) as archive:
    for table in csv_manifest["tables"]:
        member = table["csv_member"]
        text = archive.read(member).decode("utf-8")
        rows = list(csv.DictReader(io.StringIO(text, newline="")))
        print(f"{table['name']} -> {member}: {len(rows)} rows")
        if table["name"] == "Part Log, North":
            print(f"CSV first two notes: {[row['Note'] for row in rows[:2]]!r}")

json_rows = json.loads(json_data)["tables"][0]["rows"]
print(f"JSON first two notes: {[row[2] for row in json_rows[:2]]!r}")
assert json_rows[0][2] is None and json_rows[1][2] == ""
PY
```

```text
Part Log, North -> tables/0.csv: 3 rows
CSV first two notes: ['', '']
Retired Parts -> tables/1.csv: 0 rows
JSON first two notes: [None, '']
```

## Export an Access snapshot

When you are ready to extract supported local tables from an authorized MDB or ACCDB, [open Access File Extractor on RapidAPI](https://rapidapi.com/IsraelDiego/api/access-file-extractor) and review the current plan before making a request. Start with a healthy snapshot within the 40 MiB input limit. Use the manifest to check table names, column order, and row counts before importing the result. The fictional files above can be inspected without an account or an API call.

Use the [Access File Extractor operation guide](https://israeldi.github.io/flamingo-api-operations/#access-export) to choose an export format for your own supported MDB or ACCDB. The [CSV and JSON guide](https://flamingo-api-guides.flatemu1.chatgpt.site/access-to-csv-json/) covers compatibility and making a first request. Follow the [offline Access-to-SQLite walkthrough](https://israeldi.github.io/access-to-sqlite/) if your next step is loading typed rows into SQLite.

[Follow revisions to the Access export examples (Atom)](https://github.com/israeldi/flamingo-api-examples/commits/main/access-export-formats.atom) in your feed reader.

Follow [new spreadsheet and Office file checks](https://israeldi.github.io/portfolio-release-feed/office/) for worked Excel, PowerPoint, Access, and invoice examples.
