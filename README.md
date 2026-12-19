# Vajra AI — Modular Local Security Suite (`v0.2.4`)

Vajra AI is a lightweight, local-first Windows cybersecurity auditing and orchestration suite built with Python. It combines deterministic security checks, unsupervised ML anomaly detection, deception traps, and automated reporting inside a single CLI console.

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