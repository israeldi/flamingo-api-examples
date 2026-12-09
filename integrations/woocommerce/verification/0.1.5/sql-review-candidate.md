# ShelfRelay 0.1.5 — SQL review candidate, December 9, 2026

**Source-only review candidate. NOT submitted, NOT packaged, NOT approved, NOT qualified for production.** Based on the exact 0.1.3 submitted review source 530123c2a7a2c3dc1ed0a4f80a909d9bb3a8b16c, retaining the existing name, text domain and slug. Version 0.1.5 avoids collision with the separate 0.1.4 rename alternative.

The December 8 reviewer asked for table names to be bound in wpdb::prepare. WordPress 6.2+ supports %i, and the existing minimum is 6.6. We reviewed all PHP files in the pinned package; runtime raw SQL is concentrated in class-shelfrelay.php. The candidate converts 27 SELECT statements and three dbDelta CREATE TABLE statements to identifier placeholders. It removes the interpolated date-condition fragment, binds the policy-change flag and date in the retained-source query, and preserves all other predicates, join structure, limits, ordering and schema bodies. WordPress-generated charset/collation is retained. Existing wpdb insert/update/delete operations and other classes remain unchanged.

## Actual limited checks
- All 27 changed SELECT statements passed static placeholder count and identifier-argument order checks; no raw runtime table-name interpolation remains in those SELECTs. Three CREATE TABLE bodies are byte-for-byte unchanged.
- A local synthetic SQLite fixture passed 66 logic checks of the changed retained-source condition and the distinct new-ISBN count, including both policy-change states, multiple source/job/date choices, duplicate ISBNs, empty ISBN, excluded rows matched by ISBN or record key, and expected retained sets. This is SQL logic evidence only, not MySQL/MariaDB/WordPress behavior or full plugin QA.
- Full plugin PHP lint, official Plugin Check, clean WordPress/WooCommerce installation with WP_DEBUG enabled, activation/migration, authenticated admin workflows, database integration, upload and API regression checks have NOT been completed for this candidate. Build the exact ZIP only after those gates, verify its source/hash, upload through the original portal once, and then reply in the existing review thread. Do not claim any native test or submission from this branch.

Official references: https://developer.wordpress.org/reference/classes/wpdb/prepare/ and https://developer.wordpress.org/reference/functions/dbdelta/.

No main branch, prior 0.1.3 submitted ZIP or 0.1.4 alternative is changed by this isolated review branch.
