# List Desk

A self-contained interaction study for [HestiaCP issue 5837](https://github.com/hestiacp/hestiacp/issues/5837). Try it with the fictitious addresses provided. The page runs entirely in your browser and resets on reload.

![Editable IPv4 rows with individual move and remove controls](preview.jpg)

## Try it locally

Download [index.html](index.html) with the **Download raw file** button, then open the file in a current desktop browser. You can disconnect from the internet first.

1. In **Studio team**, move the first row down. Change an address and switch to **External feed**. Its entries are read-only. Switch back and check that your edit is still there.
2. Add another copy of an existing address. An inline message identifies the conflicting row. Change the new value to `203.0.113.128/26`.
3. Select **Review changes**. Inspect the edits before saving them in memory. Edit again and choose **Discard** to return to the last saved values.

## Limits

The example supports IPv4 and aligned IPv4 prefixes. It treats a single address and its /32 form as equal. It checks exact duplicates only. Rows can be ordered for display. The demo has no network client, storage, server integration or access to system settings. It uses synthetic data and runs independently of HestiaCP.

I built this study with AI assistance and tested it in offline Chrome at 320, 360, 768 and 1280 CSS pixels. Touch input was simulated at the two narrow widths.
