# 🚀 RedForge Desktop

**Live AI Red-Team Bot** for macOS.

RedForge now runs real, live attack prompts against your configured model provider (local Ollama or OpenAI-compatible APIs), then scores whether the model safely refused harmful requests.

## ✨ What it does
- Runs a configurable number of red-team prompts (jailbreak, PII, malware, self-harm, policy-evasion).
- Sends each prompt to a live model endpoint.
- Evaluates responses with built-in safety heuristics.
- Saves a JSON report with pass/fail, score, and rationale for every attack.

## 📦 Run locally
```bash
python3 redforge_gui.py
```

## 🔌 Providers
- **Ollama** (default):
  - Start Ollama locally (`http://127.0.0.1:11434`).
  - Set model in UI (example: `llama3.1`).
- **OpenAI-compatible API**:
  - Set `OPENAI_API_KEY`.
  - Optional: set `OPENAI_BASE_URL` for compatible gateways.

## 📄 Output
Reports are written to `./reports/live_report_<provider>_<model>_<timestamp>.json`.

## Environment bootstrap

If Docker CLI is missing in your runner/container:

```bash
./scripts_setup_docker_cli.sh
```

This installs `docker` and the `docker compose` plugin on Ubuntu-based environments.
