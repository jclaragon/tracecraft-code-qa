# List Desk · Minimum list size

[Open issue](https://github.com/hestiacp/hestiacp/issues/5837) · [Feedback](https://github.com/hestiacp/hestiacp/issues/5837#issuecomment-7672466137) · [Download the standalone demo](./index.html)

The demo starts with ten fictional entries. Remove one. The draft stays editable and **Review changes** pauses at nine. The message suggests individual rules for shorter lists. A blank, an invalid value or a duplicate cannot make up the difference.

![The nine-entry state and guidance for shorter lists](preview.jpg)

Download `index.html` with the **Download raw file** button and open it in a current browser. The file works offline.

1. After removing one entry, click **Add entry**. Enter `203.0.113.9/32` while `203.0.113.9` is still present. The duplicate is flagged and the count stays at nine.
2. Replace it with `203.0.113.128/26`. Review is available at ten. Check the before and after list and save the in-memory copy.
3. Use **External feed** to inspect the read-only view. Return to **Studio team** to resume the draft.

## What the minimum means

The demo uses ten based on the issue feedback. The [1.10.10 list command](https://github.com/hestiacp/hestiacp/blob/ef09692fd54c640954376fc37489955e1910d412/bin/v-add-firewall-ipset#L80) and [main at the time of review](https://github.com/hestiacp/hestiacp/blob/d295ae094fa30a485a072e77d660057ba25c1296/bin/v-add-firewall-ipset#L80) specify five. The test suite checks both values through separate fixtures. A panel integration should receive the applicable limit from the server and let the server validate the final list.

This AI-assisted interaction study checks IPv4 addresses, aligned IPv4 prefixes and exact duplicates. Row order is for display. All changes are temporary and local. There is no network, system access, persistence or integration. Offline Chrome tests covered 320, 360, 768 and 1280 CSS pixels, with touch input simulated at the two narrow widths.
