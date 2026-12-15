# File and workflow skills on Agensi

Start with the job you want to automate. The examples in this repository use fictional materials and show the files you can expect your agent to return. The Agensi listing gives you the current price, supported inputs and purchase terms.

| If you need to | Choose | See an example |
| --- | --- | --- |
| Check chart numbers before sharing a PowerPoint deck | [ChartReceipt](https://www.agensi.io/skills/chartreceipt-powerpoint-chart-data-checker) | [Compare the stored chart value and its workbook cell](chartreceipt/) |
| Check that a particular ebook delivery matches its ONIX record | [EditionReceipt](https://www.agensi.io/skills/editionreceipt-compare-onix-with-the-delivery-epub) | [Compare a fictional ONIX feed and delivery EPUB](editionreceipt/) |
| Hand off translation updates after a JSON source file changes | [LocaleReceipt](https://www.agensi.io/skills/localereceipt-translation-update-handoff) | [See source changes, missing keys and current translations](localereceipt/) |
| Give support readers an interactive guide that follows your approved procedure | [GuideBranch](https://www.agensi.io/skills/guidebranch-support-sops-to-interactive-guides) | [Try the free interactive example](https://guidebranch-demo.idiego612.chatgpt.site) · [Compare a fictional support SOP with its interactive guide](guidebranch/) |
| Prepare a review packet for a customer quote with source references | [QuoteRound](https://www.agensi.io/skills/quoteround-source-backed-customer-quote-reviews) | [Review a fictional interview](https://israeldi.github.io/quoteround/#review-a-fictional-interview). See the listing for supported inputs. |
| Prepare instructions for kit assembly and packing | [KitGather](https://www.agensi.io/skills/kitgather-kit-assembly-packing-handoff) | [Avoid double-counting exported kit components](#avoid-counting-exported-kit-components-twice) · [Work a fictional packing batch](https://israeldi.github.io/kitgather/#work-an-original-fictional-batch) |
| Prepare a native PowerShell counterpart to a Bash installer | [InstallTwin](https://www.agensi.io/skills/installtwin-bash-installers-to-native-powershell) | See the listing for supported inputs. |

## Avoid counting exported kit components twice

Some order exports show a sold kit and its linked component rows. For KitGather, prepare a snapshot that contains each actual unfulfilled sold line once. Keep the original export and its row IDs to check how the lines were mapped.

In fictional order `WEB:401`, two `DESK-KIT` units were sold. Each needs one notebook and two black pens. The export also shows a notebook sold separately.

| Export row and remaining quantity | Include in the sold-line snapshot? |
| --- | --- |
| Line 10 · `DESK-KIT` × 2 | Yes. KitGather expands the kit using the declared recipe. |
| Line 11 · `NOTEBOOK` × 2, linked to line 10 | Exclude it from the sold-line snapshot. It is component detail for the same kits. |
| Line 12 · `PEN-BLACK` × 4, linked to line 10 | Exclude it from the sold-line snapshot for the same reason. |
| Line 13 · `NOTEBOOK` × 1, a separate sold line | Yes. Include the loose notebook on its own line. |

Gather **three notebooks and four black pens**. Treating the linked component rows as extra sales would incorrectly produce five notebooks and eight pens. If the export lacks the link between kit and component rows, hold the order until a reliable source identifies which rows belong to the kit. Keep a trace of that decision with the batch.

[Work the full fictional batch with prepacked kits and a held order](https://israeldi.github.io/kitgather/#work-an-original-fictional-batch)

## Prepare a Windows release and its support guide

Start with the [free local preflight and fictional demo](release-handoff/). Check the Bash installer fingerprint, the Windows ZIP digest when available, and the packaged executable’s architecture before writing the install procedure.

Use [InstallTwin](https://www.agensi.io/skills/installtwin-bash-installers-to-native-powershell) with your Bash installer and Windows release facts to prepare a PowerShell counterpart and tests for review. After validating the install procedure, use [GuideBranch](https://www.agensi.io/skills/guidebranch-support-sops-to-interactive-guides) with the approved support steps. The [fictional GuideBranch example](guidebranch/) shows the interactive result.

[Get InstallTwin and GuideBranch together on Agensi](https://www.agensi.io/bundles/cross-platform-release-handoff). See the bundle page for the current price and purchase terms.

## Run your first job

1. Read the listing and check that it supports your input. Preview the included report when an example is available.
2. Connect your preferred agent to Agensi and complete the chosen purchase through Agensi.
3. Ask the agent to use the skill on a selected file in your workspace. Check the listing for the agent permissions and tools the skill needs.

For the full collection, including the free file-processing skills, open the [Israel Diego creator storefront](https://www.agensi.io/creators/israel-diego).
