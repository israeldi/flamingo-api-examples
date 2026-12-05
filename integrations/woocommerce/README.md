# Idiego ONIX Book Feed Updates for WooCommerce

Preview supported ONIX book-feed updates before applying them to a WooCommerce catalogue. The connector is free and licensed under GPLv2 or later. Processing requires a separate subscribed RapidAPI application key; a free Basic plan is available for an initial compatibility check.

**[Download the installable review candidate — 0.1.4](downloads/idiego-onix-book-feed-updates-for-woocommerce-0.1.4.zip)**

This candidate follows the November 25 WordPress.org review by using the reviewer-suggested Idiego name. The requested permalink is `idiego-onix-book-feed-updates-for-woocommerce`. Version 0.1.4 is prepared, but has not been uploaded and the directory has not allocated the new slug. The [submitted 0.1.3 ZIP](downloads/shelfrelay-for-woocommerce-0.1.3.zip) and [original 0.1.2 ZIP](downloads/shelfrelay-for-woocommerce-0.1.2.zip) are retained unchanged.

- [Plugin source and license](idiego-onix-book-feed-updates-for-woocommerce/)
- [Version, checksums and qualification](release-0.1.4.json)
- [Preview-first walkthrough](https://rapidapi.com/IsraelDiego/api/shelfrelay-onix/tutorials/import-onix-into-woocommerce%3A-a-preview-first-walkthrough)
- [API plans and complete contract](https://rapidapi.com/IsraelDiego/api/shelfrelay-onix)
- [Guide hub](https://flamingo-api-guides.flatemu1.chatgpt.site/onix-to-woocommerce/)
- [55-second recorded example and workflow diagram](https://www.youtube.com/watch?v=FAHl9yr5u_o)

The versioned ZIP is 43,595 bytes. Its SHA-256 is:

```text
ce8c213096b74f48240f07c176af39bcd9802cca1660af71b4a2a0650d040e5a
```

## Install and preview on staging

Use WordPress 6.6 or newer with WooCommerce active, PHP 8.1 or newer, XMLReader, DOM, OpenSSL and normal WordPress image/file support. Heavy batches need sufficient PHP memory; consult the included plugin readme before using large descriptions or feeds. Keep a store backup before applying imports.

1. Deactivate any pre-directory ShelfRelay for WooCommerce package first; do not activate both names at once. The internal settings and source-history keys are retained. Download the versioned connector ZIP above. In your staging store, open **Plugins → Add New → Upload Plugin**, select that ZIP, install and activate it.
2. Open **WooCommerce → Idiego ONIX**. The official gateway `https://shelfrelay-onix.p.rapidapi.com` is preset. Enter your subscribed RapidAPI application key privately.
3. For the [fictional one-book sample](https://shelfrelay.flamingoapis.synology.me:8443/sample.xml), use a staging store with market `US`, currency `USD`, and price type `01 · excluding tax`. If your store uses other conventions, keep them and use an authorized matching feed instead. The API does not convert currencies or calculate tax.
4. Leave automatic checks and **Publish new supported titles** off for the sample. Choose merchant-owned fields deliberately; preserve merchant ownership of stock status for existing products with numeric inventory unless you intend to change its management.
5. Read the [service privacy information](https://shelfrelay.flamingoapis.synology.me:8443/privacy) and [terms](https://shelfrelay.flamingoapis.synology.me:8443/terms), authorize the disclosed transfer if appropriate, and save the connection.
6. Upload the sample XML and choose **Preview file**. Inspect the receipt, proposed fields and diagnostics. This preview creates or updates no products. The unchanged sample should show *The Orchard Notebook (sample)*, ISBN `9781234567897`, USD 18.50 and availability `instock` under the sample policy.
7. Apply supported records only after checking existing ISBN matches and approving the preview. Inspect resulting products before enabling recurring checks. Availability does not imply a stock quantity.

## Supported scope and accounting

This release supports ONIX 3.0/3.1 reference or short tags, physical editions as separate ISBN/simple products, and one source authority. It excludes ONIX 2.1, grouped print/ebook editions, digital fulfilment, arbitrary custom mappings and multi-supplier reconciliation. It supplies no catalogue subscription or classification lookup.

Connector feeds are plain XML, up to 25 MiB and 5,000 retained ISBN records. API batches have separate record and byte limits. Inspect record-level diagnostics: an HTTP success can contain rejected records. Missing or unknown data does not become a zero value, and an omitted delta title is not deleted.

Previews, scheduled date refreshes and retries consume allowance. Marketplace Requests and backend record/upload caps have separate accounting periods; platform bandwidth fees may also apply. Review current plans before scheduling a large catalogue.

Supplier credentials stay on the WordPress host. Product XML, required previous source state and policy pass through RapidAPI and ShelfRelay. Keep application keys, supplier credentials and confidential catalogues out of public issues. See the included [plugin readme](idiego-onix-book-feed-updates-for-woocommerce/readme.txt) for retention, staging, scheduling and recovery details.

## Release and verification status

Version 0.1.4 changes the connector identity, package folder and entry point, translation domain and visible labels. The 0.1.3 security implementation, external service gateway, stored settings, source history and queue hooks are preserved. All five PHP files passed native syntax checks. The existing native HTTP multipart harness passed 25/25 cases against the renamed source on December 5, 2026. ZIP CRC, nine packaged files, metadata consistency and source-byte checks passed. See [verification details](verification/0.1.4/README.md) for the exact scope.

Version 0.1.3 introduced WordPress upload handling and was uploaded on November 24, 2026. On November 25 the reviewer offered either verifiable project-ownership evidence or a renamed connector. This candidate takes the rename route; it does not claim to have resolved the ownership question or received directory approval.

The full WooCommerce workflows and official Plugin Check results belong to the historical 0.1.2 release. They have not been rerun for this candidate. The focused 0.1.4 upload tests do not exercise storefront operation, migration from an older installation, or live RapidAPI processing.

Israel Diego publishes this connector. ShelfRelay remains the external normalization service used through RapidAPI. This repository's introductory documentation was prepared with AI assistance.
