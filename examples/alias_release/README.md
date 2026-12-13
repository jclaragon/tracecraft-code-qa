# Check one product with several marketplace listings

A seller exports five rows before packaging an importer. A second installation returns five rows. Did every listing still resolve to the intended stock item?

| Listing | Seller | Before | After | Result |
| --- | --- | --- | --- | --- |
| DEMO000001 | A | 0018 | 0018 | Same |
| DEMO000002 | A | 0018 | 0020 | **Remapped** |
| DEMO000003 | A | 0018 | 0018 | Same |
| DEMO000001 | B | 0020 | — | **Missing** |
| DEMO000005 | B | — | 0020 | **Added** |
| DEMO000001 in entity 2 | A | 0042 | 0042 | Same |

The first three rows represent a single stock item. The examples use invented identifiers. The program compares two CSV files locally without connecting to a shop or database. This is an independent AI-assisted acceptance check for an existing importer.

## Reproduce the comparison

Use Python 3.10 or newer in this directory. No extra packages are required.

```sh
python3 -m unittest discover -v
python3 reconcile.py source.csv export.csv
python3 reconcile.py source.csv changed.csv
```

The first comparison preserves all five rows in a different order. The second reports the three differences above and returns exit code 1. A match returns 0. Invalid input returns 2.

The CSV must have the exact header shown in [source.csv](source.csv). Treat all identifiers as text to keep leading zeros. The comparison assumes one product per entity, marketplace, seller and ASIN combination. It keeps different sellers and entities separate. If two seller SKUs share an ASIN within a single account, add the seller SKU to the key before using the check. A repeated listing or conflicting assignment stops the comparison.

## Try the package check

After creating an external module package in [ModuleBuilder](https://github.com/Dolibarr/dolibarr/blob/4865620345dcca93e42bad34479d19c850bceea2/htdocs/modulebuilder/index.php#L2579-L2594), provide the ZIP as an optional third input.

```sh
python3 reconcile.py source.csv export.csv --module-zip module_stocklinks-1.0.zip
```

The command expects a ZIP you produced. It reads the directory listing only. For example, the module folder should sit directly at the root as `stocklinks/core/modules/modStockLinks.class.php`. A repository snapshot with an extra top-level folder can be shared for source review, but use the generated package for an installation test.

The check covers the conventional lowercase alphanumeric module name, a numeric release version, the root directory and one matching descriptor filename. For the layout test I used the 58 file paths from the [24.0.4 template](https://github.com/Dolibarr/dolibarr/tree/4865620345dcca93e42bad34479d19c850bceea2/htdocs/modulebuilder/template) with empty contents. The direct root passed. Three differently nested layouts failed. This is a limited filename check. It cannot certify the PHP, installation or acceptance by DoliStore.

For a release test, use a disposable installation of the same Dolibarr version. Follow the [external module deployment instructions](https://github.com/Dolibarr/dolibarr/blob/4865620345dcca93e42bad34479d19c850bceea2/htdocs/modulebuilder/template/README.md#L32-L35), enable the module and import the synthetic listings twice. Export the mapping after each run, then compare both exports with the original CSV. Check stock movement separately. The [published package rules](https://wiki.dolibarr.org/index.php/Module_Dolistore_Validation_Rules) explain the wider distribution requirements.
