#!/usr/bin/env python3
"""Bounded, read-only GitHub issue export. Python 3.9+, standard library only."""
import argparse
import csv
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://api.github.com"
FIELDS = ("id", "number", "title", "state", "created_at", "updated_at", "html_url")
MAX_BODY = 16 * 1024 * 1024


class ExportError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # A renamed repository must be selected explicitly; don't forward tokens.
        return None


def retry_delay(error, attempt, now):
    """None means a permanent failure. Never shorten a server-requested wait."""
    if error.code not in (403, 429, 500, 502, 503, 504):
        return None
    rate_limited = error.code == 429 or (
        error.code == 403 and (
            error.headers.get("Retry-After") is not None or
            error.headers.get("X-RateLimit-Remaining") == "0"
        )
    )
    if error.code == 403 and not rate_limited:
        return None
    value = error.headers.get("Retry-After")
    if value is not None:
        try:
            return max(0, int(value))
        except ValueError:
            try:
                return max(0, parsedate_to_datetime(value).timestamp() - now)
            except (TypeError, ValueError, OverflowError):
                raise ExportError("Invalid Retry-After; stopped without retrying")
    if rate_limited and error.headers.get("X-RateLimit-Remaining") == "0":
        try:
            return max(0, int(error.headers["X-RateLimit-Reset"]) - now)
        except (KeyError, TypeError, ValueError):
            raise ExportError("Rate limit has no usable reset time; stopped")
    # GitHub recommends at least one minute for a secondary limit without timing.
    return 60 if rate_limited else 2 ** attempt


