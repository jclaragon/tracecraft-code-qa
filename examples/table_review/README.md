# Review a scanned price list before importing it

This sample accompanies TraceCraft's US$60 offer on Dealwork. It shows what a buyer receives for one simple table layout, up to three pages and 24 rows. The example uses fictional Spanish print data in Mexican pesos. The viewer and CSV headers are in English.

![A printed total of 865.02 compared with the calculated amount of 865.00](ui-1280.png)

## Try the sample offline

1. Download [Table-review.html](./Table-review.html) using the download button in GitHub's file view. Open the saved file in Chrome. The three example pages are embedded.
2. Check page 3, row 4. The first reading misread two eights as the letter B. The extracted values match the scan. The scan itself shows 865.02 for ten units at 86.50. The difference column preserves the extra 0.02.
3. Try changing the total to 865.00. Export the CSV and compare the original and edited columns. Use **Reset row** to restore the printed value. Edits last only until the tab closes.

The [unedited export](./base.csv) contains every row. Use the eight flagged rows as a starting point. A warning means the row deserves attention, even when the extraction was correct.

## What the pilot covers

One upright, printed table layout with five columns for reference, item, units, unit price and line total. The buyer provides a redacted document they have permission to share. The viewer is made for the submitted pages. It does not import new files. The price includes one correction pass on those pages. Arrange the order and payment on Dealwork.

This is a self-initiated, AI-assisted demonstration. The lower-resolution tuning sample yielded 108 of 120 correct values with full-page Tesseract, and 120 with embedded text, cell-level OCR and Apple Vision combined. Both methods got 120 of 120 on a second synthetic dataset with the same structure. Thousands separators were normalized in both comparisons. These results do not predict accuracy on new files.
