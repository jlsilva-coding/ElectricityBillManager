# Electricity Bill Manager

Electricity Bill Manager is a lightweight Python job that checks electricity
offers periodically and alerts the user when a better contract is found.

The first supported comparison engine is the
[ERSE simulator](https://simulador.precos.erse.pt/eletricidade/). The first
supported alert sink is [ntfy.sh](https://ntfy.sh/).

## Architecture

The app is intentionally small and modular:

- `comparison`: adapters that fetch and normalize offers, such as ERSE.
- `alerting`: adapters that notify the user, such as ntfy or console output.
- `state`: persistence for alert history and deduplication.
- `app`: orchestration and alert policy decisions.
- `domain`: stable models shared across adapters.

Each adapter has a small base interface so future implementations can be added
without changing the core job flow.

## Setup

This project is configured for `uv`.

```powershell
uv sync --dev
Copy-Item config.example.json config.json
```

Edit `config.json` with your current contract and consumption profile.

For ntfy alerts, set the topic environment variable referenced by the config:

```powershell
$env:DEFAULT_NEW_ELECTRICITY_DEAL_TOPIC = "your-topic"
```

## Run

```powershell
uv run electric-bill-manager --config config.json
```

For a local dry run without notifications, set `"alert_sink": "console"` in
`config.json`.

The job runs once and exits. Use cron, systemd timers, Task Scheduler, Docker,
or a future Lambda/EventBridge setup to run it periodically.

## Roadmap

- Add the tiagofelicia spreadsheet as a second comparison engine.
- Add email as a second alert sink.
- Add Docker packaging.
- Add an optional configuration website later, backed by the same config model.

