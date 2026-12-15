# ShelfRelay for WooCommerce

Preview supported ONIX book-feed updates before applying them to a WooCommerce catalogue. The connector is free and licensed under GPLv2 or later. Processing requires a separate subscribed RapidAPI application key; review the current plans before an initial compatibility check.

Start with the [free one-book stock preview challenge](https://israeldi.github.io/shelfrelay-stock-preview-challenge/). Choose who owns stock status and see how each setting affects a fictional WooCommerce product. The exercise runs entirely in your browser.

Follow [ShelfRelay connector updates](https://github.com/israeldi/flamingo-api-examples/commits/main/integrations/woocommerce.atom) in an Atom reader for changes to this connector and staging guide.

**[Download the installable review candidate — 0.1.5](https://raw.githubusercontent.com/israeldi/flamingo-api-examples/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/downloads/shelfrelay-for-woocommerce-0.1.5.zip)**

**Submitted review candidate — start on staging.** WordPress.org accepted version 0.1.5 as an update to the existing submission on December 14, 2026, and the reviewer was notified. **Manual approval and directory publication remain pending.** [PR #4](https://github.com/israeldi/flamingo-api-examples/pull/4) records the correction. The ZIP, source, plugin readme and qualification links below point to the same frozen candidate commit. The [previous 0.1.3 ZIP](https://raw.githubusercontent.com/israeldi/flamingo-api-examples/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/downloads/shelfrelay-for-woocommerce-0.1.3.zip) is retained unchanged.

- [Matching 0.1.5 plugin source and license](https://github.com/israeldi/flamingo-api-examples/tree/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/shelfrelay-for-woocommerce/)
- [Version, checksums and qualification](https://github.com/israeldi/flamingo-api-examples/blob/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/release-0.1.5.json)
- [Actual test results and limits](https://github.com/israeldi/flamingo-api-examples/tree/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/verification/0.1.5/)
- [Preview-first walkthrough](https://rapidapi.com/IsraelDiego/api/shelfrelay-onix/tutorials/import-onix-into-woocommerce%3A-a-preview-first-walkthrough)
- [API plans and complete contract](https://rapidapi.com/IsraelDiego/api/shelfrelay-onix)
- [Guide hub](https://flamingo-api-guides.flatemu1.chatgpt.site/onix-to-woocommerce/)
- [55-second recorded example and workflow diagram](https://www.youtube.com/watch?v=FAHl9yr5u_o)

## Try the workflow with a fictional book

- [Check the ONIX price, market, and availability before applying an import](https://israeldi.github.io/shelfrelay-onix/).
- [See how to keep merchant-managed WooCommerce stock counts](https://israeldi.github.io/shelfrelay-woocommerce-stock/).
- [Watch the one-book ShelfRelay preview and follow its checkpoints](https://israeldi.github.io/products/shelfrelay-onix-demo/).

The versioned ZIP is 42,933 bytes. Its SHA-256 is:

```text
b49b68de858aa111b647e638387079877f04f3aacf2537581a40e7340a23afd1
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

Supplier credentials stay on the WordPress host. Product XML, required previous source state and policy pass through RapidAPI and ShelfRelay. Keep application keys, supplier credentials and confidential catalogues out of public issues. See the included [matching 0.1.5 plugin readme](https://github.com/israeldi/flamingo-api-examples/blob/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/shelfrelay-for-woocommerce/readme.txt) for retention, staging, scheduling and recovery details.

## Release and verification status

Version 0.1.5 prepares dynamic table identifiers in 27 SELECT queries and three activation statements, binds the retained-history policy/date conditions, and corrects the queue-cap `prepare()` call. It preserves the earlier WordPress upload-handling correction, private staging, product name, slug and service behavior.

The corrected PHP code passed **15 of 15 activation and SQL workflow checks**, using WordPress 7.2, PHP 8.4.28, WooCommerce 11.3.2 and `WP_DEBUG=true` in a clean Playground/SQLite installation. Two baseline checks passed; the queue-limit case reproduced the original prepare notice while confirming the same queue-busy outcome. The [complete evidence](https://github.com/israeldi/flamingo-api-examples/tree/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/verification/0.1.5/) includes the exact tested and uploaded file hashes.

Plugin Check 2.2.0 completed **31 static checks with 0 errors and 4 unsuppressed warnings**. Three warnings concern the WordPress-generated charset/collation clause used during table creation; the fourth concerns an unchanged product-metadata query's possible performance cost. The checker’s WordPress.org metadata requests were blocked by the test guard, and its CLI runtime suite was incomplete under the emulated CLI. Native MySQL and live external-service processing were not qualified.

The first upload check rejected the old `Tested up to: 7.1` header. Only that readme line changed to **7.2**, the version actually tested, before the accepted upload. All five PHP files, both assets and the license remained byte-identical. The runtime and static results therefore describe that same code; the [metadata qualification](https://github.com/israeldi/flamingo-api-examples/blob/38e644f1a467f183fd1b4d2990b2b3e854ff39ff/integrations/woocommerce/verification/0.1.5/results/final-package-metadata-qualification.json) records the subsequent readme change.

Earlier full-workflow results belong to version 0.1.2. That source release passed 50 local WooCommerce web workflow checks, 16 private-staging checks, 31 connector contract checks and the official WordPress Plugin Check. Those historical suites are separate from the focused 0.1.5 checks above.

This is direct GitHub distribution. WordPress.org received 0.1.2 on October 31 and the upload-handling correction 0.1.3 on November 24, 2026. The December 8 SQL review led to this 0.1.5 package, which was accepted for review on December 14; a response was sent in the original reviewer conversation. The earlier [dated maintainer statement](wordpressorg-verification.md) remains available. **Manual approval and directory publication remain pending.** Installing this connector does not change the hosted API runtime.

Israel Diego publishes the connector and processing service. This repository's introductory documentation was prepared with AI assistance.

