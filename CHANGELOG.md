# Changelog

All notable changes to **Vajra AI** are documented in this file.

## [v0.4.0] — 2026-12-20
### Added
- `kavach/services_audit.py`: Read-only non-Windows services auditor checking risky binary paths and unquoted service paths with spaces, with `--test` self-test (Option 34).
- Expanded `eval/smoke_test.py` (`v0.7`) to verify `admin_audit.py`, `firewall_rules_audit.py`, and `services_audit.py` syntax and self-tests in CI.

## [v0.3.9] — 2026-12-20
### Added
- `recon/firewall_rules_audit.py`: Read-only enabled inbound allow firewall rules auditor using bulk hashtable lookup, checking high-risk ports and overly broad `Any`/`Public` rules (Option 33).

## [v0.3.8] — 2026-12-20
### Added
- `identity/admin_audit.py`: Read-only local `Administrators` group auditor flagging unexpected extra admin accounts (Option 32).

## [v0.3.7] — 2026-12-20
### Added
- `kavach/sched_audit.py`: Read-only Windows Scheduled Task persistence auditor checking non-Microsoft active tasks for risky paths and suspicious command flags, with `--test` self-test (Option 31).
- Expanded `eval/smoke_test.py` (`v0.6`) to verify `kavach/sched_audit.py` syntax and self-test in CI.

## [v0.3.6] — 2026-12-20
### Added
- `recon/dns_audit.py`: Read-only IPv4 DNS server classifier and local DNS cache auditor with `--test` self-test (Option 30).
- Expanded `eval/smoke_test.py` (`v0.5`) to verify `recon/dns_audit.py` syntax and self-test in CI.

## [v0.3.5] — 2026-12-20
### Added
- `kavach/hosts_audit.py`: Read-only Windows `hosts` file hijack and local DNS tampering auditor with `--test` self-test (Option 29).
- Expanded `eval/smoke_test.py` (`v0.4`) to verify `kavach/hosts_audit.py` syntax and self-test in CI.

## [v0.3.4] — 2026-12-20
### Added
- `recon/process_audit.py`: Read-only running process and risky execution path auditor (`Temp`, `Downloads`, `Public`, `Recycle.Bin`) with `--test` self-test (Option 28).
- Expanded `eval/smoke_test.py` (`v0.3`) to verify `recon/process_audit.py` syntax and self-test in CI.

## [v0.3.3] — 2026-12-20
### Added
- `guard/staged_scan.py`: Shift-Left Git staged secret scanner blocking API keys, tokens, private keys, and hardcoded passwords before commit.
- `guard/install_hook.py`: Automated local `pre-commit` hook installer/manager (`--status`, `--remove`).
- Expanded `eval/smoke_test.py` (`v0.2`) to verify `staged_scan.py` and `install_hook.py` in CI.

## [v0.3.2] — 2026-12-20
### Added
- Upgraded `guard/prompt_shield.py` (`v0.2`) with stronger prompt injection, jailbreak, and DLP rules (`SAFE` / `WARN` / `BLOCK` scoring).
- `guard/redact.py`: Non-destructive PII/secret masker creating `.redacted` copies (Option 27).
- `eval/smoke_test.py`: Automated syntax, self-test, and JSON integrity verifier.
- `.github/workflows/smoke_test.yml`: GitHub Actions CI running on every push and pull request to `main`.

## [v0.3.1] — 2026-12-20
### Added
- `alert_notify.py` (`v0.2`): Added `--test` drill mode and `--clear` cleanup mode for desktop alerts.

## [v0.3.0] — 2026-12-20
### Added
- `export_report.py`: Structured JSON snapshot (`reports/vajra_snapshot.json`) and Excel-ready CSV history (`reports/vajra_history.csv`) exporter (Option 26).

## [v0.2.9] — 2026-12-20
### Added
- `recon/smb_audit.py`: Read-only Port 445, `LanmanServer`, SMBv1, and Firewall SMB rule auditor (Option 25).
- Recent Security Alerts card inside `dashboard_gen.py`.

## [v0.2.8] — 2026-12-20
### Added
- `alert_notify.py` (`v0.1`): Threshold/tamper logger (`reports/alerts.log`) and non-blocking Windows desktop notification (Stage 6 of `run_all.py`).
- Rolling score history & trend tracker (`score_tracker.py`) and dashboard history table.