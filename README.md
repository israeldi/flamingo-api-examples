# File-processing API examples and WooCommerce integrations

Five runnable Python examples and two free WooCommerce connectors for six focused APIs. The Python clients use the standard library, a local input file, and your own subscribed RapidAPI app key. The PatternCopy connector personalizes authorized PDF downloads; the ShelfRelay connector previews supported ONIX book-feed updates before changing store products.

Use the [Agensi workflow guide](PAID-WORKFLOWS.md) to choose a skill and see worked examples for PowerPoint, ebook delivery, translation handoffs and support procedures. Try the [local Windows release preflight](release-handoff/) to check the inputs for an installer handoff.

Read the [Flamingo API guides](https://flamingo-api-guides.flatemu1.chatgpt.site/) for the full workflow and compatibility notes. The [Flamingo API catalog](https://israeldi.github.io/apis.json) indexes the six listings, customer gateways, available OpenAPI contracts, and Postman quickstarts. The [repository copy](apis.json) supports catalog readers that start here.

## Check a worked example before setup

- **Review four sample API responses.** [Replay Access File Extractor, CreativePack, CalcReceipt, and ArchiveProof in Postman Runtime](postman/verify-receipts/) using local fixtures. Check the modeled Access manifest and verify the decoded ZIP, XLSX, and XML files with SHA-256. The replay needs no RapidAPI key.
- **See the WooCommerce workflows.** Compare the [original and stamped sewing-pattern PDF](https://israeldi.github.io/patterncopy/) to see how its size layers behave. Watch the [one-book ONIX preview](https://israeldi.github.io/products/shelfrelay-onix-demo/) to see the ISBN, price, and availability a merchant reviews before applying updates.

[Follow API quickstart and WooCommerce connector releases in your feed reader](https://github.com/israeldi/flamingo-api-examples/releases.atom) or [browse the release archive](https://github.com/israeldi/flamingo-api-examples/releases).

| Task | API | Example or integration |
| --- | --- | --- |
| Export MDB/ACCDB local tables to a CSV ZIP or typed JSON | [Access File Extractor](https://rapidapi.com/IsraelDiego/api/access-file-extractor) | [Python example](access_extract.py) · [Full guide](https://flamingo-api-guides.flatemu1.chatgpt.site/access-to-csv-json/) · [Compare a CSV ZIP and typed JSON offline](access-export-formats/) · [OpenAPI](access-export-formats/openapi.yaml) · [Compare plans](https://rapidapi.com/IsraelDiego/api/access-file-extractor/pricing) · [Watch the export comparison](https://israeldi.github.io/products/access-file-extractor-demo/) |
| Optimize PNG/JPEG assets inside an HTML5 advertising ZIP | [CreativePack](https://rapidapi.com/IsraelDiego/api/creativepack) | [Python example](creativepack_optimize.py) · [Full guide](https://flamingo-api-guides.flatemu1.chatgpt.site/html5-ad-zip-optimization/) · [Check a ZIP locally](https://github.com/israeldi/creativepack-optimize-action#check-your-zip-locally-first) · [Compare plans](https://rapidapi.com/IsraelDiego/api/creativepack/pricing) · [OpenAPI for ZIP analysis and optimization](creativepack/openapi.json) · [Watch ZIP preflight](https://israeldi.github.io/products/creativepack-zip-preflight/) |
| Add a visible buyer stamp while retaining supported PDF size layers | [PatternCopy PDF](https://rapidapi.com/IsraelDiego/api/patterncopy-pdf) | [Python example](patterncopy_stamp.py) · [WooCommerce connector](integrations/patterncopy-woocommerce/) · [Full guide](https://flamingo-api-guides.flatemu1.chatgpt.site/layered-pdf-personalization/) · [OpenAPI for PDF inspection, stamping, and usage](patterncopy/openapi.yaml) · [Compare plans](https://rapidapi.com/IsraelDiego/api/patterncopy-pdf/pricing) · [Watch layered PDF stamping](https://israeldi.github.io/products/patterncopy-demo/) |
| Preview and apply supported ONIX physical-book updates in WooCommerce | [ShelfRelay ONIX](https://rapidapi.com/IsraelDiego/api/shelfrelay-onix) | [Connector, source and installation](integrations/woocommerce/) · [Full guide](https://flamingo-api-guides.flatemu1.chatgpt.site/onix-to-woocommerce/) · [RapidAPI OpenAPI](shelfrelay/openapi.json) · [Compare plans](https://rapidapi.com/IsraelDiego/api/shelfrelay-onix/pricing) · [Watch the feed preview](https://israeldi.github.io/products/shelfrelay-onix-demo/) |
| Recalculate supported XLSX formula caches and inspect preservation findings | [CalcReceipt](https://rapidapi.com/IsraelDiego/api/calcreceipt) | [See the recorded before/after result](calcreceipt/demo/) · [Client and setup](calcreceipt/) · [OpenAPI for XLSX cache recalculation](calcreceipt/openapi.yaml) · [Compare plans](https://rapidapi.com/IsraelDiego/api/calcreceipt/pricing) · [Watch cache recalculation](https://israeldi.github.io/products/calcreceipt-demo/) |
| Check an explicit PDF/A profile and compare before/after failing rules | [ArchiveProof](https://rapidapi.com/IsraelDiego/api/archiveproof) | [See sample comparison receipt](archiveproof/demo/receipt.json) · [Client and setup](archiveproof/) · [OpenAPI for PDF/A validation and comparison](archiveproof/openapi.yaml) · [Compare plans](https://rapidapi.com/IsraelDiego/api/archiveproof/pricing) · [Watch PDF/A comparison](https://israeldi.github.io/products/archiveproof-demo/) |

The publisher of these APIs maintains this repository. Free plans are available; check current marketplace quotas and terms. Requests have hard monthly caps, and separate platform bandwidth fees may apply. A validation failure or deliberate retry can consume allowance. The Python examples make one request, refuse redirects, and do not automatically retry. Connector previews, scheduled checks and deliberate retries also consume allowance.

## Review invoice and payment exports locally

[Reconcile](https://reconcile-spreadsheet-review.idiego612.chatgpt.site/) is a standalone desktop browser application for comparing invoice and payment exports that share exact reference IDs. Load supported XLSX workbooks, CSV/TSV files or pasted tables. Review missing records, amount or currency differences, duplicate references and invalid values, inspect the original source rows, and export the review evidence.

[Try the current free application](https://reconcile-spreadsheet-review.idiego612.chatgpt.site/try/) · [Get the full application (regular price US$9; see the current checkout price)](https://idiego612.itch.io/reconcile-csv-review)

The free trial allows 25 selected data rows per source; the full download allows 10,000. Both retain the 5 MiB input and 100 selected-column limits. The application processes files locally, without runtime AI calls or a subscription. Matching preserves leading zeros, case and spaces. Customer-ID differences are advisory review findings, not identity verification. The full download includes source and documentation under Apache-2.0; see the product page for supported inputs and current limits. AI assistance was used in development and documentation.

The [Reconcile Excel guide](https://reconcile-spreadsheet-review.idiego612.chatgpt.site/guides/excel-reconciliation-methods/) shows how to preserve literal reference IDs and trace unmatched records.

## Check PowerPoint chart data with a standalone skill

[ChartReceipt's quickstart and original fictional example](chartreceipt/) show how to compare supported native PowerPoint chart caches with their embedded XLSX stored values and receive HTML/JSON reports. ChartReceipt is a separate [**$9 one-time Agensi skill**](https://www.agensi.io/skills/chartreceipt-powerpoint-chart-data-checker). It uses Python 3.10+ in your authorized file-capable agent workspace and needs no RapidAPI key, API subscription, Office installation or pip package. Your agent/provider's permissions, data handling and any execution charges still apply.

The [ChartReceipt walkthrough](https://israeldi.github.io/chartreceipt/) traces a chart cache value to the exact cell in the embedded workbook.

## Inspect an ONIX and EPUB delivery example

[EditionReceipt's original fictional example](editionreceipt/) pairs an exported ONIX product with its delivery EPUB and shows the exact HTML/JSON comparison result. [EditionReceipt is available on Agensi for $15 one-time](https://www.agensi.io/skills/editionreceipt-compare-onix-with-the-delivery-epub); check the listing for current pricing, purchase terms and supported scope. The public example demonstrates a creator-local metadata check and explains its requirements, uncertainty and limits.

The [EditionReceipt walkthrough](https://israeldi.github.io/editionreceipt/) shows how to distinguish the ebook ISBN from the print record and the EPUB package identifier.

## Review translation changes before release

The [LocaleReceipt walkthrough](https://israeldi.github.io/localereceipt/) shows how a translation checklist can find a missing key, a retired key, and two changed source strings even when both files contain four keys.

## Check a troubleshooting guide

The [GuideBranch walkthrough](https://israeldi.github.io/guidebranch/) checks all nine answer paths in the published fictional TableNest support guide. [Replay a corrected answer](https://israeldi.github.io/guidebranch/replay-a-corrected-answer/) to compare the original, corrected, and uncertain JSON results.

## Inspect the PDF/A and XLSX results before trying an API

- **ArchiveProof** compares two [original sample PDFs](archiveproof/) against PDF/A-2b. The [comparison receipt](archiveproof/demo/receipt.json) identifies the failed rule introduced in the second file. [Original validation XML](archiveproof/demo/after-verapdf.xml) shows the supporting finding.
- **CalcReceipt** refreshes stored formula values in an [original sample workbook](calcreceipt/sample.xlsx). Open the [recalculated workbook](calcreceipt/demo/calculated.xlsx) and its [calculation report](calcreceipt/demo/report.json) to see ten refreshed formula caches and the deliberate division-by-zero finding.

The [ArchiveProof walkthrough](https://israeldi.github.io/archiveproof/) reproduces a PDF/A-2b comparison. The [CalcReceipt walkthrough](https://israeldi.github.io/calcreceipt/) shows why Python can return a stale or missing formula value.

You can download those examples without an API key. Choose an API plan and use your own RapidAPI app key when you're ready to submit a file.

## Try one API in Postman

[Download the six OpenAPI specs and Postman collections](https://github.com/israeldi/flamingo-api-examples/releases/tag/quickstarts-2026-12-12) as a single ZIP with the published SHA-256 checksum.

Use the [file upload troubleshooting guide](https://israeldi.github.io/flamingo-postman-request-bodies/) to check the request body, Content-Type, and bytes for all six APIs. Its local example needs no API key.

Choose one of the six imported collections in the [public Postman workspace](https://www.postman.com/idiego612-5459945/flamingo-apis-quickstarts/overview), including [CalcReceipt](https://www.postman.com/idiego612-5459945/flamingo-apis-quickstarts/collection/59374683-6bc11098-b4ba-4715-9ce8-ebbb89c86754?sideView=agentMode) and [ArchiveProof](https://www.postman.com/idiego612-5459945/flamingo-apis-quickstarts/collection/74c66hf/archiveproof-fictional-pdf-a-comparison?sideView=agentMode), or download a [collection JSON file](postman/) and import it into your own workspace. Keep your subscribed app key as a local value, leave shared values blank, and send one chosen request. Access, PatternCopy and CalcReceipt need local selection of the linked synthetic file; CreativePack, ShelfRelay and ArchiveProof embed their demonstration input.

The original four collections—Access, CreativePack, PatternCopy and ShelfRelay—were verified while signed out, and their response scripts passed checks in the official Runtime against synthetic responses. CalcReceipt and ArchiveProof were imported into the existing public workspace on December 6, 2026; their response checks retain their separate fixture-specific offline qualification. No processing request was sent for these imports. See the [setup and verification notes](postman/README.md) before your first request.

## Use the APIs from your agent

The free [Flamingo File Tools skill on Agensi](https://www.agensi.io/skills/flamingo-file-tools-access-pdf-zip-onix) now includes instructions and self-contained temporary Python clients for Access exports, CreativePack ZIP optimization, PatternCopy inspection/stamping and ShelfRelay previews.

Ask your Agensi-connected agent for the job, for example: “Use Flamingo File Tools to export this authorized Access snapshot to a CSV ZIP. Preserve the original and give me the output and table counts.” The agent loads the selected client through Agensi, runs the authorized operation in your chosen private workspace, delivers the result files and removes the temporary script.

The direct route requires macOS/Linux, Python 3.10+ with a working HTTPS trust store, file/shell/network access, your privately configured `RAPIDAPI_KEY` or explicit private key file, and a separate active subscription for each API you choose. It needs no additional Flamingo MCP server, pip install or separate client download. The skill is free; hosted processing is separately metered, and no API allowance is included with the skill. Reuse existing keys and authorized setup. The included optional setup helper accepts hidden input in your own private Terminal on the same host and OS user as the agent; a laptop key file does not configure a remote agent. Never paste a key into chat. The agent must explain missing prerequisites and obtain authorization for the selected file upload before processing.

For clients that use local stdio MCP, [Flamingo File Tools MCP](https://github.com/israeldi/flamingo-file-tools-mcp) is another way to run the four file workflows. Get the current MCPB bundle from [GitHub Releases](https://github.com/israeldi/flamingo-file-tools-mcp/releases/latest) and use the [bundle verification guide](https://israeldi.github.io/flamingo-file-tools/) to check its checksum and discover the available tools. The `capabilities` check requires no key or file upload. See the bridge’s [compatibility and data-handling notes](https://github.com/israeldi/flamingo-file-tools-mcp#readme) for bundle and manual setup instructions.

Both routes use separately subscribed RapidAPI access and the same bounded service contracts. PatternCopy inspection and stamping are separate requests. ShelfRelay produces a projection for review rather than making store changes. Neither route automatically retries a processing call.

## Set up the Python examples

Use Python 3.10 or newer with a configured HTTPS trust store. Download or clone this repository, open a Bash or zsh terminal in its directory, and subscribe to the relevant API on RapidAPI. Enter your own app key without putting it in a command argument:

```sh
printf 'RapidAPI key: '
read -rs RAPIDAPI_KEY
export RAPIDAPI_KEY
printf '\n'
```

The key remains in your shell environment. Keep it out of browser code, source control, screenshots, and shared history. The source file is uploaded through RapidAPI when you run a script. Use the included synthetic samples for your first request; read the relevant listing’s processing and privacy information before uploading sensitive files.

If Python reports a certificate error, configure its trusted certificate store. Keep HTTPS certificate verification enabled.

<a id="choose-your-workflow"></a>

## Export Access tables to CSV or JSON

```sh
python3 access_extract.py sample-access.accdb --format csv --output tables.zip
```

To choose JSON instead:

```sh
python3 access_extract.py sample-access.accdb --format json --output tables.json
```

Choose a new output filename in an existing writable folder. The Access client checks that folder before uploading and does not create missing folders. A later filesystem change can still prevent saving; keep the chosen folder available while the request runs.

The CSV ZIP includes `manifest.json` mapping original table names to numbered CSV members. JSON includes a manifest and ordered row arrays aligned with column definitions. Exact decimal, currency, and large-integer values use strings; null and empty text stay distinct in JSON. Local date/time values have no invented timezone.

The example checks output structure and manifest consistency without extracting ZIP members. Input is limited to 40 MiB; serialized output to 32 MiB. The service handles supported local tables from a healthy snapshot, not forms, reports, macros, saved-query execution, linked-data resolution, or application migration. Encryption and several complex column types are unsupported; consult the listing before choosing a source.

The owned `sample-access.accdb` is an ACCDB V2010 file containing one `DemoInventory` table with two artificial inventory rows. It contains no personal or customer records.

The [Access-to-SQLite walkthrough](https://israeldi.github.io/access-to-sqlite/) loads a typed JSON example into SQLite and verifies the stored values.

## Reduce an HTML5 advertising ZIP’s image payload

```sh
python3 creativepack_optimize.py sample-creative.zip --budget-bytes 150000 --mode lossless --output optimized.zip --report report.json
```

Set the byte target to your actual delivery destination’s limit. `150000` is an example, not a universal advertising requirement. The script verifies returned archive and member hashes, byte counts, paths, and the report before saving two new files.

`lossless` checks eligible PNG/JPEG changes against decoded pixels. Explicit `--mode balanced` permits image-color changes; review the artwork before shipping. Nonimage member bytes, dimensions, formats, and paths are preserved. A whole-ZIP result never grows but may remain `over_budget`; already-optimized assets, fonts, or code can make the target unattainable. A size result is not ad-network approval or malware certification.

Choose two new output filenames in existing writable folders; create any missing folders before running the command. The client checks both folders before uploading, makes one processing request, and does not retry automatically. Existing files remain protected if another process creates one after the check.

Input limits are 8 MiB compressed, 32 MiB expanded, and 256 members, with additional image limits. The owned `sample-creative.zip` contains original demonstration HTML, CSS, JavaScript, PNG, and JPEG assets.

For a build pipeline, use the [CreativePack GitHub Action](https://github.com/israeldi/creativepack-optimize-action). It makes one processing request, saves a verified ZIP and report, and can fail the build when the complete archive remains over budget. Its setup instructions pin the reviewed runtime commit and show how to supply your subscribed key through a GitHub Actions secret. Find the Action on [GitHub Marketplace](https://github.com/marketplace/actions/creativepack-html5-zip-optimizer).

The [CreativePack walkthrough](https://israeldi.github.io/creativepack/) checks a returned ZIP against its report and a separate delivery byte budget.

## Personalize a layered sewing-pattern PDF

Watch the [88-second PatternCopy demo](https://www.youtube.com/watch?v=d_EdOoZVCAw) to see a buyer stamp with selectable S/M/L size layers. It uses original fictional artwork and buyer details, with actual locally processed PDF output.

The [PatternCopy layer check](https://israeldi.github.io/patterncopy/) compares the S/M/L groups, default visibility, and page geometry in the public example.

**Who is this for?** Pattern publishers who want to add a visible buyer/order label to PDFs they are authorized to distribute. PatternCopy can retain supported size layers that already exist in the source; it does not create missing layers or reverse a flattened PDF. The demonstration's S/M/L layers were present before personalization. If your goal is simply to print one size from a purchased pattern, first check whether its original PDF contains selectable layers.

```sh
python3 patterncopy_stamp.py sample-pattern.pdf --text "Licensed to Alex Example - Order 1042" --output personalized.pdf
```

Choose a new `--output` path in an existing writable folder. The client checks that folder before sending the request; later filesystem changes can still prevent saving.

The example sends raw PDF bytes and base64-encoded JSON stamp options in a request header. It verifies the response’s required SHA-256 before saving a new PDF. Optional flags include `--position bottom-left`, `--font-size 9`, and `--margin 12`.

The service retains supported optional-content layers and original page geometry. Open the result and check size toggles, stamp placement, and print scale for your source. A visible stamp is editable traceability, not DRM or a guarantee against copying.

Limits include 20 MiB/100 pages of source, 24 MiB output, and up to 160 characters that fit the page. Supported text is unshaped left-to-right glyphs in the included DejaVu Sans font. Encryption, signatures, attachments, scripts, XFA, unsafe actions, and other unsupported features are rejected. The owned `sample-pattern.pdf` is a synthetic layered demonstration, not a redistributed commercial pattern.

For supported simple WooCommerce downloadable products, use the free [PatternCopy connector 0.1.1 and installation guide](integrations/patterncopy-woocommerce/). The unchanged GPLv2-or-later source and installable ZIP are available here. Its scope is one to five local PDFs; source-directory protection remains your store’s responsibility. [Service onboarding](https://flamingoapis.synology.me:8443/) is also available.

## Preview ONIX book updates in WooCommerce

The [55-second ShelfRelay demo](https://www.youtube.com/watch?v=FAHl9yr5u_o) shows a recorded local result for one fictional book and a diagram of preview, review and application.

The [ShelfRelay price check](https://israeldi.github.io/shelfrelay-onix/) verifies the market, currency, and tax-entry convention in an ONIX feed before a WooCommerce import.

The free [ShelfRelay 0.1.5 staging review candidate](https://raw.githubusercontent.com/israeldi/flamingo-api-examples/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/downloads/shelfrelay-for-woocommerce-0.1.5.zip), its [matching GPLv2-or-later source](https://github.com/israeldi/flamingo-api-examples/tree/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/shelfrelay-for-woocommerce/) and [checksums and qualification](https://github.com/israeldi/flamingo-api-examples/blob/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/release-0.1.5.json) point to the same frozen commit. Follow the [installation and preview instructions](integrations/woocommerce/README.md). The [previous 0.1.3 ZIP](https://raw.githubusercontent.com/israeldi/flamingo-api-examples/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/downloads/shelfrelay-for-woocommerce-0.1.3.zip) remains available unchanged.

The connector requires WooCommerce, PHP 8.1+ with the documented extensions, and a separate subscribed RapidAPI application key. Start on staging with the fictional sample and inspect the preview before approving changes. It supports ONIX 3.0/3.1 physical editions, one ISBN per simple product and one source authority. It does not include a supplier catalogue, convert currency/tax, infer stock quantities or reconcile multiple suppliers.

WordPress.org accepted the corrected 0.1.5 package for the existing review on December 14, 2026, and the reviewer was notified in the original conversation. [PR #4](https://github.com/israeldi/flamingo-api-examples/pull/4) contains the SQL identifier correction and verification evidence. **Manual approval and WordPress.org directory publication remain pending.**

The corrected PHP code passed 15 activation and SQL workflow checks in WordPress 7.2 / PHP 8.4.28 / WooCommerce 11.3.2 on Playground/SQLite. Plugin Check completed 31 static checks with 0 errors and 4 documented warnings. The readme's tested-version header was then aligned with the tested WordPress 7.2 before the accepted upload; all PHP, assets and license bytes remained unchanged. Native MySQL and the full Plugin Check runtime suite remain unverified. See the [complete test results and limits](https://github.com/israeldi/flamingo-api-examples/tree/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/verification/0.1.5/). Installing this connector does not change the hosted API runtime.

## Python output handling and verification

All output paths must be new. These scripts refuse to overwrite an existing file or symlink. A successful integrity check verifies the delivered container and supported response fields; compare exported values and inspect PDF/artwork behavior before production use.

The examples were checked offline against released contracts and synthetic responses. Access’s sample also passed local CSV and JSON extraction through the released engine. CreativePack and PatternCopy samples were retrieved from their public fixed-sample routes over verified HTTPS. This offline record does not claim authenticated end-to-end gateway testing of those three Python examples or evidence of customer adoption. CalcReceipt has a separate [actual standalone-client gateway demonstration and quota-stop record](calcreceipt/), using an original fictional workbook. ArchiveProof also has a [complete actual gateway receipt, original XML reports and free-plan quota-stop record](archiveproof/), using original fictional PDFs.

Run `python3 SCRIPT.py --help` for each CLI. Marketplace requests and backend resource caps can differ; refer to the current API listing for the full contract and support route.
