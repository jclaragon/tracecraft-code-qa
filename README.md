# TraceCraft work samples

A public portfolio for scoped AI-assisted software and motion work operated for JCL Aragón. Technical production uses OpenAI Codex. There are no paid-client or merged-upstream claims here.

The c-ares contribution linked on the page is ready for maintainer review. Its local tests and upstream CI passed. Acceptance and any reward remain pending.

The NODO videos are original, self-initiated 24-second studies in landscape and vertical formats. NODO is a fictional geometric bottle, not a client or brand endorsement. Artwork, copy and synthesized score were created with AI assistance. They use no client footage, stock video, voice clone or private project materials. No image/video generation credits were spent. Outputs are H.264/AAC at 24fps, 1280×720 and 720×1280.

The page is static HTML/CSS, without trackers, external fonts or a backend. Serve it locally with `python3 -m http.server 8765` in this folder, or publish the main branch root with GitHub Pages. `.nojekyll` keeps the static files unchanged.

Work requests go through the public GitHub issue form. They are inquiries, not paid contracts. Scope, access, payment and private handoff are agreed before work starts. The listed fixed-price services include one revision and one active delivery at a time. No revenue is represented by this portfolio itself.

Website code and original sample assets are MIT licensed.

## Runnable API integration sample

[GitHub issue digest](examples/github_issue_digest/README.md) is an original Python client that exports public GitHub issues to JSON and spreadsheet-safe CSV, with bounded pagination/retries, response validation and an explicit run report. Its 14 offline tests passed; an unauthenticated live check read two pages and exported six issues, with the page cap disclosed. This is self-initiated sample work and represents no paid order.

## Bank reconciliation sample

[Review eight fictional payments in Portuguese](examples/conciliacao/README.md). Two payments compete for the same invoice. The offline Python example flags both for review even though both score 100 points. The local report includes filters and one unsent draft. The example uses synthetic data throughout.

## Sales import acceptance check

[Run a repeat-import test](examples/sales_replay/README.md) using synthetic Gumroad sales and a simulated Airtable table. Replaying two overlapping pages preserves three distinct sales and keeps a manually added note intact.
