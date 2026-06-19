from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from electric_bill_manager.domain.models import LastAlert


class JsonStateStore:
    def __init__(self, path: Path) -> None:
        self._path = path

    def get_last_alert(self) -> LastAlert | None:
        if not self._path.exists():
            return None

        data = json.loads(self._path.read_text(encoding="utf-8"))
        alert = data.get("last_alert")
        if alert is None:
            return None

        return LastAlert(
            offer_id=alert["offer_id"],
            offer_total_eur=float(alert["offer_total_eur"]),
            savings_eur=float(alert["savings_eur"]),
            alerted_at=datetime.fromisoformat(alert["alerted_at"]),
        )

    def save_last_alert(self, alert: LastAlert) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "last_alert": {
                "offer_id": alert.offer_id,
                "offer_total_eur": alert.offer_total_eur,
                "savings_eur": alert.savings_eur,
                "alerted_at": alert.alerted_at.isoformat(),
            }
        }
        self._path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
