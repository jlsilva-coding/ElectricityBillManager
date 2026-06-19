from __future__ import annotations

import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

from electric_bill_manager.domain.models import LastAlert
from electric_bill_manager.state.json_file import JsonStateStore


class JsonStateStoreTests(unittest.TestCase):
    def test_round_trips_last_alert(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            store = JsonStateStore(Path(temp_dir) / "state.json")
            store.save_last_alert(LastAlert("offer-1", 10.5, 3.25, datetime.now(UTC)))

            loaded = store.get_last_alert()

        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.offer_id, "offer-1")
        self.assertEqual(loaded.offer_total_eur, 10.5)


if __name__ == "__main__":
    unittest.main()
