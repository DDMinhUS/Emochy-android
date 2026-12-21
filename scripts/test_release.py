import unittest
import contextlib
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import patch
import release
from release import code, increment, make_plan


class VersionAllocation(unittest.TestCase):
    def test_migration_from_installed_stable_and_nightly(self):
        releases = [dict(tag_name="emochy-10.4.1"), dict(tag_name="emochy-nightly-10.4.1.1")]
        stable, nightly = make_plan(releases, "10.4.1.1", "both", "abc", "1")["include"]
        self.assertEqual((stable["version"], nightly["version"]), ("10.4.2", "10.4.2.1"))
        self.assertGreater(stable["code"], 91)
        self.assertGreater(nightly["code"], stable["code"])

    def test_stable_advances_beyond_previously_published_nightly(self):
        plan = make_plan([dict(tag_name="emochy-nightly-10.4.7.1")], "10.4.1.1", "stable", "abc", "2")
        self.assertEqual(plan["include"][0]["version"], "10.4.8")
        self.assertGreater(plan["include"][0]["code"], code((10, 4, 7), True))

    def test_partial_publish_rerun_reuses_the_same_version(self):
        releases = [dict(tag_name="emochy-10.4.2", body="<!-- emochy-run:12 -->")]
        plan = make_plan(releases, "10.4.1.1", "both", "abc", "12")
        self.assertEqual([p["version"] for p in plan["include"]], ["10.4.2", "10.4.2.1"])

    def test_explicit_source_bump_and_unrelated_tags(self):
        plan = make_plan([dict(tag_name="unrelated-99.0.0"), dict(tag_name="emochy-10.4.2")], "11.0.0", "stable", "abc", "3")
        self.assertEqual(plan["include"][0]["version"], "11.0.0")

    def test_version_codes_increase_at_rollovers(self):
        for old in [(10, 4, 999), (10, 99, 999), (10, 4, 2)]:
            self.assertGreater(code(increment(old), False), code(old, True))
        with self.assertRaises(ValueError):
            code((210, 0, 0), True)

    def test_publish_recovery_keeps_original_build_commit_and_plan(self):
        original = make_plan([], "10.4.2", "both", "built-commit", "123")
        run = dict(path=".github/workflows/emochy-release.yml", status="completed",
                   head_repository=dict(full_name="DDMinhUS/Emochy-android"), head_sha="built-commit")
        with tempfile.TemporaryDirectory() as temporary, contextlib.chdir(temporary):
            Path("release-plan.json").write_text(json.dumps(original))
            with patch.dict(os.environ, GITHUB_REPOSITORY="DDMinhUS/Emochy-android", GITHUB_OUTPUT="output.txt"):
                with patch.object(release, "gh", side_effect=[json.dumps(run), ""]):
                    release.recover("123")
            self.assertEqual(json.loads(Path("release-plan.json").read_text()), original)
            self.assertIn("matrix=", Path("output.txt").read_text())

    def test_publish_recovery_rejects_foreign_repository(self):
        run = dict(path=".github/workflows/emochy-release.yml", status="completed",
                   head_repository=dict(full_name="someone/another-repo"))
        with patch.dict(os.environ, GITHUB_REPOSITORY="DDMinhUS/Emochy-android"):
            with patch.object(release, "gh", return_value=json.dumps(run)):
                with self.assertRaises(RuntimeError):
                    release.recover("123")


if __name__ == "__main__":
    unittest.main()
