# ShelfRelay 0.1.5 SQL regression evidence

Date: 2026-12-14. This folder records isolated local verification of the SQL identifier fix. It is not a WordPress.org approval or a production-store validation.

## Result

The original 0.1.5 candidate in `results/tested-candidate-files.json` passed 15 of 15 checks with `WP_DEBUG=true`. The submitted 0.1.3 baseline reproduced the original `wpdb::prepare()` notice in the three-active-job queue-cap path; the corrected 0.1.5 candidate preserved the same queue-busy exception without that notice. Both baseline checks passed. A subsequent one-line readme metadata correction is qualified separately below; the historical run hashes and results remain unchanged.

The candidate main-class SHA-256 is `0edc9bb659f9fe4d74755ac841e343499d9f12b6264e8d2496f37d714f95163d`. The baseline comes from repository commit `530123c2a7a2c3dc1ed0a4f80a909d9bb3a8b16c`, under `integrations/woocommerce/shelfrelay-for-woocommerce`; its main-class SHA-256 is `5e6b455408d5f80f8bfe1c0cc3761d49a67375d7a622a08e7ebe95434e218952`.

## Metadata-only upload correction

The initial 0.1.5 upload was rejected with `outdated_tested_upto_header` because its readme still said `Tested up to: 7.1` while WordPress.org required 7.2. The actual runtime above already used WordPress 7.2, so the candidate readme was corrected to `Tested up to: 7.2`.

An independent byte comparison confirmed that this is the sole change from the runtime-tested files. All eight other files, including all five PHP files, remain byte-identical. The readme retains the same 12,598-byte length; its SHA-256 changed from `ce377aa6663f1ea5e45959b8756bee358c49cd2f4bc6ce710f7230c84389a894` to `789f6802a46fdab83e41821f926862f75793f4b372328962a1441cbad2ce4697`.

- `results/tested-candidate-files.json` preserves the original files actually exercised by the recorded runtime and static checks.
- `results/upload-candidate-files.json` records the corrected candidate's current files.
- `results/final-package-metadata-qualification.json` records the exact change and unchanged-file comparison.

The runtime tests were not repeated for this metadata-only edit. The PHP code and SQL behavior covered by those tests are unchanged. The earlier static checker's remote version requests were blocked, so its result did not validate this header against current WordPress.org requirements. The rebuilt ZIP is 42,933 bytes with SHA-256 `b49b68de858aa111b647e638387079877f04f3aacf2537581a40e7340a23afd1`; this was independently read back. Acceptance of the revised ZIP must be recorded from the actual native upload response; this evidence does not claim it.

## Actual environment

| Component | Observed version or setting |
| --- | --- |
| WordPress Playground CLI | 3.1.68 |
| Node.js | 24.24.0 |
| WordPress | 7.2 |
| PHP | 8.4.28 through WebAssembly |
| WooCommerce | 11.3.2, real plugin active |
| Database | SQLite, `WP_SQLite_DB` |
| Plugin Check | 2.2.0; 31 static checks completed, 0 errors, 4 warnings |
| Debugging | `WP_DEBUG=true`, `WP_DEBUG_LOG=true`, `WP_DEBUG_DISPLAY=false` |

The `wpdb_reported_version` value in the JSON is the SQLite adapter's MySQL compatibility string. It is not evidence of a MySQL server. No native MySQL/MariaDB or native PHP execution is claimed.

## Covered behavior

The fixture executes the actual plugin and WordPress `wpdb` methods with fictional local records. Reflection invokes existing private methods; SQL is not mocked.

- First activation creates all three custom schemas through `dbDelta`. Repeated activation leaves all three schemas and an existing job/item unchanged.
- Three active jobs retain the queue cap. The baseline emits exactly one `doing_it_wrong_run` notice for a query with no placeholder; the candidate emits none.
- A quoted, percent-containing job ID remains exact, and cancellation remains terminal.
- Scheduled processing detects active work and stops before HTTP.
- Rejected-item counts retain manual review; a clean automatic job advances to applying.
- With unchanged policy, only overdue absent retained records queue. Same-day and future records remain excluded. Existing ISBN, existing record key, and different-source exclusions hold. A second pass adds no duplicate history.
- With changed policy, absent retained records queue across dates while identity/source exclusions remain intact.
- State lookup and applying-status checks preserve checkpoint recovery for a fictional draft WooCommerce product. This tests local checkpoint recovery, not a live normalization API response.
- A cancelled batch leaves preview rows unchanged. Failed/rejected aggregates preserve the exception summary.
- Receipt counts and the second-page offset select the expected rows from 31 real database records.
- Cleanup removes expired queue rows, abbreviates completed receipts, and keeps retained source state.
- The worker enforces consent and releases its lock. No outgoing HTTP request was attempted in either regression run.

During the candidate fixture, the captured PHP-error and `doing_it_wrong_run` arrays were empty. A separate WooCommerce early-translation-loading notice occurred during dependency activation before the ShelfRelay fixture started. This record does not claim that every dependency-bootstrap message was absent.

## Plugin Check findings and qualification

Plugin Check 2.2.0 completed all 31 non-experimental static checks through its unchanged PHP runner API: **0 errors and 4 warnings**. The full raw result is in `results/plugin-check-static.json`.

