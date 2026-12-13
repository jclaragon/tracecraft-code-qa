# A browser copy handler that missed the end of a selection

When a user triple-clicked a line and held the mouse button down, the browser selected the full line. At that instant the editor still had the selection from the second click. For `google.com`, the browser selected ten characters and the original handler copied six.

![Observed results across 70 paired tests. The original handler copied the wrong text eight times and the corrected one matched the browser in every pair.](copy-check.png)

## What changed

[The helper](selection.ts) checks that both endpoints of the browser selection are inside the editor and that the mapped source text matches the selected string. Only then does it use those offsets for copying. Otherwise it keeps the existing behavior. This handles a stale selection without changing how the editor updates its document or deletes text.

[The build script](build.cjs) produces an original bundle and a version with a narrowly scoped change to the copy handler. It checks that it found exactly one matching source location in version 0.1.380 of [react-native-live-markdown](https://github.com/Expensify/react-native-live-markdown). It leaves the dependency files on disk untouched.

## Reproduce the comparison

Use Node 24, npm 11, Git and a local installation of Google Chrome. The install needs the public package registries and GitHub. The browser test itself runs offline in a temporary profile. No credentials or API keys are needed.

```sh
npm ci --ignore-scripts --legacy-peer-deps --no-audit --no-fund
npm test
node render.cjs
```

Open `out/report.html` to see your results. [The reference run](reference.json) includes all 70 paired cases on Chrome 158.0.8127.108. The test writes fresh observations to `report.json`. Browser, operating system and dependency versions may affect text selection.

## What the comparison measures

- Playwright drives mouse and keyboard input against the original and modified component. It sends a synthetic copy event using an in-memory DataTransfer object. It never reads or writes the system clipboard.
- Eight cases use the editor's internal selection. The other 62 pass selection back through React state. Each starts on a separately loaded page with an assertion that the editor contains exactly the requested text.
- The test compares the browser's selected string to the copy event payload. Four inputs failed twice in the original run, once before Backspace and once before Delete. Both versions produced the same text after each delete action. A match between versions does not establish correctness of every delete action.
- The comparison stops on browser errors, unexpected network requests, differing selected strings, a changed deletion result or any copy mismatch in the corrected version. It also stops if it cannot reproduce the original copy failure.

This is an independent, AI-assisted component test for a code repair service. It covers the copy handler only. Full application behavior, the operating system clipboard and other browsers remain untested. The change has not been submitted upstream.
