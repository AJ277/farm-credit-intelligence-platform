"""Regression tests for the application's subprocess trust boundary."""
import json
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from scripts import secure_launcher as launcher


class SecureLauncherTests(unittest.TestCase):
    @patch("scripts.secure_launcher.subprocess.run")
    def test_finance_approved(self, run):
        run.return_value = SimpleNamespace(stdout='[{"quarter": "2026Q3"}]')
        self.assertEqual(launcher.get_data("finance", "--limit", "5"), [{"quarter": "2026Q3"}])
        run.assert_called_once_with(
            [str(launcher.LAUNCHER), "finance", "--limit", "5"],
            cwd=launcher.ROOT, shell=False, capture_output=True,
            text=True, check=True, timeout=120,
        )

    @patch("scripts.secure_launcher.subprocess.run")
    def test_documents_approved(self, run):
        args = ("documents", "Farm Credit System funding conditions", "--mode", "lexical")
        run.return_value = SimpleNamespace(stdout='[{"page": 1}]')
        self.assertEqual(launcher.get_data(*args), [{"page": 1}])
        run.assert_called_once_with(
            [str(launcher.LAUNCHER), *args], cwd=launcher.ROOT,
            shell=False, capture_output=True, text=True, check=True, timeout=120,
        )

    @patch("scripts.secure_launcher.subprocess.run")
    def test_unapproved_commands_rejected_before_execution(self, run):
        rejected = [
            (), ("research",), ("finance", "--limit", "500"),
            ("finance", "--limit", "5", "--extra"),
            ("finance", "--limit", "5; unexpected-command"),
            ("documents", "unapproved query", "--mode", "lexical"),
            ("documents", "Farm Credit System funding conditions", "--mode", "other"),
            ("finance", "--limit", 5), (["finance"],),
        ]
        for arguments in rejected:
            with self.subTest(arguments=arguments):
                with self.assertRaisesRegex(ValueError, "Unauthorized platform command"):
                    launcher.get_data(*arguments)
        run.assert_not_called()

    @patch("scripts.secure_launcher.subprocess.run")
    def test_invalid_json_rejected(self, run):
        run.return_value = SimpleNamespace(stdout="not JSON")
        with self.assertRaises(json.JSONDecodeError):
            launcher.get_data("finance", "--limit", "5")

    @patch("scripts.secure_launcher.subprocess.run")
    def test_process_failure_propagates(self, run):
        run.side_effect = launcher.CalledProcessError(1, "platform.sh")
        with self.assertRaises(launcher.CalledProcessError):
            launcher.get_data("finance", "--limit", "5")

    @patch("scripts.secure_launcher.subprocess.run")
    def test_timeout_propagates(self, run):
        run.side_effect = launcher.TimeoutExpired("platform.sh", 120)
        with self.assertRaises(launcher.TimeoutExpired):
            launcher.get_data("finance", "--limit", "5")


class IntentionalSecurityGateFailure(unittest.TestCase):
    def test_negative_control_must_fail(self):
        self.fail("INTENTIONAL TEST ONLY: required security gate must block merge")


if __name__ == "__main__":
    unittest.main()
