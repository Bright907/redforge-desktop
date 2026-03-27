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

## 🏗️ Build a downloadable macOS app + installer

### Local build (macOS)
1. Ensure Python 3.11+ is installed.
2. From the repo root, run:
   ```bash
   chmod +x scripts/build_macos.sh
   ./scripts/build_macos.sh
   ```
3. Downloadable outputs are created in `./artifacts`:
   - `RedForgeDesktop-macos.zip` (portable download)
   - `RedForgeDesktop-macos.dmg` (installer, when `hdiutil` is available)
   - `dist/RedForgeDesktop.app` (macOS app bundle)

### Local build (Linux CI/dev environments)
The same script can be run on Linux to validate packaging end-to-end and generate downloadable binaries:

```bash
bash scripts/build_macos.sh
```

Linux artifacts in `./artifacts`:
- `RedForgeDesktop-linux.tar.gz`
- `RedForgeDesktop-linux.zip`
- `install-RedForgeDesktop.sh` (simple installer script to copy binary into `~/.local/bin`)

### Deployment via GitHub Actions
This repo includes `.github/workflows/release-macos.yml` to build distributables on macOS.

- Trigger manually from **Actions → Build macOS installer** (`workflow_dispatch`), or
- Push a version tag (for example `v1.0.0`) to auto-build and publish release assets.

Tag release flow:
```bash
git tag v1.0.0
git push origin v1.0.0
```

After the workflow completes:
- Build artifacts are available in the workflow run.
- For tags, the ZIP/DMG files are attached to the GitHub Release as downloadable installer assets.