| File and line | Finding | Interpretation |
| --- | --- | --- |
| `includes/class-shelfrelay.php`, 47, 65, 80 | `WordPress.DB.PreparedSQL.InterpolatedNotPrepared` for `$charset` | Three activation queries preserve the WordPress-generated character-set/collation SQL clause. Their table identifiers use `%i`. |
| `includes/class-shelfrelay-store.php`, 140 | `WordPress.DB.SlowDBQuery.slow_db_query_meta_query` | Existing `meta_query` has a possible performance cost. This unchanged store file is outside the identifier fix. |

The charset warnings remain visible and unsuppressed. `wpdb::get_charset_collate()` returns a complete SQL clause, which the [official WordPress table-creation guide](https://developer.wordpress.org/plugins/creating-tables-with-plugins/) appends in the same way. A complete SQL clause is not a single `%i` identifier. This explains the retained construction; it does not substitute for the reviewer's judgment.

The network guard blocked the checker's four requests to WordPress.org for core-version and WooCommerce metadata. The static result therefore does not independently verify remote metadata availability or current directory status. No live service processing or customer data was used.

The standard WP-CLI command was also attempted with runtime initialization:

```text
wp plugin check shelfrelay-for-woocommerce --require=/wordpress/wp-content/plugins/plugin-check/cli.php --format=json
```

PHP_CodeSniffer, bundled with Plugin Check, tried to open `php://stdin` under the emulated CLI. It returned `false`; `fclose(false)` raised a `TypeError` in `vendor/squizlabs/php_codesniffer/src/Config.php:466`. This occurred before a complete checker result. No checker/vendor source was modified and no finding was suppressed.

A second route invoked the unchanged Plugin Check `CLI_Runner` PHP API after WordPress loaded, without an emulated CLI input stream. That runner selects static checks in this initialization mode. The first API attempt reached PHPCS but its finding renderer needed `wp_get_plugin_file_editable_extensions()`; adding the standard `wp-admin/includes/admin.php` load to the test fixture resolved that setup omission. The subsequent run completed with the four findings above. No plugin or checker source was changed to obtain this result.

Plugin Check's runtime suite remains incomplete under the CLI input-stream limitation. Actual SQL/runtime coverage comes from the separate `fixtures/run.php` tests. No full Plugin Check runtime pass or WordPress.org approval is claimed. `results/plugin-check-cli-limitation.json` records the bounded CLI failure and the successful static alternative.

## Reproduce the decisive regression checks

Use a disposable directory. The fixtures create and change fictional products, options, and plugin-owned queue tables. They belong in an isolated test installation.

1. Install the pinned CLI with `npm install --prefix ./runtime --no-audit --no-fund --ignore-scripts @wp-playground/cli@3.1.68`.
2. Prepare two separate fresh `baseline-content` and `candidate-content` directories. In each, place the official WooCommerce 11.3.2 and Plugin Check 2.2.0 packages under `plugins/`. Put the submitted 0.1.3 plugin in `baseline-content/plugins/shelfrelay-for-woocommerce/` and the hash-verified 0.1.5 plugin in `candidate-content/plugins/shelfrelay-for-woocommerce/`.
3. Copy `wp-content/mu-plugins/shelfrelay-qa-network.php` into each content directory's `mu-plugins/` directory. This blocks WordPress HTTP requests and mail. No service credentials or customer data are needed.
4. Run each blueprint using the corresponding fresh content directory. From the evidence directory, after setting `qa_root` to that directory's absolute path:

```bash
qa_root="$PWD"
node "$qa_root/runtime/node_modules/@wp-playground/cli/wp-playground.js" run-blueprint \
  --wp=7.2 --php=8.4 \
  --mount-before-install="$qa_root/baseline-content:/wordpress/wp-content" \
  --mount="$qa_root/fixtures:/wordpress/qa" \
  --mount="$qa_root/results:/qa-output" \
  --blueprint="$qa_root/baseline-blueprint.json" --verbosity=normal
node "$qa_root/runtime/node_modules/@wp-playground/cli/wp-playground.js" run-blueprint \
  --wp=7.2 --php=8.4 \
  --mount-before-install="$qa_root/candidate-content:/wordpress/wp-content" \
  --mount="$qa_root/fixtures:/wordpress/qa" \
  --mount="$qa_root/results:/qa-output" \
  --blueprint="$qa_root/candidate-blueprint.json" --verbosity=normal
```

These commands overwrite the corresponding JSON results. Use fresh content directories for a repeat run so retained fixture rows do not collide.

`fixtures/plugin-check.php` and `plugin-check-blueprint.json` preserve the completed static PHP API route. To repeat it, prepare a separate fresh `pcp-content` with the same plugins and network guard, then use the same mount pattern with `plugin-check-blueprint.json`. It writes `results/plugin-check-static.json`. The fixture does not suppress checker findings or enable AI analysis.

## Primary implementation references

- [WordPress `wpdb::prepare()` reference](https://developer.wordpress.org/reference/classes/wpdb/prepare/) documents `%i` identifier placeholders, supported since WordPress 6.2. The plugin requires WordPress 6.6 or later.
- [Plugin Check official plugin page](https://wordpress.org/plugins/plugin-check/) documents the CLI runtime `--require` option.
- [Official WordPress Playground CLI documentation](https://developer.wordpress.org/playground/developers/local-development/wp-playground-cli/) describes version selection, mounts, and the SQLite development environment.

This folder intentionally excludes installed dependencies, database files, credentials, and the distributed plugin ZIP. `evidence-files.json` records hashes of the retained fixture/evidence files.
