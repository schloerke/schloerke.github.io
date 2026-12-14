"""Unit tests for build_data.py helpers. Run with `make test`.

build_data.py does its work at import time, so this runs only the part above its
`SECTIONS` block (the config and helper functions) and swaps out network calls.
"""

import datetime as dt
import os
import pathlib
import unittest
import urllib.error
from unittest import mock

SRC = pathlib.Path(__file__).with_name("build_data.py")


def load():
    code = SRC.read_text().split("\n# `build_data.py packages talks`")[0]
    ns = {"__file__": str(SRC), "__name__": "build_data"}
    with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "test"}):
        exec(compile(code, str(SRC), "exec"), ns)
    return ns


def http_error(code, headers):
    return urllib.error.HTTPError("https://api.github.com/x", code, "err", headers, None)


class MergedPrCounts(unittest.TestCase):
    def test_queries_each_month_so_no_search_passes_1000(self):
        ns = load()
        queries = []

        def search(q):
            queries.append(q)
            start, end = q.split("merged:")[1].split("..")
            self.assertEqual(start[:7], end[:7], f"query spans more than one month: {q}")
            return iter([{"repository_url": "https://api.github.com/repos/a/b"}])

        ns["search"] = search
        ns["read"] = lambda name: {}
        this = dt.date.today().year
        with mock.patch.object(ns["dt"], "date", wraps=dt.date) as date:
            date.today.return_value = dt.date(this, 6, 1)
            by_year = ns["merged_pr_counts"]()
        # every year since 2010 has 12 one-month queries, counted together
        self.assertEqual(len(queries), 12 * (this - 2010 + 1))
        self.assertEqual(by_year[str(this)], {"a/b": 12})
        self.assertIn(f"merged:{this}-02-01..{this}-02-{28 + (this % 4 == 0)}", queries[-11])
        self.assertIn(f"merged:{this}-12-01..{this}-12-31", queries[-1])


class RateLimit(unittest.TestCase):
    def retry_wait(self, headers):
        ns = load()
        calls = []

        def fetch(url, auth=False):
            calls.append(url)
            if len(calls) == 1:
                raise http_error(403, headers)
            return {"ok": True}

        ns["fetch"] = fetch
        with mock.patch.object(ns["time"], "sleep") as sleep:
            self.assertEqual(ns["gh"]("search/issues"), {"ok": True})
        return sleep.call_args.args[0]

    def test_uses_retry_after(self):
        self.assertEqual(self.retry_wait({"retry-after": "30", "x-ratelimit-remaining": "25"}), 31)

    def test_secondary_limit_without_hint_waits_a_minute(self):
        # the Dec 9 run: remaining > 0 and a reset time, so waiting for the reset did nothing
        reset = str(int(dt.datetime.now().timestamp()))
        self.assertEqual(self.retry_wait({"x-ratelimit-remaining": "25", "x-ratelimit-reset": reset}), 60)

    def test_primary_limit_waits_for_reset(self):
        reset = str(int(dt.datetime.now().timestamp()) + 100)
        self.assertGreater(self.retry_wait({"x-ratelimit-remaining": "0", "x-ratelimit-reset": reset}), 90)


class YouTube(unittest.TestCase):
    def test_rate_limit_keeps_committed_video(self):
        ns = load()
        url = "https://www.youtube.com/watch?v=x"
        saved = {"url": url, "title": "Saved"}

        def fetch(u, raw=False):
            raise http_error(429, {})

        ns["fetch"] = fetch
        ns["read"] = lambda name: [{"video": saved}]
        with mock.patch.object(ns["sys"], "stderr"):
            self.assertEqual(ns["youtube"](url), saved)


if __name__ == "__main__":
    unittest.main()
