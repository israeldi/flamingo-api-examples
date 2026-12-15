# GuideBranch: a support guide people can follow

This free worked example shows the output of **GuideBranch — Support SOPs to Interactive Guides**. TableNest and its support procedure are fictional. No customer files or paid builder source are included. This sample was built with GuideBranch 0.1.2.

[Try the free interactive example in your browser](https://guidebranch-demo.idiego612.chatgpt.site). Choose a path, change an earlier answer, and save your current path as Markdown or JSON. No signup or local server is required; JavaScript must be enabled.

Read the [GuideBranch walkthrough](https://israeldi.github.io/guidebranch/) for the nine answer paths in the TableNest example, including when to ask the support owner.

[Replay a corrected answer](https://israeldi.github.io/guidebranch/replay-a-corrected-answer/) and compare the original, corrected, and escalation JSON summaries.

[Subscribe to GuideBranch example updates (Atom)](https://github.com/israeldi/flamingo-api-examples/commits/main/guidebranch.atom) to follow changes to this example and its supporting files.

[Get GuideBranch on Agensi](https://www.agensi.io/skills/guidebranch-support-sops-to-interactive-guides) to build a guide from your own approved support procedure. Check the listing for current price, inputs and requirements.

![GuideBranch example on a desktop browser](desktop.jpg)

## Watch the 45-second walkthrough

[Watch on YouTube](https://www.youtube.com/shorts/xkY62DZufsA) · [Open the video](guidebranch-not-sure-45s.mp4) · [English captions and timed transcript](guidebranch-not-sure.en.srt)

This silent, caption-led walkthrough combines the original fictional TableNest screenshot with labeled explanatory diagrams. It illustrates **Not sure → Ask the support owner**, clearing later answers when an earlier answer changes, and saving the current answer path locally as Markdown or JSON.

Created with AI assistance from the published example. The video explains existing evidence; it does not establish a new builder run or browser test. The free example and separate paid builder remain linked below and above.

## Inspect the finished result

- [guide.html](guide.html): the complete interactive reader, including its styles and JavaScript.
- [SOP.md](SOP.md): the fictional instructions used for this example.
- [Mobile screenshot](mobile.jpg) and [file hashes and qualification scope](manifest.json).

GitHub's code view does not run HTML. Download `guide.html` and open it in an authorized HTML/browser preview. JavaScript is required. The recorded browser checks used HTTP localhost. With Python 3 available, you can serve a directory containing only this fictional example:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8000/guide.html` in your browser. Stop the temporary server when finished.

## Try these two paths

1. Choose **A file appeared**, then **Yes, it opens**, then **The headings match**. The guide reaches **Review the downloaded rows**. That next step does not certify the data or establish that an issue is resolved.
2. Start again and choose **Not sure**. The guide directs the reader to **Ask the support owner**, instead of guessing a remedy.

Use **Back** or edit an earlier answer in the trail. Later answers are cleared. The Markdown and JSON download buttons save the current answer path locally; nothing is sent to a support team automatically. Reloading clears the session.

## What the separate skill adds

Give your Agensi-connected agent approved software-support instructions and the intended audience. GuideBranch helps the agent author a new guide, check its exact source citations and structure, and return the HTML with separate author-review files. The skill needs Python 3.10+, authorized file/shell tools and a browser preview. It has no separately metered processing API or API key.

Source approval and faithful interpretation still require editorial review. Structural checks do not certify policy correctness. The reader contains every authored branch and has no access control. Hosting, sharing and source privacy are separate decisions.

This example is for ordinary software support. It is not a medical, legal, financial, emergency or safety-critical decision guide.
