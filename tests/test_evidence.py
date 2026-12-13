from unittest.mock import patch
import unittest
from oss_evidence_kit.github import GitHubClient, GitHubError
from oss_evidence_kit.models import RepoRef

class TestEvidenceSources(unittest.TestCase):
    def _fetch(self, kind, endpoint):
        repo = "/repos/example/project"
        if endpoint == repo:
            return {"stargazers_count": 2}
        if "/releases?" in endpoint:
            if kind == "unavailable":
                raise GitHubError("sample upstream error")
            if kind == "malformed":
                return {"message": "unexpected object"}
        return []

    def test_verified_empty_releases_are_zero(self):
        with patch.object(GitHubClient, "_get", side_effect=lambda ep: self._fetch("empty", ep)):
            self.assertEqual(GitHubClient().snapshot(RepoRef("example", "project")).recent_releases, 0)

    def test_unavailable_is_not_zero(self):
        with patch.object(GitHubClient, "_get", side_effect=lambda ep: self._fetch("unavailable", ep)):
            with self.assertRaisesRegex(GitHubError, "Cannot verify releases"):
                GitHubClient().snapshot(RepoRef("example", "project"))

    def test_malformed_is_not_zero(self):
        with patch.object(GitHubClient, "_get", side_effect=lambda ep: self._fetch("malformed", ep)):
            with self.assertRaisesRegex(GitHubError, "Unexpected GitHub response for releases"):
                GitHubClient().snapshot(RepoRef("example", "project"))

if __name__ == "__main__":
    unittest.main()
