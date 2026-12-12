# ShelfRelay for WooCommerce

Preview supported ONIX book-feed updates before applying them to a WooCommerce catalogue. The connector is free and licensed under GPLv2 or later. Processing requires a separate subscribed RapidAPI application key; review the current plans before an initial compatibility check.

**[Download the installable review candidate — 0.1.3](https://raw.githubusercontent.com/israeldi/flamingo-api-examples/530123c2a7a2c3dc1ed0a4f80a909d9bb3a8b16c/integrations/woocommerce/downloads/shelfrelay-for-woocommerce-0.1.3.zip)**

**Submitted review candidate — start on staging.** Version 0.1.3 was uploaded to the existing WordPress.org submission on November 24, 2026. Project/account verification and directory approval remain pending. [PR #1](https://github.com/israeldi/flamingo-api-examples/pull/1) remains a draft and is unmerged. The ZIP, source and qualification links below all point to the same frozen candidate commit. The [previous 0.1.2 ZIP](https://raw.githubusercontent.com/israeldi/flamingo-api-examples/530123c2a7a2c3dc1ed0a4f80a909d9bb3a8b16c/integrations/woocommerce/downloads/shelfrelay-for-woocommerce-0.1.2.zip) is retained unchanged.

- [Matching 0.1.3 plugin source and license](https://github.com/israeldi/flamingo-api-examples/tree/530123c2a7a2c3dc1ed0a4f80a909d9bb3a8b16c/integrations/woocommerce/shelfrelay-for-woocommerce/)
- [Version, checksums and qualification](https://github.com/israeldi/flamingo-api-examples/blob/530123c2a7a2c3dc1ed0a4f80a909d9bb3a8b16c/integrations/woocommerce/release-0.1.3.json)
- [Preview-first walkthrough](https://rapidapi.com/IsraelDiego/api/shelfrelay-onix/tutorials/import-onix-into-woocommerce%3A-a-preview-first-walkthrough)
- [API plans and complete contract](https://rapidapi.com/IsraelDiego/api/shelfrelay-onix)
- [Guide hub](https://flamingo-api-guides.flatemu1.chatgpt.site/onix-to-woocommerce/)
- [55-second recorded example and workflow diagram](https://www.youtube.com/watch?v=FAHl9yr5u_o)

## Try the workflow with a fictional book

- [Check the ONIX price, market, and availability before applying an import](https://israeldi.github.io/shelfrelay-onix/).
- [See how to keep merchant-managed WooCommerce stock counts](https://israeldi.github.io/shelfrelay-woocommerce-stock/).
- [Watch the one-book ShelfRelay preview and follow its checkpoints](https://israeldi.github.io/products/shelfrelay-onix-demo/).

The versioned ZIP is 42,841 bytes. Its SHA-256 is:

```text
acab8fd59c403422054b8f8787ca4a84573ed320c7ddebf3bc79d57019dd029a
```

## Install and preview on staging

Use WordPress 6.6 or newer with WooCommerce active, PHP 8.1 or newer, XMLReader, DOM, OpenSSL and normal WordPress image/file support. Heavy batches need sufficient PHP memory; consult the included plugin readme before using large descriptions or feeds. Keep a store backup before applying imports.

1. Download the versioned connector ZIP above. In your staging store, open **Plugins → Add New → Upload Plugin**, select that ZIP, install and activate it.
2. Open **WooCommerce → ShelfRelay**. The official gateway `https://shelfrelay-onix.p.rapidapi.com` is preset. Enter your subscribed RapidAPI application key privately.
3. For the [fictional one-book sample](https://shelfrelay.flamingoapis.synology.me:8443/sample.xml), use a staging store with market `US`, currency `USD`, and price type `01 · excluding tax`. If your store uses other conventions, keep them and use an authorized matching feed instead. The API does not convert currencies or calculate tax.
4. Leave automatic checks and **Publish new supported titles** off for the sample. Choose merchant-owned fields deliberately; preserve merchant ownership of stock status for existing products with numeric inventory unless you intend to change its management.
5. Read the [service privacy information](https://shelfrelay.flamingoapis.synology.me:8443/privacy) and [terms](https://shelfrelay.flamingoapis.synology.me:8443/terms), authorize the disclosed transfer if appropriate, and save the connection.
6. Upload the sample XML and choose **Preview file**. Inspect the receipt, proposed fields and diagnostics. This preview creates or updates no products. The unchanged sample should show *The Orchard Notebook (sample)*, ISBN `9781234567897`, USD 18.50 and availability `instock` under the sample policy.
7. Apply supported records only after checking existing ISBN matches and approving the preview. Inspect resulting products before enabling recurring checks. Availability does not imply a stock quantity.

## Supported scope and accounting

This release supports ONIX 3.0/3.1 reference or short tags, physical editions as separate ISBN/simple products, and one source authority. It excludes ONIX 2.1, grouped print/ebook editions, digital fulfilment, arbitrary custom mappings and multi-supplier reconciliation. It supplies no catalogue subscription or classification lookup.

**Checking an ebook delivery instead?** ShelfRelay does not import or fulfil ebooks. For a separate pre-distribution metadata check, [inspect the free EditionReceipt example](https://editionreceipt-demo.idiego612.chatgpt.site/) showing a recorded comparison of an ONIX ebook record with its delivery EPUB. To run the check on your own files, [EditionReceipt is a separate $15 one-time Agensi skill](https://www.agensi.io/skills/editionreceipt-compare-onix-with-the-delivery-epub) for a file-capable, Agensi-connected agent with permitted Python 3.10+ execution. It compares supported metadata, preserves both originals and returns HTML/JSON reports; it does not create WooCommerce products, validate the full EPUB or certify retailer acceptance. Check the listing for current price and terms.

Connector feeds are plain XML, up to 25 MiB and 5,000 retained ISBN records. API batches have separate record and byte limits. Inspect record-level diagnostics: an HTTP success can contain rejected records. Missing or unknown data does not become a zero value, and an omitted delta title is not deleted.

Previews, scheduled date refreshes and retries consume allowance. Marketplace Requests and backend record/upload caps have separate accounting periods; platform bandwidth fees may also apply. Review current plans before scheduling a large catalogue.

Supplier credentials stay on the WordPress host. Product XML, required previous source state and policy pass through RapidAPI and ShelfRelay. Keep application keys, supplier credentials and confidential catalogues out of public issues. See the included [matching 0.1.3 plugin readme](https://github.com/israeldi/flamingo-api-examples/blob/530123c2a7a2c3dc1ed0a4f80a909d9bb3a8b16c/integrations/woocommerce/shelfrelay-for-woocommerce/readme.txt) for retention, staging, scheduling and recovery details.

## Release and verification status

Version 0.1.3 replaces the direct file-upload move with WordPress upload handling while preserving private staging outside both web roots. It also identifies Israel Diego as the author and idiego612 as the WordPress.org contributor. The product name and slug are unchanged. See the versioned release record for focused verification and its limits.

Historical qualification belongs to version 0.1.2: that source release passed 50 local WooCommerce web workflow checks, 16 private-staging checks, 31 connector contract checks and the official WordPress Plugin Check. Those results have not been rerun as a full suite for 0.1.3 and should not be read as new qualification of this candidate.

This is direct GitHub distribution. **WordPress.org received 0.1.2 on October 31, 2026. Its November 2 review requested WordPress upload handling and clarification of the author identity.** The corrected 0.1.3 ZIP was uploaded to that existing submission on November 24, 2026, and the author clarification/review reply was sent in the original thread. The November 25 response requested further project/account evidence; the [published maintainer statement](wordpressorg-verification.md) is available for review. Manual approval and directory publication remain pending. Installing this connector does not change the hosted API runtime.

Israel Diego publishes the connector and processing service. This repository's introductory documentation was prepared with AI assistance.

