import unittest

from multiversal_agent.github_client import InvalidRepoURL, RepoInfo, parse_repo_url


class URLTests(unittest.TestCase):
    def test_urls_validas(self):
        cases = {
            "https://github.com/dono/repo": ("dono", "repo"),
            "https://www.github.com/dono/repo.git": ("dono", "repo"),
            "https://github.com/dono/repo/tree/main": ("dono", "repo"),
            "http://github.com/dono/repo/": ("dono", "repo"),
            "https://github.com/dono/repo.git/": ("dono", "repo"),
        }
        for url, expected in cases.items():
            with self.subTest(url=url):
                self.assertEqual(parse_repo_url(url), expected)

    def test_urls_invalidas(self):
        invalid = [
            "https://gitlab.com/dono/repo",
            "dono/repo",
            "file:///tmp/repo",
            "git@github.com:dono/repo.git",
            "https://github.com/dono/../../etc",
            "",
        ]
        for url in invalid:
            with self.subTest(url=url):
                with self.assertRaises(InvalidRepoURL):
                    parse_repo_url(url)

    def test_clone_url_nunca_contem_token(self):
        info = RepoInfo(
            owner="dono",
            name="repo",
            full_name="dono/repo",
            default_branch="main",
            description="",
            private=True,
            url="https://github.com/dono/repo",
        )
        self.assertEqual(info.clone_url, "https://github.com/dono/repo.git")
        self.assertNotIn("@", info.clone_url)


if __name__ == "__main__":
    unittest.main()
