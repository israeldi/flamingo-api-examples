# An XLSX formula is not the same as its stored result

**Recorded CalcReceipt walkthrough · original fictional workbook · November 1, 2026**

The source workbook contains `10` and `2`, and a formula that adds them. Its deliberately stale stored result is `999`. In the recorded CalcReceipt run, that cache becomes `12`, the original formula remains present, and the calculation report identifies the change.

## Explore the recorded cells interactively

Open the [free CalcReceipt workbook explorer](https://calcreceipt-demo.idiego612.chatgpt.site/) to select any of the ten Results cells and compare its preserved formula, original cache and recorded calculated cache. Filters separate stale numbers, missing caches and calculation errors; the `#REF!` text stays distinct from the `#DIV/0!` error.

The explorer presents the same November 1, 2026 record and offers byte-identical source-workbook, returned-workbook, report and verification downloads. Viewing the example needs no account or API request. Hosted processing remains a separate, metered service under the contract and plan terms below.

Next, [classify two fictional cells that both show `#REF!` in the browser](https://israeldi.github.io/calcreceipt/identify-the-formula-error/). Check which saved cell is text and which is a formula error.

Follow [new spreadsheet and Office file checks](https://israeldi.github.io/portfolio-release-feed/office/) for worked Excel, PowerPoint, Access, and invoice examples.

## Process your own workbook

The recorded example below is free to inspect. When you need to refresh supported formula caches in your own XLSX files, CalcReceipt is available through RapidAPI:

- **Basic:** $0/month for 3 requests — try a supported, authorized workbook.
- **Pro:** $9/month for 250 requests — for recurring spreadsheet-processing workflows.
- **Ultra:** $19/month for 1,000 requests — for higher monthly volume.

[Compare current plans and subscribe on RapidAPI](https://rapidapi.com/IsraelDiego/api/calcreceipt/pricing) · [Review supported workbook limits](../CONTRACT.md) · [Start with the Postman or Python instructions](../README.md).

These are the published plan limits; confirm the current checkout terms, hard caps and any platform bandwidth fees before subscribing. The free example, client and Agensi instruction skill do not include hosted-processing allowance. Use an authorized file and your own subscribed private API key. A successful response is not a guarantee of Excel parity or business correctness.

<p><a href="stored-result-explained.png"><img src="stored-result-explained.png" width="480" alt="Fictional CalcReceipt example: inputs 10 and 2, formula Inputs!A1+Inputs!B1, deliberately stale stored result 999, and recorded stored result 12 with the formula preserved. Results!A6 still produces #DIV/0! and requires review. Recorded November 1, 2026 with LibreOffice Calc 7.4.7.2; creator and AI assistance disclosed."></a></p>

[Open the full-size explanation](stored-result-explained.png).

**Video:** [Watch the 47-second explanation](https://www.youtube.com/shorts/2sWUEiwyWHw). This silent, captioned visualization uses the existing fictional record and shows no new API run. Creator and AI assistance are disclosed in the video.

A values-only reader can encounter an old or missing stored result even when formula text exists. For example, the official openpyxl documentation explains that [`data_only` selects stored values](https://openpyxl.readthedocs.io/en/stable/tutorial.html#loading-from-a-file) and that [openpyxl does not evaluate formulas](https://openpyxl.readthedocs.io/en/stable/simple_formulae.html#using-formulae). The original workbook was created by the [included standard-library generator](../generate_sample.py). The November 1 calculation was performed by LibreOffice, not openpyxl.

**Reproduce the readback in Python:** [Download the tested openpyxl 3.1.5 example (ZIP)](openpyxl-readback.zip). The December 8, 2026 read-only test opens the two original fictional workbooks with both formula and stored-value modes, checks all ten preserved formulas and the XML cache elements, and verifies the original SHA-256 hashes. It reads `999` before and `12` after in Results!A1. Results!A5 returns Python `None` both before and after, but its cell type and XML distinguish a missing cache from an explicit empty string. Results!A6 is a typed calculation error, whereas Results!A9 is ordinary error-looking text. Review the included script and run it in an isolated environment with openpyxl 3.1.5. The ZIP includes the exact fixtures and actual JSON readback. No workbook upload, new API call or calculation is performed by this test; it is not a customer result or Excel-parity test.

To practice identifying an error without reusing the full demo workbook, [compare two cells that both read as `#REF!`](https://github.com/israeldi/israeldi/blob/main/calcreceipt-cache-types/README.md). The free example includes a fictional XLSX and a local Python check that reads saved values and cell types without recalculating or uploading the workbook.

## Inspect the existing files without a key

- [Original fictional source workbook](../sample.xlsx): 1,822 bytes, with two stale caches and eight missing caches.
- [Returned workbook](calculated.xlsx): 1,861 bytes, containing the recorded refreshed caches.
- [Complete calculation report](report.json): typed before/after results, errors and preservation findings.
- [Verification record](verification.json): the November 1 gateway run, original client identity and file hashes.

These are already recorded artifacts. Reading or downloading them does not upload a workbook or call the API. The workbook contains no customer data or real financial model.

## What changed in the ten formula cells?

`Inputs!A1` is `10` and `Inputs!B1` is `2`. All cells below are on the `Results` sheet. Formula text comes from the original source generator; cache kinds and values come from the complete report. Numeric values are shown as the report's lexical strings.

| Cell | Preserved formula | Original cache | Recorded calculated cache |
| --- | --- | --- | --- |
| A1 | `Inputs!A1+Inputs!B1` | number: `"999"` | number: `"12"` |
| A2 | `A1*2` | number: `"999"` | number: `"24"` |
| A3 | `IF(A1=12,"ready","wrong")` | missing | string: `"ready"` |
| A4 | `A1=12` | missing | boolean: `"1"` (true) |
| A5 | `""` | missing | string: `""` (empty string) |
| A6 | `1/0` | missing | **error: `"#DIV/0!"`** |
| A7 | `DATE(2026,11,1)` | missing | number: `"46327"` |
| A8 | `ROUND(0.1+0.2,2)` | missing | number: `"0.3"` |
| A9 | `"#REF!"` | missing | **string: `"#REF!"`** |
| A10 | `"café"` | missing | string: `"café"` |

Ten caches changed, but **the result still requires review**. `Results!A6` contains a genuine calculation error, so the report sets `review_required` to `true`. By contrast, A9 contains ordinary text that looks like an error; its kind is `string`. Missing cache, empty string, numeric zero and error are different states. The date expression's recorded cache is the number `46327`; the report retains workbook date conventions without inventing a timezone.

## What the recorded checks establish

The report identifies **LibreOffice Calc 7.4.7.2** as the calculation engine. For this fixture, it reports preserved original formulas, preserved non-formula cells, and byte-identical other package parts. The service calculates a scratch copy and patches supported formula caches into the source package.

This is an earlier standalone-client run through the published RapidAPI gateway. It is not a new execution, customer result or Agensi-connected-agent run. The [verification record](verification.json) identifies the exact client revision used; the current setup/client documentation may describe a later revision.

A successful response does not certify Microsoft Excel parity, business logic, financial correctness or rendered appearance. Charts and drawings can be preserved without their caches being refreshed. Numeric strings are engine results, not a promise of exact-decimal arithmetic. Review the error list, cache changes, preservation findings and any unrefreshed derived parts for each result.

## Try an authorized workbook

1. Read the [supported XLSX contract](../CONTRACT.md) before selecting a file. Limits include 4 MiB compressed input and 10,000 ordinary formula cells; macros, external data, tables/pivots and several special formula types are unsupported.
2. Review the [current RapidAPI plan and terms](https://rapidapi.com/IsraelDiego/api/calcreceipt/pricing). Processing requires your own active subscription and private application key. Free example files do not include hosted-processing allowance; separate platform bandwidth fees may apply.
3. Follow the [Postman or Python setup instructions](../README.md). Upload only a file you are authorized to process, make one deliberate request, and inspect the returned workbook and full report before using the results. Importing a collection does not call the API; sending a processing request can consume allowance.

CalcReceipt's creator maintains this example. AI assistance was used in development and documentation. The original workbook and recorded result remain unchanged by this walkthrough.
