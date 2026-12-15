# Find the exact translation key when JSON paths look alike

A checkout button changed from “Pay now” to “Start free trial.” This fictional bundle also has a top-level key named `checkout.button` for a separate card payment label. The recorded LocaleReceipt handoff keeps the two entries distinct and points the reviewer to the old French wording for the checkout button.

1. Open [the recorded JSON receipt](receipt.json) and find `Payer maintenant`. The row points to `/checkout/button`, the nested button. The top-level `checkout.button` still says `Pay by card` in the [current English export](current.json).
2. Download [the interactive HTML receipt](https://raw.githubusercontent.com/israeldi/flamingo-api-examples/main/localereceipt/examples/exact-json-paths/review.html) and open it locally. Search for `/labels/a~0b` to find the empty French string. Search for `/labels/a~1b` to find the French value `Reçu` beside the new source text `VAT receipt`.
3. Open the [French export](fr.json) and find each exact key. In a JSON Pointer, `~0` stands for a literal tilde and `~1` for a literal slash inside a key. The slash between `labels` and the escaped key represents a level of nesting.

| Pointer in the receipt | Key in the bundle | French review |
| --- | --- | --- |
| `/checkout/button` | `button` inside `checkout` | `Payer maintenant` remains after the source changed |
| `/labels/a~0b` | `a~b` inside `labels` | The French value is empty |
| `/labels/a~1b` | `a/b` inside `labels` | `Reçu` is present and the source changed to `VAT receipt` |

Both reports came from a creator-local run of LocaleReceipt 0.1.0 on [the previous source](previous.json), [the current source](current.json), and [the French export](fr.json). The reports and inputs are available offline once downloaded. The [LocaleReceipt skill on Agensi](https://www.agensi.io/skills/localereceipt-translation-update-handoff) generates this handoff for your own supported translation bundles.
