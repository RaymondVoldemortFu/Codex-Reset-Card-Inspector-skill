from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skill" / "scripts" / "inspect_reset_cards.py"
SPEC = importlib.util.spec_from_file_location("inspect_reset_cards", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TimestampTests(unittest.TestCase):
    def test_timestamp_record_keeps_unix_and_utc(self) -> None:
        record = MODULE.timestamp_record(0)
        self.assertIsNotNone(record)
        assert record is not None
        self.assertEqual(record["unix"], 0)
        self.assertEqual(record["utc"], "1970-01-01T00:00:00+00:00")

    def test_invalid_timestamp_returns_none(self) -> None:
        self.assertIsNone(MODULE.timestamp_record(None))
        self.assertIsNone(MODULE.timestamp_record("1785527777"))


class SanitizationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.expires_at = 1785527777
        self.expires_date = MODULE.timestamp_record(self.expires_at)["local_date"]
        self.result = {
            "rateLimits": {
                "planType": "plus",
                "primary": {
                    "usedPercent": 42,
                    "resetsAt": 1785902986,
                },
                "secondary": None,
            },
            "rateLimitResetCredits": {
                "availableCount": 1,
                "credits": [
                    {
                        "id": "secret-opaque-id",
                        "title": "Full reset",
                        "description": "Example",
                        "status": "available",
                        "resetType": "codexRateLimits",
                        "grantedAt": 1782935777,
                        "expiresAt": self.expires_at,
                    }
                ],
            },
        }

    def test_filters_by_local_date(self) -> None:
        sanitized = MODULE.sanitize(self.result, self.expires_date)
        self.assertEqual(len(sanitized["matching_cards"]), 1)
        self.assertEqual(
            sanitized["matching_cards"][0]["expires_at"]["unix"],
            self.expires_at,
        )

    def test_nonmatching_date_returns_no_cards(self) -> None:
        sanitized = MODULE.sanitize(self.result, "2000-01-01")
        self.assertEqual(sanitized["matching_cards"], [])

    def test_opaque_id_is_not_emitted(self) -> None:
        sanitized = MODULE.sanitize(self.result, None)
        self.assertNotIn("secret-opaque-id", repr(sanitized))
        self.assertNotIn("id", sanitized["matching_cards"][0])

    def test_count_without_details_is_explicit(self) -> None:
        result = {
            "rateLimits": {},
            "rateLimitResetCredits": {
                "availableCount": 2,
                "credits": None,
            },
        }
        sanitized = MODULE.sanitize(result, None)
        self.assertEqual(sanitized["reset_cards_available"], 2)
        self.assertFalse(sanitized["card_details_returned"])
        self.assertEqual(sanitized["matching_cards"], [])


if __name__ == "__main__":
    unittest.main()

