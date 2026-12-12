# Verify CalcReceipt and ArchiveProof responses in Postman Runtime

Use the published synthetic workbook and PDF/A examples to see what the two Postman collections check. This replay runs the exact published response scripts against recorded results served on `127.0.0.1`. It needs no RapidAPI key and makes no live API requests.

## Run the replay

Clone or download the full Flamingo API Examples repository so the existing sample files are available. From the repository root, use Node.js 22 or later and npm:

```sh
cd postman/verify-receipts
npm ci --ignore-scripts --no-audit --no-fund
npm test
```

The first command installs the pinned packages. The replay itself runs on loopback with redirects, cookies and environment proxies disabled. It reads three existing published artifacts and prints JSON without writing any output files. The tested versions are Node.js 24.22.3, Postman Runtime 7.56.3 and Postman Collection SDK 5.3.1.

## Read the results

| Replay | What the Postman tests show | What the separate checksum check shows |
| --- | --- | --- |
| Recorded result | Both assertions pass for each API. CalcReceipt checks the fixture's calculation and preservation findings. ArchiveProof checks the before/after PDF/A-2b findings. | The decoded XLSX and two XML reports match their declared SHA-256 values and the published bytes. |
| Changed finding | HTTP 200 still passes. The fixture-result assertion fails when CalcReceipt's changed-cache count or ArchiveProof's added rule count changes. | This scenario changes the report finding only. |
| Same-length changed bytes | Both assertions still pass because the decoded byte count is unchanged. | The independently computed SHA-256 rejects the altered workbook or XML report. |

All six local responses return HTTP 200. An exit code of zero means the assertions and checksum results matched the expected outcomes, including the intentional failures above. The replay also binds the requests to the published synthetic input workbook and PDFs using their receipt hashes. Use the subscribed clients for live recalculation and PDF/A validation.

For your own authorized file, use the [CalcReceipt Python client](../../calcreceipt/) or [ArchiveProof Python client](../../archiveproof/) to verify the delivered artifacts. Review the returned workbook findings or PDF/A rule results before using the output. The collection assertions in this lab expect the exact published demonstration.

[Postman collection setup](../) · [Postman Runtime](https://github.com/postmanlabs/postman-runtime) · [CalcReceipt sample calculation](../../calcreceipt/demo/) · [ArchiveProof comparison receipt](../../archiveproof/demo/receipt.json)
