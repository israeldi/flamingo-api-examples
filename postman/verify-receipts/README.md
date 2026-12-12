# Replay Access, CreativePack, CalcReceipt, and ArchiveProof in Postman Runtime

See how the official Postman response checks handle a typed Access export, a CreativePack ZIP, a recalculated workbook, and a PDF/A comparison. The replay runs the published scripts against synthetic example responses served on `127.0.0.1`. It needs no RapidAPI key and makes no live API requests.

## Run the replay

Clone or download the full Flamingo API Examples repository so the existing sample files are available. From the repository root, use Node.js 22 or later and npm:

```sh
cd postman/verify-receipts
npm ci --ignore-scripts --no-audit --no-fund
npm test
```

The first command installs the pinned packages. The replay itself runs on loopback with redirects, cookies and environment proxies disabled. It checks four output artifacts and prints JSON without writing any output files. The tested versions are Node.js 24.22.3, Postman Runtime 7.56.3 and Postman Collection SDK 5.3.1.

## Access typed-JSON replay

The collection sends the [public synthetic ACCDB](../../sample-access.accdb) to loopback. The server returns the independently modeled [typed-JSON export](../../access-export-formats/synthetic-typed-export.json). Both files are checked against their pinned SHA-256 values. The response fixture represents a different set of fictional tables and is used to exercise the collection's checks without extracting the uploaded database.

- The modeled export passes the HTTP and manifest checks.
- A shorter row still returns HTTP 200 and fails the check that compares row widths with the declared columns.

See the [Access CSV ZIP and typed JSON guide](../../access-export-formats/) to compare the sample tables and see how typed JSON preserves a null separately from empty text.

## CreativePack ZIP replay

The [pinned CreativePack Action fixtures](https://github.com/israeldi/creativepack-optimize-action/tree/dcf9092247884d365073bdbd7018b5d882dfbec9/tests/fixtures) contain the fictional 1,481-byte input ZIP and its published optimization response. In lossless mode, the 457-byte result fits a 4,096-byte budget. The replay uses this small input in place of the larger ZIP embedded in the public Postman collection and runs the original response script unchanged.

- The published result passes the response, byte accounting, and SHA-256 checks.
- Changing only the status to `over_budget` fails the budget assertion. The byte digests still match.
- Changing one returned byte with the same length leaves the budget assertion passing. The collection’s SHA-256 assertion and the independent digest check both catch the change.

The [fixture provenance](fixtures/creativepack/provenance.json) records the original public source and exact digests. The [CreativePack preflight guide](https://israeldi.github.io/creativepack/) explains how to review the returned report and decide what to deliver.

## Read the results

| Replay | What the Postman tests show | What the separate checksum check shows |
| --- | --- | --- |
| Recorded result | Both assertions pass for each API. CalcReceipt checks the fixture's calculation and preservation findings. ArchiveProof checks the before/after PDF/A-2b findings. | The decoded XLSX and two XML reports match their declared SHA-256 values and the published bytes. |
| Changed finding | HTTP 200 still passes. The fixture-result assertion fails when CalcReceipt's changed-cache count or ArchiveProof's added rule count changes. | This scenario changes the report finding only. |
| Same-length changed bytes | Both assertions still pass because the decoded byte count is unchanged. | The independently computed SHA-256 rejects the altered workbook or XML report. |

All eleven local responses return HTTP 200. The table above describes the workbook and PDF/A samples. An exit code of zero means the assertions and checksum results matched the expected outcomes, including the intentional failures above. The replay also binds the requests to the published synthetic input workbook and PDFs using their receipt hashes. Use the subscribed clients for live recalculation and PDF/A validation. The CreativePack replay independently checks the decoded ZIP against the pinned published example.

For your own authorized file, use the [CalcReceipt Python client](../../calcreceipt/) or [ArchiveProof Python client](../../archiveproof/) to verify the delivered artifacts. Review the returned workbook findings or PDF/A rule results before using the output. The collection assertions in this lab expect the exact published demonstration.

[Postman collection setup](../) · [Postman Runtime](https://github.com/postmanlabs/postman-runtime) · [CalcReceipt sample calculation](../../calcreceipt/demo/) · [ArchiveProof comparison receipt](../../archiveproof/demo/receipt.json)
