# Vajra AI (`v0.4.0`) — Practical User Guide

Yeh guide simple bhasha mein batati hai ki **Vajra AI** kya karta hai, rozana kaise use karein, aur kisi ko 3 minute mein live demo kaise dein.

---

## 1. 30-Second Intro (Kisi Ko Kaise Samjhao)

> "Vajra AI ek local Windows cybersecurity toolkit hai jo maine Python mein banaya hai. Jaise gadi ki servicing ke liye diagnostic scanner hota hai, waise hi yeh laptop ke open ports, startup apps, firewall rules, DNS/hosts hijack, scheduled tasks, services, aur suspicious running processes ko read-only scan karta hai, `0–100` security score deta hai, aur ek dark-mode HTML dashboard banata hai. Saath hi yeh GitHub par code push karne se pehle API keys aur passwords leak hone se rokta hai."

---

## 2. Launch Kaise Karein

```powershell
# Unified CLI console kholo (Options 1–34)
python vajra.py

# Ya seedha automated full scan chalao
python run_all.py

# Automated health / smoke test verify karo
python eval/smoke_test.py
```

---

## 3. 34 Options Ko Sirf 4 Groups Mein Yaad Rakho

| Group | Kaam | Main Options |
| :--- | :--- | :--- |
| **1. Daily Checkup & Dashboard** | 1-click scan, `0–100` score, trend history, desktop alerts, HTML dashboard, aur JSON/CSV export | **21** (Full Scan), **22** (Dashboard), **10** (Health Report), **26** (Export) |
| **2. Malware & Persistence Hunter** | Read-only system audit (kuch modify ya delete nahi karta) | **24** (Defender/UAC), **25** (SMB/445), **28** (Process), **29** (Hosts), **30** (DNS), **31** (Scheduled Task), **32** (Local Admins), **33** (Firewall Rules), **34** (Services) |
| **3. AI & Coding Safety** | Prompt injection/DLP detect karna, sensitive data mask karna, code scan, aur Git commit par secret block | **11** (Prompt/DLP Shield), **27** (Data Redactor), **12** (Code Scan), **20** (Web Audit), **23** (Auto-Patcher) |
| **4. Network, Trap & Identity** | Live network monitoring, ML anomaly detection, decoy canary traps, aur password/config check | **1–3** (NetPulse), **4–6** (Ports/Firewall), **7–9** (Startup/FIM/Canary), **15–19** (Password/Cloud/ML/L3) |

---

## 4. Real-Life Workflows (Kab Kya Chalana Hai)

### A. Hafte Mein 1 Baar (Regular System Checkup)
1. `python vajra.py` kholo → **Option `21`** (`run_all.py`) chalao.
   - Yeh 6 stages khud chalata hai: `health_report.py`, `hybrid_verdict.py`, `ai_analyst.py`, `benchmark.py`, `score_tracker.py`, aur `alert_notify.py`.
2. **Option `22`** (`dashboard_gen.py`) chalao → browser mein dark-mode HTML dashboard, score history, aur active alerts dekh lo.
3. Optional: **Option `26`** se JSON/CSV report export kar sakte ho.

### B. Jab PC Ajeeb Lage Ya Koi Unknown File Run Ho Jaye
`python vajra.py` mein yeh read-only checks ek-ek karke chalao:
- **Option `28`** (`recon/process_audit.py`) — Kya koi process `Temp`, `Downloads`, ya `Public` folder se chal raha hai?
- **Option `31`** (`kavach/sched_audit.py`) — Kya koi suspicious scheduled task bana hai?
- **Option `29`** (`kavach/hosts_audit.py`) & **Option `30`** (`recon/dns_audit.py`) — Kya `hosts` file ya DNS hijack hua hai?
- **Option `34`** (`kavach/services_audit.py`) — Kya koi unknown service ya unquoted path hai?

### C. Jab Koi Log, Config Ya Code Online Share Karna Ho
- **Option `27`** (`guard/redact.py`) chalao → email, phone, API keys, aur passwords mask karke ek safe `.redacted` copy banata hai (original file untouched rehti hai).
- **Option `11`** (`guard/prompt_shield.py`) — kisi prompt ya text ko AI mein dalne se pehle risk score (`SAFE` / `WARN` / `BLOCK`) check karo.
- **Git Pre-Commit Hook** (ek baar enable karo):
  ```powershell
  python guard/install_hook.py
  ```
  Iske baad har `git commit` par `guard/staged_scan.py` apne aap staged changes scan karega aur secret milne par commit block kar dega. (`--status` aur `--remove` bhi supported hain.)

### D. Alert Drill (Check Karo Notifications Kaam Kar Rahi Hain Ya Nahi)
```powershell
python alert_notify.py --test   # Fake alert fire karke verify karo
python alert_notify.py --clear  # Drill ke turant baad log clean karo
```

### E. Kisi Friend / Client Ka Laptop Audit Karna Ho (Read-Only)
1. **Option `24`** — Defender Real-Time Protection & UAC ON hai ya nahi.
2. **Option `32`** — Koi unauthorized extra account Local `Administrators` group mein toh nahi.
3. **Option `33`** — Koi risky Inbound Allow firewall rule (`Public`/`Any` profile ya high-risk ports) toh nahi.
4. **Option `34`** — Koi suspicious third-party service ya unquoted binary path toh nahi.

---

## 5. Kisi Ko 3-Minute Live Demo Kaise Dein

1. **Reliability dikhao:** `python eval/smoke_test.py` chalao (saare core modules aur self-tests seconds mein pass hote hain).
2. **Core product dikhao:** `python vajra.py` → **Option `21`** (Full Scan) → **Option `22`** (HTML Dashboard browser mein kholo).
3. **AI / DevSecOps safety dikhao:** `python guard/prompt_shield.py --test` aur `python guard/redact.py --test` chala kar dikhao ki fake secrets aur prompt injection kaise detect/mask hote hain.

---

## 6. Safety & Scope Rules
- Audit modules read-only hain: yeh bina permission ke files, services, tasks, ya firewall rules delete nahi karte.
- Private logs (`*.jsonl`), baselines (`*_baseline.json`), aur generated reports (`reports/`) `.gitignore` ke through local rehte hain.
- Active/web checks sirf `localhost` ya explicitly authorized systems ke liye use karein (IT Act 2000 compliance).