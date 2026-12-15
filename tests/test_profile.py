import re
import unittest
from xml.etree import ElementTree

import build
import design


def repo_info(endpoint):
    name = endpoint.removeprefix("repos/")
    return dict(visibility="public", full_name=name, stargazers_count=1720)


class ProfileChecks(unittest.TestCase):
    def test_counts_distinct_repos_and_separates_merges(self):
        prs = {("outside/tools", 5): True, ("outside/tools", 9): True,
               ("another/engine", 2): False, (build.USER.lower()+"/test", 8): True}
        data = build.summarize(prs, repo_info)
        self.assertEqual([x[0] for x in data["stats"]], ["5.2k", "3", "4", "3"])
        self.assertEqual([x[0] for x in data["highlights"]], ["2", "1", "1.7k"])
        self.assertEqual(data["graph"], ["another/engine", "outside/tools"])

    def test_incomplete_search_fails_before_rendering(self):
        with self.assertRaises(RuntimeError):
            build.public_prs(lambda _: dict(incomplete_results=True))

    def test_private_repo_fails_before_rendering(self):
        def private(endpoint):
            return {**repo_info(endpoint), "visibility": "private"}
        with self.assertRaises(ValueError):
            build.summarize({("unlisted/tools", 4): True}, private)

    def test_unconfirmed_pr_cannot_be_featured_as_merged(self):
        with self.assertRaises(ValueError):
            build.build({}, {})

    def test_paging_preserves_status(self):
        def page(n, status):
            return dict(incomplete_results=False, total_count=2, items=[dict(
                user=dict(login=build.USER), number=n, pull_request=dict(merged_at=status),
                repository_url="https://api.github.com/repos/example/lib")])
        pages = iter([page(1, None), page(2, "2026-01-01")])
        result = build.public_prs(lambda _: next(pages))
        self.assertEqual(result, {("example/lib", 1): False, ("example/lib", 2): True})

    def test_every_image_is_generated_and_accessible(self):
        prs = {(org, number): True for org, number, _ in build.FIXES}
        prs[("unfamiliar-owner/" + "lib" * 30, 101)] = False
        files = build.build(prs, build.summarize(prs, repo_info))
        md = files.pop("README.md")
        self.assertEqual(set(re.findall(r'src(?:set)?="([^"]+)"', md)), set(files))
        self.assertEqual(md.count(' alt="'), md.count("<picture>"))
        for path, svg in files.items():
            node = ElementTree.fromstring(svg)
            self.assertTrue(node.get("aria-label"), path)
            if "hero" in path:
                self.assertNotIn("lib" * 30, svg)
                self.assertIn("prefers-reduced-motion", svg)

    def test_counts_use_compact_notation(self):
        self.assertEqual([design.compact(n) for n in [0, 901, 1200, 22000, 1250000]],
                         ["0", "901", "1.2k", "22k", "1.25M"])
