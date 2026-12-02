from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]


class InstallSequenceTest(unittest.TestCase):
    def test_execution_uses_same_stateful_modules_as_shown_pages(self):
        settings = yaml.safe_load((ROOT / "src/etc/calamares/settings.conf").read_text())
        sequence = settings["sequence"]
        shown = [module for step in sequence for module in step.get("show", [])]
        executed = [module for step in sequence for module in step.get("exec", [])]
        # These view modules create jobs from their own Config, including the
        # password; a parallel widget module is a different, empty instance.
        for module, other in (("localeq", "locale"), ("keyboardq", "keyboard"),
                              ("usersq", "users"), ("partition", None)):
            with self.subTest(module=module):
                self.assertIn(module, shown)
                self.assertEqual(executed.count(module), 1)
                if other:
                    self.assertNotIn(other, executed)
        self.assertLess(executed.index("neurospreflight"), executed.index("partition"))
        self.assertLess(executed.index("neuroscleanup"), executed.index("usersq"))
        self.assertTrue(settings["prompt-install"])
        self.assertTrue(settings["disable-cancel-during-exec"])


if __name__ == "__main__":
    unittest.main()
