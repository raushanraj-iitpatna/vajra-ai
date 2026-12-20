# Vajra AI — Modular Local Security Suite (`v0.3.2`)

Vajra AI is a lightweight, local-first Windows cybersecurity auditing and automation suite built with Python. It combines deterministic endpoint checks, unsupervised ML anomaly detection, deception traps, score trend tracking, desktop alerts, JSON/CSV exports, prompt/DLP shielding, data redaction, and a dark-mode HTML dashboard inside a single CLI console.

## Architecture (8 Core Engines + 3-Layer Pipeline)

- **L1 Sensors (Deterministic Rules):** `NetPulse`, `Recon`, `Kavach`, `Chakravyuh`, `Vajra Guard`, `Astra`, `Identity`, `Cloud`
- **L2 ML / Analysis:** `Isolation Forest` anomaly detection + Hybrid L1/L2 consensus verdict
- **L3 Auto-Analyst:** Offline-ready executive verdict generator with optional local Ollama LLM bridge

## Quick Start

```powershell
# Install lightweight dependency for ML anomaly detection
pip install scikit-learn

# Launch the unified console
python vajra.py

# Or run the full 6-stage automated pipeline directly
python run_all.py

# Run the unified smoke test suite (syntax + Guard self-tests + JSON integrity)
python eval/smoke_test.py

# Test desktop alerts & dashboard red alert box safely
python alert_notify.py --test
python alert_notify.py --clear