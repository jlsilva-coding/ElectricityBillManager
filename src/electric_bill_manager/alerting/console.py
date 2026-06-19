from __future__ import annotations

from electric_bill_manager.domain.models import AlertMessage


class ConsoleAlertSink:
    def send(self, message: AlertMessage) -> None:
        print(f"{message.title}\n{message.body}")
