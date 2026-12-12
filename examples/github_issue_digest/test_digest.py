import csv
from email.message import Message
from http.server import BaseHTTPRequestHandler, HTTPServer
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.error import HTTPError

from digest import ExportError, GitHubIssues, write_export


def issue(number=1, title="Café, a quoted \"title\""):
    return {"id": number + 1000, "number": number, "title": title,
            "state": "open", "created_at": "2026-12-01T12:00:00Z",
            "updated_at": "2026-12-02T13:00:00Z",
            "html_url": "https://github.com/demo/repo/issues/" + str(number)}


class Response(io.BytesIO):
    def __init__(self, data, link="", raw=None):
        super().__init__(json.dumps(data).encode() if raw is None else raw)
        self.headers = {"Link": link}


class Transport:
    def __init__(self, *results):
        self.results, self.requests = list(results), []

    def __call__(self, request, timeout):
        self.requests.append(request)
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def http_error(status, **headers):
    message = Message()
    for k, v in headers.items():
        message[k.replace("_", "-")] = v
    return HTTPError("https://api.github.com/repos/demo/repo/issues",
                     status, "test", message, io.BytesIO())


class DigestTests(unittest.TestCase):
    def test_pagination_filters_pull_requests_and_deduplicates(self):
        pr = dict(issue(2), pull_request={})
        transport = Transport(
            Response([issue(), pr], '<https://api.github.com/repos/demo/repo/issues?page=2>; rel="next"'),
            Response([issue(), issue(3)]))
        data, report = GitHubIssues(open_request=transport).export("demo/repo")
        self.assertEqual([r["number"] for r in data], [1, 3])
        self.assertEqual((report["received"], report["pull_requests_skipped"],
                          report["duplicates_skipped"], report["pages"]), (4, 1, 1, 2))
        self.assertFalse(report["has_more"])
        self.assertEqual(len(transport.requests), 2)

    def test_page_cap_is_explicit(self):
        t = Transport(Response([issue()], '<https://api.github.com/repos/demo/repo/issues?page=2>; rel="next"'))
        _, report = GitHubIssues(open_request=t).export("demo/repo", max_pages=1)
        self.assertTrue(report["has_more"])
        self.assertEqual(len(t.requests), 1)

    def test_canonical_repository_id_link_is_verified_before_following(self):
        t = Transport(
            Response([issue()], '<https://api.github.com/repositories/123/issues?after=cursor&page=2>; rel="next"'),
            Response({"id": 123}), Response([issue(2)]))
        data, report = GitHubIssues(open_request=t).export("demo/repo")
        self.assertEqual([r["number"] for r in data], [1, 2])
        self.assertEqual(report["repository_lookups"], 1)
        self.assertEqual([r.full_url for r in t.requests][1:], [
            "https://api.github.com/repos/demo/repo",
            "https://api.github.com/repositories/123/issues?after=cursor&page=2"])

    def test_wrong_canonical_repository_id_is_not_followed(self):
        t = Transport(
            Response([issue()], '<https://api.github.com/repositories/999/issues?page=2>; rel="next"'),
            Response({"id": 123}))
        with self.assertRaisesRegex(ExportError, "repository ID does not match"):
            GitHubIssues(token="synthetic-test-token", open_request=t).export("demo/repo")
        self.assertEqual(len(t.requests), 2)

    def test_pagination_cannot_send_token_to_another_endpoint(self):
        for url in ("https://elsewhere.invalid/issues", "http://api.github.com/repos/demo/repo/issues",
                    "https://api.github.com/repos/other/repo/issues"):
            with self.subTest(url=url):
                t = Transport(Response([issue()], '<%s>; rel="next"' % url))
                with self.assertRaisesRegex(ExportError, "Pagination left"):
                    GitHubIssues(token="synthetic-test-token", open_request=t).export("demo/repo")
                self.assertEqual(len(t.requests), 1)

    def test_server_retry_after_is_respected(self):
        t = Transport(http_error(429, Retry_After="3"), Response([issue()]))
        delays = []
        data, _ = GitHubIssues(open_request=t, sleep=delays.append).export("demo/repo")
        self.assertEqual(len(data), 1)
        self.assertEqual(delays, [3])

    def test_http_date_retry_after_is_respected(self):
        t = Transport(http_error(503, Retry_After="Tue, 14 Nov 2023 22:13:22 GMT"), Response([]))
        delays = []
        GitHubIssues(open_request=t, sleep=delays.append, now=lambda: 1700000000).export("demo/repo")
        self.assertEqual(delays, [2])

    def test_rate_limit_long_wait_aborts_without_early_retry(self):
        t = Transport(http_error(403, X_RateLimit_Remaining="0", X_RateLimit_Reset="1700000060"))
        delays = []
        with self.assertRaisesRegex(ExportError, "60s wait"):
            GitHubIssues(open_request=t, sleep=delays.append, now=lambda: 1700000000).export("demo/repo")
        self.assertEqual(delays, [])
        self.assertEqual(len(t.requests), 1)

    def test_forbidden_is_not_retried(self):
        t = Transport(http_error(403))
        with self.assertRaisesRegex(ExportError, "HTTP 403"):
            GitHubIssues(open_request=t).export("demo/repo")
        self.assertEqual(len(t.requests), 1)

    def test_transient_errors_have_bounded_attempts(self):
        t = Transport(http_error(503), http_error(503), http_error(503))
        delays = []
        with self.assertRaisesRegex(ExportError, "HTTP 503"):
            GitHubIssues(open_request=t, sleep=delays.append).export("demo/repo")
        self.assertEqual(len(t.requests), 3)
        self.assertEqual(delays, [1, 2])

    def test_bad_responses_fail(self):
        bad_id = dict(issue(), id=True)
        bad_time = dict(issue(), updated_at="yesterday")
        for data in ({"message": "not a list"}, [None], [{}], [bad_id], [bad_time]):
            with self.subTest(data=data):
                with self.assertRaises(ExportError):
                    GitHubIssues(open_request=Transport(Response(data))).export("demo/repo")
        with self.assertRaisesRegex(ExportError, "invalid JSON"):
            GitHubIssues(open_request=Transport(Response(None, raw=b"not json"))).export("demo/repo")

    def test_invalid_input_performs_no_request(self):
        t = Transport()
        for repo in ("../repo", "demo/..", "demo/repo/extra", "https://github.com/demo/repo"):
            with self.subTest(repo=repo), self.assertRaises(ExportError):
                GitHubIssues(open_request=t).export(repo)
        self.assertEqual(t.requests, [])

    def test_exports_preserve_json_and_protect_csv_cells(self):
        rows = [issue(), issue(2, "=1+1"), issue(3, "  @formula"), issue(4, "\tvalue")]
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "export"
            report = write_export(dest, rows, {"issues_exported": 4})
            self.assertEqual(json.loads((dest / "issues.json").read_text()), rows)
            with (dest / "issues.csv").open(newline="") as f:
                output = list(csv.DictReader(f))
            self.assertEqual(output[0]["title"], rows[0]["title"])
            self.assertEqual(output[1]["title"], "'=1+1")
            self.assertEqual(report["csv_cells_escaped"], 3)
            original = (dest / "issues.json").read_bytes()
            with self.assertRaises(FileExistsError):
                write_export(dest, [], {})
            self.assertEqual((dest / "issues.json").read_bytes(), original)

    def test_default_transport_does_not_follow_redirects(self):
        reached = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                reached.append(self.path)
                self.send_response(302)
                self.send_header("Location", "/other")
                self.end_headers()

        server = HTTPServer(("127.0.0.1", 0), Handler)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with self.assertRaisesRegex(ExportError, "HTTP 302"):
                GitHubIssues(token="synthetic-test-token")._page(
                    "http://127.0.0.1:%d/redirect" % server.server_port)
            self.assertEqual(reached, ["/redirect"])
        finally:
            server.shutdown()
            server.server_close()
            worker.join()


if __name__ == "__main__":
    unittest.main()
