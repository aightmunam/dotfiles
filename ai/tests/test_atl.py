"""Tests for ai/bin/atl (stdlib unittest only). A local server replaces Atlassian, a fake `security` the Keychain."""
import base64
import json
import os
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import TCPServer
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
SCRIPT = str(HERE.parent / "bin" / "atl")
CONFLUENCE = "/ex/confluence/cloud-1/wiki"
JIRA = "/ex/jira/cloud-1/rest/api/3"


class Server(HTTPServer):
    # HTTPServer also looks up the host name, which takes 35 s on GitHub's macOS.
    server_bind = TCPServer.server_bind


class AtlTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.answers, self.requests = {}, []
        test = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                url = urlsplit(self.path)
                query = {k: v[0] for k, v in parse_qs(url.query).items()}
                test.requests.append((url.path, query, self.headers["Authorization"]))
                status, body, *headers = test.answers.get(url.path, (404, {}))
                self.send_response(status)
                for header in headers:
                    self.send_header(*header)
                self.end_headers()
                self.wfile.write(json.dumps(body).encode())

            def log_message(self, *args):
                pass

        server = Server(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        local = self.home / ".agents/local"
        local.mkdir(parents=True)
        (local / "atl.json").write_text(json.dumps({
            "email": "me@example.com", "cloud_id": "cloud-1", "site": "https://acme.example.com",
            "api": f"http://127.0.0.1:{server.server_address[1]}"}))
        self.keychain('echo "token-$5"')

    def keychain(self, script):
        """The tool calls: security find-generic-password -s atl -a <app> -w."""
        fake = self.home / "bin/security"
        fake.parent.mkdir(exist_ok=True)
        fake.write_text(f"#!/bin/sh\n{script}\n")
        fake.chmod(0o755)

    def atl(self, *args):
        return subprocess.run(
            [SCRIPT, *args], capture_output=True, text=True,
            env={**os.environ, "HOME": str(self.home),
                 "PATH": f"{self.home / 'bin'}:{os.environ['PATH']}"})

    def ok(self, *args):
        r = self.atl(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_pages_lists_date_title_link_and_excerpt(self):
        self.answers[CONFLUENCE + "/rest/api/search"] = 200, {
            "_links": {"base": "https://acme.example.com/wiki"},
            "results": [{"title": "Invoice @@@hl@@@reminders@@@endhl@@@", "url": "/spaces/FIN/pages/41/Invoice",
                         "lastModified": "2025-02-11T09:00:00.000Z",
                         "excerpt": "The first\n @@@hl@@@reminder@@@endhl@@@ goes out"}]}
        out = self.ok("pages", "invoice", "reminders")
        self.assertEqual(out, "2025-02-11  Invoice reminders\n"
                              "    https://acme.example.com/wiki/spaces/FIN/pages/41/Invoice\n"
                              "    The first reminder goes out\n")
        _, query, auth = self.requests[0]
        self.assertEqual(query["cql"], 'type = page AND siteSearch ~ "invoice reminders"')
        self.assertEqual(base64.b64decode(auth.removeprefix("Basic ")), b"me@example.com:token-confluence")

    def test_quotes_in_the_words_do_not_break_the_query(self):
        self.answers[CONFLUENCE + "/rest/api/search"] = 200, {"_links": {"base": ""}, "results": []}
        self.atl("pages", 'say "hi" OR x')
        self.assertEqual(self.requests[0][1]["cql"], 'type = page AND siteSearch ~ "say hi OR x"')

    def test_page_prints_its_date_and_its_text(self):
        self.answers[CONFLUENCE + "/api/v2/pages/41"] = 200, {
            "title": "Reminders", "version": {"createdAt": "2025-02-11T09:00:00.000Z"},
            "_links": {"base": "https://acme.example.com/wiki", "webui": "/spaces/FIN/pages/41/Reminders"},
            "body": {"view": {"value":
                "<h2>Timing</h2><p>Send it after <strong>14</strong> days &amp; log it.</p>"
                "<ul><li><p>Email</p></li><li>Letter</li></ul><style>p{}</style>"
                "<table><tbody><tr><th><p>Role</p></th><th>Who</th></tr><tr><td>Lead</td><td>Ann</td></tr></tbody></table>"}}}
        out = self.ok("page", "https://acme.example.com/wiki/spaces/FIN/pages/41/Reminders?x=1")
        self.assertEqual(out, "Reminders\n"
                              "https://acme.example.com/wiki/spaces/FIN/pages/41/Reminders\n"
                              "Last edit: 2025-02-11\n\n"
                              "## Timing\nSend it after 14 days & log it.\n- Email\n- Letter\nRole | Who |\nLead | Ann |\n")

    def test_issues_lists_the_newest_change_first(self):
        self.answers[JIRA + "/search/jql"] = 200, {"issues": [
            {"key": "PAY-7", "fields": {"summary": "Wrong reminder date", "status": {"name": "Done"},
                                        "updated": "2025-03-02T10:00:00.000+0100"}}]}
        self.assertEqual(self.ok("issues", "reminder", "date"),
                         "2025-03-02  PAY-7  [Done]  Wrong reminder date\n"
                         "    https://acme.example.com/browse/PAY-7\n")
        _, query, auth = self.requests[0]
        self.assertEqual(query["jql"], 'text ~ "reminder date" ORDER BY updated DESC')
        self.assertEqual(base64.b64decode(auth.removeprefix("Basic ")), b"me@example.com:token-jira")

    def test_issue_prints_description_and_dated_comments(self):
        self.answers[JIRA + "/issue/PAY-7"] = 200, {
            "key": "PAY-7",
            "fields": {"summary": "Wrong date", "status": {"name": "Done"}, "updated": "2025-03-02T10:00:00.000+0100",
                       "comment": {"comments": [{"created": "2025-03-01T08:00:00.000+0100",
                                                 "author": {"displayName": "Ann"}}]}},
            "renderedFields": {"description": "<p>It says 10 days.</p>",
                               "comment": {"comments": [{"body": "<p>We chose 14.</p>"}]}}}
        self.assertEqual(self.ok("issue", "PAY-7"),
                         "2025-03-02  PAY-7  [Done]  Wrong date\n"
                         "    https://acme.example.com/browse/PAY-7\n\n"
                         "It says 10 days.\n\n"
                         "Comment, Ann, 2025-03-01:\nWe chose 14.\n")

    def fails_with(self, words, *args):
        r = self.atl(*args)
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertIn(words, r.stderr)

    def test_a_refused_token_is_not_an_empty_result(self):
        self.answers[JIRA + "/search/jql"] = 401, {}
        self.fails_with("401", "issues", "reminder")

    def test_no_match_says_so_and_exits_1(self):
        self.answers[CONFLUENCE + "/rest/api/search"] = 200, {"_links": {"base": ""}, "results": []}
        r = self.atl("pages", "nothing")
        self.assertEqual((r.returncode, r.stdout), (1, "No match in confluence.\n"))

    def test_a_missing_token_names_the_command_that_adds_it(self):
        self.keychain("exit 44")
        # The prompt of `security ... -w` cuts a token at 128 characters. An Atlassian token is longer.
        self.fails_with('security add-generic-password -s atl -a jira -U -w "$(pbpaste)"', "issues", "reminder")
        self.assertEqual(self.requests, [])

    def test_no_network_is_not_an_empty_result(self):
        config = self.home / ".agents/local/atl.json"
        config.write_text(json.dumps({**json.loads(config.read_text()), "api": "http://127.0.0.1:1"}))
        self.fails_with("cannot reach", "pages", "reminder")

    def test_a_link_with_no_id_is_refused(self):
        self.fails_with("page id", "page", "https://acme.example.com/wiki/x/AbC")
        self.fails_with("issue key", "issue", "reminder")

    def test_a_list_in_a_table_cell_stays_in_its_row(self):
        self.answers[CONFLUENCE + "/api/v2/pages/41"] = 200, {
            "title": "T", "version": {"createdAt": "2025-02-11T09:00:00.000Z"}, "_links": {"base": "", "webui": "/p"},
            "body": {"view": {"value": "<table><tr><td>Lead</td><td><ul><li>Ann</li><li>Bo</li></ul></td></tr></table>"}}}
        self.assertIn("Lead | - Ann - Bo |\n", self.ok("page", "41"))

    def test_a_token_that_atlassian_ignores_is_not_an_empty_result(self):
        # Jira can reject a token and still answer 200 as an anonymous visitor.
        self.answers[JIRA + "/search/jql"] = 200, {"issues": []}, ("X-Seraph-LoginReason", "AUTHENTICATED_FAILED")
        self.fails_with("token", "issues", "reminder")

    def test_confluence_hides_a_wrong_token_behind_403_and_404(self):
        self.answers[CONFLUENCE + "/rest/api/search"] = 403, {}
        self.fails_with("the token is wrong", "pages", "reminder")
        self.fails_with("the token is wrong", "page", "41")

    def test_a_sandbox_that_blocks_the_keychain_is_not_a_missing_token(self):
        # What `security` prints in the Codex sandbox, for a token that exists.
        self.keychain('echo "security: SecKeychainSearchCreateFromAttributes: not valid." >&2; exit 44')
        self.fails_with("outside the sandbox", "issues", "reminder")

    def test_a_comment_with_no_author_is_still_printed(self):
        self.answers[JIRA + "/issue/PAY-7"] = 200, {
            "key": "PAY-7",
            "fields": {"summary": "Wrong date", "status": {"name": "Done"}, "updated": "2025-03-02T10:00:00.000+0100",
                       "comment": {"comments": [{"created": "2025-03-01T08:00:00.000+0100"}]}},
            "renderedFields": {"description": None, "comment": {"comments": [{"body": "<p>We chose 14.</p>"}]}}}
        self.assertIn("Comment, unknown, 2025-03-01:\nWe chose 14.", self.ok("issue", "PAY-7"))
