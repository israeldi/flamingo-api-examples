# Idiego ONIX 0.1.4 rename verification

Prepared on December 5, 2026 from submitted ShelfRelay 0.1.3 source at commit
`530123c2a7a2c3dc1ed0a4f80a909d9bb3a8b16c`.

## Purpose and review status

The November 25 WordPress.org review offered a name/slug change as an alternative
to project-ownership evidence. This candidate uses **Idiego ONIX Book Feed Updates
for WooCommerce** and requests the permalink
`idiego-onix-book-feed-updates-for-woocommerce`.

The candidate is prepared for upload to the existing submission. It has not been
uploaded, the directory has not allocated the requested slug, and it is not
approved. The service dependency remains ShelfRelay through RapidAPI; its URLs,
required subscription and data/privacy disclosures remain in the plugin.

## Changes and preservation

- Updated plugin/readme display name, 0.1.4 version, package folder, main PHP
  filename, translation domain, admin menu/header, privacy-section title and cron
  display label.
- Retained database/settings identifiers, source-state keys, hooks, classes,
  internal admin route, API gateway, authorization checks and credential handling.
- Retained the 0.1.3 upload security implementation. The source comparison permits
  only the stated identity/version strings; reversing those substitutions restores
  the original PHP bytes exactly.
- Six files are byte-identical to the submitted package: license, both assets,
  API class, feed class and store class. The original 0.1.3 ZIP is unchanged.

The renamed plugin has a different WordPress entry-point path. Users of a
pre-directory package must deactivate the old package before activating this one.
The installation instructions state that both packages must not be active at
once. Full live-store migration has not been exercised.

## Results

- **5/5 PHP files passed syntax checks** using the preserved PHP 8.4.28 runtime.
- **25/25 existing native HTTP multipart cases passed** against the renamed source
  and unmodified WordPress 7.1.5 upload/hook/MIME functions.
- Name, version, contributor, requested slug, entry point and translation domains
  agree. No old translation domain or old main filename remains in the package.
- ZIP CRC passed. All nine archive entries match the verified source bytes.
- The upload report's PHP source hashes match the packaged files.

Evidence: [package checks](package-checks.json), [PHP syntax checks](php-lint.json),
[native upload report](upload-results.json), and [release record](../../release-0.1.4.json).

## Reproduction and limits

Reuse the four unchanged `.py`/`.php` files in `../0.1.3/` in a temporary directory
so the historical report is not overwritten. Run `run_native.py` with the PHP
runtime, the unmodified WordPress 7.1.5 source and the new plugin directory:

```sh
python3 run_native.py \
  --php /path/to/php \
  --wordpress /path/to/wordpress \
  --plugin /path/to/idiego-onix-book-feed-updates-for-woocommerce
```

The harness uses genuine loopback HTTP uploads and native WordPress upload
functions. It stubs authentication/database boundaries and invokes the upload
helper through reflection. It does not test complete WordPress/WooCommerce
activation or storefront workflows, migration, live API processing, official
Plugin Check, directory acceptance or sales. Those broader checks were not
repeated for a change confined to identity, metadata and displayed strings.
