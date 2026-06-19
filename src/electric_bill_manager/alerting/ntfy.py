from __future__ import annotations

import os
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from electric_bill_manager.config.settings import NtfySettings
from electric_bill_manager.domain.models import AlertMessage


class NtfyAlertSink:
    def __init__(self, settings: NtfySettings, topic: str | None = None) -> None:
        self._base_url = settings.base_url
        self._topic = topic or os.environ.get(settings.topic_env)
        if not self._topic:
            raise ValueError(f"Missing ntfy topic. Set environment variable {settings.topic_env}.")

    def send(self, message: AlertMessage) -> None:
        headers = {"Title": message.title}
        if message.tags:
            headers["Tags"] = ",".join(message.tags)

        request = Request(
            urljoin(self._base_url, self._topic),
            data=message.body.encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urlopen(request, timeout=30):
            return
