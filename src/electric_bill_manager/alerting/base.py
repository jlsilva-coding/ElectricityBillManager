from __future__ import annotations

from typing import Protocol

from electric_bill_manager.domain.models import AlertMessage


class AlertSink(Protocol):
    def send(self, message: AlertMessage) -> None:
        """Send an alert to the user."""
