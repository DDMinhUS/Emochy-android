import unittest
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


if __name__ == "__main__":
    unittest.main()
