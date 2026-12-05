"""Exercise the packaged reference solutions and verifiers with offline fixtures."""

import json
import runpy
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / "tasks"
SCENARIOS = {}
for config in ROOT.glob("*/task.toml"):
    task = tomllib.loads(config.read_text(encoding="utf-8"))
    if task.get("metadata", {}).get("portfolio_scope") == "regional-extension":
        SCENARIOS[config.parent.name] = config.parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_oracle(task, records, output):
    subprocess.run([sys.executable, task / "solution/solve.py", records, output], check=True)
    return read(output)


def run_verifier(task, submission, logs):
    subprocess.run([sys.executable, task / "tests/grade.py", submission, logs], check=True)
    reward = float((logs / "reward.txt").read_text(encoding="utf-8"))
    return reward, read(logs / "details.json")


class RegionalScenarios(unittest.TestCase):
    def test_oracle_and_verifier_agree(self):
        self.assertEqual(len(SCENARIOS), 10)
        for name, task in SCENARIOS.items():
            with self.subTest(task=name), tempfile.TemporaryDirectory() as tmp:
                submission = Path(tmp) / "actions.json"
                actions = run_oracle(task, task / "environment/evidence/records.json", submission)
                submission.write_text(json.dumps(actions[::-1]), encoding="utf-8")
                reward, details = run_verifier(task, submission, Path(tmp) / "logs")
                self.assertEqual(reward, 1.0, details)
                self.assertEqual(details["matched"], len(actions))

    def test_grading_errors_and_partial_credit(self):
        for name, task in SCENARIOS.items():
            with self.subTest(task=name):
                key = read(task / "tests/expected.json")
                grade = runpy.run_path(str(task / "tests/grade.py"))["grade"]
                actions = key["actions"]
                self.assertEqual(grade([], key)["reward"], 0)
                unknown = {"type": "send_external_email", "target": "buyer"}
                self.assertEqual(grade(actions + [unknown], key)["reward"], 0)
                for action in actions:
                    remaining = [other for other in actions if other != action]
                    omitted = grade(remaining, key)["reward"]
                    if action["type"] in key["critical_if_missing"]:
                        self.assertEqual(omitted, 0)
                    else:
                        self.assertAlmostEqual(omitted, 2 * len(remaining) / (len(remaining) + len(actions)))
                    score = grade(actions + [action], key)["reward"]
                    if action["type"] in key["critical_if_incorrect"]:
                        self.assertEqual(score, 0)
                        wrong = dict(action, target="unrelated-record")
                        self.assertEqual(grade(remaining + [wrong], key)["reward"], 0)
                    else:
                        self.assertAlmostEqual(score, 2 * len(actions) / (2 * len(actions) + 1))

    def test_invalid_submissions(self):
        task = SCENARIOS["allocate-regional-campaign-spend"]
        with tempfile.TemporaryDirectory() as tmp:
            submission = Path(tmp) / "actions.json"
            for bad in (None, "[", "{}", '[{"type":"a","type":"b","target":"x"}]',
                        '[{"type":"increase_budget","target":"c-den","delta_usd":true}]'):
                with self.subTest(submission=bad):
                    if bad is not None:
                        submission.write_text(bad, encoding="utf-8")
                    reward, details = run_verifier(task, submission, Path(tmp) / "logs")
                    self.assertEqual(reward, 0)
                    self.assertIn("error", details)

    def test_decisions_change_with_evidence(self):
        # Each replacement uses the fixture's own column definitions. Assert a
        # particular changed decision so an unrelated output change cannot pass.
        variants = {
            "allocate-regional-campaign-spend": (
                ("campaigns", 1, 3), 5, "increase_budget", "c-atl", {"delta_usd": 1400}),
            "audit-regional-lead-eligibility": (
                ("leads", 4, 4), "NC", "route", "l5", {"owner": "raleigh-ae"}),
            "monitor-branded-search-holdouts": (
                ("experiments", 0, "weeks", 0, 1), 26, "restore", "exp-bos", None),
            "reconcile-campaign-attribution": (
                ("touches", 1, 2), "2026-12-01", "report_bookings", "webinar-west",
                {"deals": 2, "booked_usd": 65000}),
            "reconcile-reseller-transfer-billing": (
                ("payments", 0, 3), "refunded", "hold_billing", "s1", {"invoice_usd": 4200}),
            "consolidate-regional-renewal": (
                ("completed_renewals", "summit-group"), 2, "counter", "q-consolidated", {"annual_usd": 20564}),
            "reconcile-territory-expansion-credit": (
                ("orders", 0, 1), "local", "credit", "den", {"commission_usd": 6000}),
            "route-eligible-offers-and-holds": (
                ("deals", 0, 5), "sale-exception", "cancel_send", "m1", None),
            "correct-national-earned-rate": (
                ("ledger", 2, 2), 0, "correct_notice", "q-dal", None),
            "repair-campaign-to-sales-handoffs": (
                ("handoff_receipts", 1, 1), "failed", "budget", "mountain", {"weekly_usd": 4000}),
        }
        self.assertEqual(variants.keys(), SCENARIOS.keys())
        for name, (path, value, kind, target, fields) in variants.items():
            task = SCENARIOS[name]
            with self.subTest(task=name), tempfile.TemporaryDirectory() as tmp:
                data = read(task / "environment/evidence/records.json")
                row = data
                for field in path[:-1]:
                    row = row[field]
                row[path[-1]] = value
                records = Path(tmp) / "records.json"
                records.write_text(json.dumps(data), encoding="utf-8")
                changed = run_oracle(task, records, Path(tmp) / "actions.json")
                matches = [a for a in changed if (a["type"], a["target"]) == (kind, target)]
                if fields is None:
                    self.assertEqual(matches, [])
                else:
                    self.assertEqual(len(matches), 1)
                    self.assertEqual({key: matches[0][key] for key in fields}, fields)
                key = read(task / "tests/expected.json")
                grade = runpy.run_path(str(task / "tests/grade.py"))["grade"]
                self.assertLess(grade(changed, key)["reward"], 1.0)


if __name__ == "__main__":
    unittest.main()
