# LocaleReceipt demonstration

LocaleReceipt turns a source-language JSON update into a translation handoff. Compare the previous source, current source and selected current translations, then receive exact old/new/target wording, review reasons and input hashes. It runs locally through a capable agent, without an API key, application repository, npm setup or seller backend.

This directory contains original fictional inputs and actual generated reports. The paid Agensi skill supplies its instructions and helper through Agensi; reusable skill source is not included here.

Follow the [LocaleReceipt JSON review guide](https://israeldi.github.io/localereceipt/) to see how four keys can produce findings for changed, missing, and retired translation entries.

For the fictional greeting in these files, run a free, separate [named-placeholder check](https://gist.github.com/israeldi/c1c655ffe4efd068a6e169f347ab5f21) to see what happens when a translation drops, renames, or repeats `{name}`. The example checks simple named placeholders and complements LocaleReceipt’s source and translation review.

[Subscribe to LocaleReceipt example updates (Atom)](https://github.com/israeldi/flamingo-api-examples/commits/main/localereceipt.atom) in a feed reader.

## Check the target file before a fallback obscures a missing key

A fallback locale can supply text on screen while the requested language still lacks a key. Check the target bundle directly during release review. In the fictional example, the [current English source](proof-current.json) adds `retry` and the [French bundle](proof-fr.json) lacks it. Save both files in the same directory and run this check with `jq`.

```sh
jq 'has("retry")' proof-current.json proof-fr.json
```

The two lines should read `true` then `false`. The [recorded LocaleReceipt](receipt.json) marks `/retry` as a missing translation. Review the French copy before release and test your application’s configured fallback separately. [i18next fallback documentation](https://www.i18next.com/principles/fallback)

## Find the exact key when two JSON paths look alike

[Try the exact JSON paths example](examples/exact-json-paths/README.md). Use its fictional inputs and offline receipt to see which checkout label changed, and find the right target values when two keys contain a slash or a tilde.

[Get LocaleReceipt on Agensi](https://www.agensi.io/skills/localereceipt-translation-update-handoff) to prepare a handoff for your own source and translation files. Check the listing for current price and supported inputs.

## Video walkthrough

[Watch the 55-second caption-led walkthrough](https://www.youtube.com/shorts/QdhIFlu61LE) of the four fictional rows below. It visualizes the recorded LocaleReceipt 0.1.0 standalone helper output (verification dated 2026-11-02 UTC), not a buyer session or a new run. Created by Israel Diego with AI assistance.

## Complete original demonstration

[Download the fictional example ZIP](https://raw.githubusercontent.com/israeldi/flamingo-api-examples/main/localereceipt/downloads/localereceipt-demo.zip). Extract it and open `review.html` in your browser to try the search and filters. The ZIP includes all three original inputs, the recorded HTML and JSON results, the verification record and a member checksum file. Run `shasum -a 256 -c SHA256SUMS.txt` in the extracted folder to verify the files.

Inputs: [previous source](proof-previous.json), [current source](proof-current.json), [French translation](proof-fr.json).

Outputs: [complete receipt](receipt.json), [complete offline HTML report](review.html), [verification record](verification.json) and [checksums](checksums.json). The ZIP and the individual files contain the same recorded artifacts. The product listing also shows screenshots and the complete receipt.

| Key | Previous source | Current source | Current translation | Review reason |
| --- | --- | --- | --- | --- |
| `/checkout` | Pay now | Start free trial | Payer maintenant | Source wording changed |
| `/greeting` | Hello {name} | Welcome {name} | Bonjour {name} | Source wording changed |
| `/legacy` | Legacy | No entry | Ancien | Source key removed; target retained |
| `/retry` | No entry | Try again | No entry | Source key added; translation missing |

The unchanged `/unchanged` entry is counted, not repeated in the review table. It is not certified as a correct translation. These reports were produced by an actual standalone helper run and independently reproduced from unchanged temporary source. Browser checks covered filters, search, multiple selected translations, a narrow viewport and a no-change control. This is not an Agensi buyer-session record, customer testimonial or paid sale.

## Meaning and limits

A changed source is a review candidate even if its translation is already updated. No translations are rewritten or deleted. All string contents are opaque, including ICU, i18next, printf and markup. Template syntax, placeholders, runtime compatibility, translation quality and release approval are not assessed.

The helper supports Python 3.10+ on POSIX/macOS/Linux; Windows is unsupported. It accepts nested JSON objects with string leaves, rejects duplicate keys and unsupported structures, preserves the originals and requires a new output directory. JSON Pointer paths preserve exact key identity, including literal dots, slashes and tildes. Empty and whitespace-only targets are flagged as blank while retaining their exact values.

Input files are bounded at 1 MiB each, 10,000 string leaves, 20,000 nodes, 32 JSON-node depth levels and 32,768 characters per string. Up to 8 selected translation files and 50,000 review rows are supported, with 32 MiB combined output. Only selected files are covered. Local helper execution makes no network request; the agent provider has its own data handling.