class GitHubIssues:
    def __init__(self, token=None, open_request=None, sleep=time.sleep,
                 now=time.time, max_wait=5):
        self.token = token
        self.open_request = open_request or build_opener(NoRedirect()).open
        self.sleep, self.now, self.max_wait = sleep, now, max_wait

    def _page(self, url, expected_type=list):
        headers = {"Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "TraceCraft-Issue-Digest/1.0"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        for attempt in range(3):
            try:
                with self.open_request(Request(url, headers=headers), timeout=20) as r:
                    body = r.read(MAX_BODY + 1)
                    if len(body) > MAX_BODY:
                        raise ExportError("Response exceeds the 16 MiB limit")
                    try:
                        data = json.loads(body)
                    except (UnicodeError, ValueError):
                        raise ExportError("API returned invalid JSON") from None
                    if not isinstance(data, expected_type):
                        raise ExportError("Unexpected API response type")
                    return data, r.headers.get("Link", "")
            except HTTPError as error:
                delay = retry_delay(error, attempt, self.now())
                error.close()
                if delay is None or attempt == 2:
                    raise ExportError("GitHub HTTP %d; request stopped" % error.code)
                if delay > self.max_wait:
                    raise ExportError("GitHub requests %.0fs wait; exceeds configured limit" % delay)
                self.sleep(delay)
            except (URLError, TimeoutError, OSError):
                raise ExportError("Network request failed; no output written") from None
        raise AssertionError("unreachable")

    def export(self, repository, state="open", per_page=20, max_pages=2):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            raise ExportError("Use an OWNER/REPOSITORY name")
        if any(part in (".", "..") for part in repository.split("/")):
            raise ExportError("Use a repository name, not a relative path")
        if state not in ("open", "closed", "all"):
            raise ExportError("Invalid issue state")
        if (type(per_page) is not int or type(max_pages) is not int or
                not 1 <= per_page <= 100 or not 1 <= max_pages <= 10):
            raise ExportError("Use per_page 1..100 and max_pages 1..10")
        path = "/repos/" + repository + "/issues"
        allowed_paths = {path}
        url = API + path + "?" + urlencode({"state": state, "per_page": per_page,
                                            "sort": "created", "direction": "desc"})
        issues, seen_ids, seen_urls = [], set(), set()
        report = {"repository": repository, "pages": 0, "received": 0,
                  "pull_requests_skipped": 0, "duplicates_skipped": 0,
                  "repository_lookups": 0}
        for _ in range(max_pages):
            if url in seen_urls:
                raise ExportError("Repeated pagination URL")
            seen_urls.add(url)
            data, link = self._page(url)
            report["pages"] += 1
            report["received"] += len(data)
            for item in data:
                if not isinstance(item, dict):
                    raise ExportError("An issue is not an object")
                if "pull_request" in item:
                    report["pull_requests_skipped"] += 1
                    continue
                if any(k not in item for k in FIELDS):
                    raise ExportError("An issue lacks required fields")
                if (type(item["id"]) is not int or item["id"] <= 0 or
                        type(item["number"]) is not int or item["number"] <= 0 or
                        any(not isinstance(item[k], str) for k in FIELDS[2:])):
                    raise ExportError("Invalid issue field types")
                if item["state"] not in ("open", "closed"):
                    raise ExportError("Invalid response issue state")
                try:
                    for field in ("created_at", "updated_at"):
                        stamp = datetime.fromisoformat(item[field].replace("Z", "+00:00"))
                        if stamp.tzinfo is None:
                            raise ValueError("Missing timezone")
                except ValueError:
                    raise ExportError("Invalid issue timestamp") from None
                if item["id"] in seen_ids:
                    report["duplicates_skipped"] += 1
                    continue
                seen_ids.add(item["id"])
                issues.append({k: item[k] for k in FIELDS})
            match = re.search(r'<([^>]+)>\s*;\s*rel="next"', link)
            if not match:
                url = None
                break
            url = urljoin(API, match[1])
            parts = urlsplit(url)
            if (parts.scheme != "https" or parts.netloc != "api.github.com" or parts.fragment):
                raise ExportError("Pagination left the selected GitHub endpoint")
            # GitHub's real Link header uses an immutable numeric repository ID.
            # Resolve that ID from the selected repo before accepting the alias.
            if parts.path not in allowed_paths:
                if not re.fullmatch(r"/repositories/[0-9]+/issues", parts.path):
                    raise ExportError("Pagination left the selected GitHub endpoint")
                metadata, _ = self._page(API + "/repos/" + repository, dict)
                report["repository_lookups"] += 1
                repo_id = metadata.get("id")
                if (type(repo_id) is not int or repo_id <= 0 or
                        parts.path != "/repositories/%d/issues" % repo_id):
                    raise ExportError("Pagination repository ID does not match")
                allowed_paths.add(parts.path)
        report.update(issues_exported=len(issues), has_more=url is not None,
                      generated_at=datetime.now(timezone.utc).isoformat())
        return issues, report


def write_export(destination, issues, report):
    """A new directory is required, so existing customer files aren't replaced."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    csv_rows, escaped = [], 0
    for issue in issues:
        row = {}
        for key, value in issue.items():
            if (isinstance(value, str) and value and
                    (value.lstrip(" \t\r\n").startswith(("=", "+", "-", "@")) or
                     value[0] in "\t\r\n")):
                value = "'" + value
                escaped += 1
            row[key] = value
        csv_rows.append(row)
    report = dict(report, csv_cells_escaped=escaped)
    with (destination / "issues.json").open("x", encoding="utf-8") as f:
        json.dump(issues, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with (destination / "issues.csv").open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(csv_rows)
    # A report is written last, only once both data files are complete.
    with (destination / "report.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", help="OWNER/REPOSITORY")
    parser.add_argument("--out", required=True, help="New output directory")
    parser.add_argument("--state", choices=("open", "closed", "all"), default="open")
    parser.add_argument("--per-page", type=int, default=20)
    parser.add_argument("--max-pages", type=int, default=2)
    args = parser.parse_args()
    try:
        if Path(args.out).exists():
            raise ExportError("Output directory already exists")
        client = GitHubIssues(token=os.environ.get("GITHUB_TOKEN"))
        issues, report = client.export(args.repository, args.state, args.per_page, args.max_pages)
        report = write_export(args.out, issues, report)
    except (ExportError, OSError) as error:
        print("Export failed: " + str(error), file=sys.stderr)
        return 1
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
