# GitHub issue digest

An original, self-initiated API integration sample by TraceCraft, operated for JCL Aragón and authored with OpenAI Codex. This is a working demonstration, not paid client work or an endorsement by GitHub or c-ares. MIT licensed under the repository's license.

Python 3.9 or later; no dependencies, paid API, account signup or token is needed for public repositories.

```sh
python3 -m unittest -v test_digest
python3 digest.py c-ares/c-ares --per-page 10 --max-pages 2 --out ./my-new-export
```

Run these commands from this directory. `--out` must name a new directory; existing exports are preserved. Optional `GITHUB_TOKEN` comes from the caller's environment and is never saved in the output. Do not put credentials in source files or send them with a work inquiry.

The client writes `issues.json`, `issues.csv` and `report.json`. It follows GitHub's pagination links, resolves numeric repository aliases against the selected repository, excludes pull requests, deduplicates issue IDs and validates required fields and timestamps. The report states the pages read, items received, pull requests and duplicates skipped, issues exported and whether more pages remain. A repository lookup may add one API request beyond the issue-page count; retries can add requests too.

Requests have a 20-second timeout and a three-attempt limit. A server-requested wait of up to five seconds is honored; longer waits stop the run rather than retrying early. Ordinary authorization errors are not retried. HTTP redirects are refused; use the repository's current name. Pagination cannot switch hosts or repositories. Each response is limited to 16 MiB, and a run is capped at ten pages of at most 100 records each.

JSON preserves the exact exported strings. CSV prefixes cells that may be interpreted as spreadsheet formulas with an apostrophe and reports the escaped-cell count. The completion report is written last. An interrupted filesystem write may leave partial files without a completion report; retry into a new directory.

This exports issue metadata, not bodies, comments, attachments or private account data. The page cap is explicit, and a changing GitHub feed is not a transactional snapshot. It does not modify issues or make a deployment.

Validation on 12 December 2026:

- 14 offline tests passed, covering pagination, canonical repository IDs, bounded retries, rate-limit timing, malformed data, CSV preservation/formula protection, existing-file preservation and an actual local HTTP redirect.
- An unauthenticated live check against `c-ares/c-ares` read 20 items across two issue pages, skipped 14 pull requests and exported six issues. One repository-ID lookup was required. `has_more=true` explicitly reports the cap; these are observed run counts, not expectations for future runs.

References: [GitHub issue endpoint](https://docs.github.com/en/rest/issues/issues?apiVersion=2022-11-28#list-repository-issues), [GitHub API rate-limit guidance](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api).
