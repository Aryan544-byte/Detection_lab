# Detection Engineering Lab

[![Sigma Rule Validation](https://github.com/Aryan544-byte/Detection_lab/actions/workflows/sigma-validate.yml/badge.svg)](https://github.com/Aryan544-byte/Detection_lab/actions/workflows/sigma-validate.yml)
![MITRE ATT&CK](https://img.shields.io/badge/MITRE%20ATT%26CK-v14-orange)
![Docker Compose](https://img.shields.io/badge/Docker%20Compose-v2-blue)
![Splunk](https://img.shields.io/badge/SIEM-Splunk-black)
![Suricata](https://img.shields.io/badge/NIDS-Suricata-green)

A full-stack, enterprise-grade Detection Engineering and Threat Hunting laboratory built with Docker Compose. This lab ingests, processes, and correlates multi-source network and system telemetry to detect malicious adversary behaviors using custom Sigma rules compiled to Splunk SPL.

---

## 🏗️ Architecture & Telemetry Pipeline

```
               [ Host Network Traffic / Attacks ]
                               │
            ┌──────────────────┴──────────────────┐
            ▼                                     ▼
   ┌─────────────────┐                   ┌─────────────────┐
   │ Suricata (NIDS) │                   │    Syslog-ng    │
   │  Flow, DNS,     │                   │  Auth, SSH,     │
   │  HTTP, Alerts   │                   │  Kernel Logs    │
   └────────┬────────┘                   └────────┬────────┘
            │ eve.json                            │ *.log
            └──────────────────┬──────────────────┘
                               ▼
                      ┌─────────────────┐      Lookup Tables / IoCs
                      │  Splunk (SIEM)  │ ◄───────────────────────────┐
                      │  Indexes, Dash- │                             │
                      │  boards, Alerts │                    ┌─────────────────┐
                      └─────────────────┘                    │   MISP (TIP)    │
                                                             │ (MySQL + Redis) │
                                                             └─────────────────┘
```

The lab consists of five containerized services:
1. **Suricata (NIDS):** Inspects raw host network traffic and generates alerts, network flow records, and protocol-specific metadata (`eve.json` covering DNS, HTTP, TLS, and SSH).
2. **Syslog-ng:** Acts as the central host log aggregator, collecting and parsing Linux authentication and kernel events (`auth.log`, `ssh.log`, `system.log`).
3. **Splunk Enterprise (SIEM):** The central analytics engine. It continuously ingests logs from Suricata and Syslog-ng into dedicated indexes (`index=suricata`, `index=syslog`) for threat hunting, real-time alert correlation, and visual dashboarding.
4. **MISP (Malware Information Sharing Platform):** A dedicated Threat Intelligence Platform (TIP) supported by **MySQL** (relational event and attribute storage) and **Redis** (job queuing and caching). MISP serves as the repository for Indicators of Compromise (IoCs—malicious domains, hashes, IPs) that can be exported into Splunk lookup tables (`inputlookup`) to enrich detection pipelines.

---

## 🚀 Getting Started

### Prerequisites
- Docker Engine 24+ & Docker Compose v2+
- Python 3.10+ (for adversary emulation scripts)
- Tools: `nmap`, `dig`, `curl`, `hydra` (optional, for running attack simulations directly)

### Launching the Environment

```bash
# Clone the repository
git clone https://github.com/Aryan544-byte/Detection_lab.git
cd Detection_lab

# Start all containers in background
docker compose up -d
```

### Accessing the Web Interfaces

*   **Splunk Enterprise:** `http://localhost:8000` (Credentials: `admin` / `admin1234!`)
*   **MISP Platform:** `https://localhost` (Credentials: `admin@lab.local` / `MispAdmin1!`)

> [!WARNING]
> **Lab Environment Only — Change Default Credentials:**
> The default credentials specified above are provided strictly for local development and demonstration in an isolated sandbox. In any non-isolated, shared, or production environment, immediately change all default passwords, restrict host port bindings, and enable Multi-Factor Authentication (MFA).

### 🖥️ Security Operations & Threat Intelligence Dashboards

#### Splunk Enterprise — Detection Lab Overview & Incident Triage
![Splunk Alerts Dashboard](images/splunk_alerts.png)

#### MISP Platform — Threat Intelligence Repository & IoC Enrichment
![MISP Threat Intelligence](images/misp_dashboard.png)

---

## 🔄 Detection-as-Code CI/CD Pipeline

Detection rules are managed as code and validated via a **GitHub Actions** CI/CD pipeline ([.github/workflows/sigma-validate.yml](.github/workflows/sigma-validate.yml)).

Every commit or pull request modifying `sigma-rules/**` triggers automated testing:
1. **Linter & Schema Validation:** Runs `sigma check` with the official `sigma-cli` tool to verify YAML schema correctness, field naming integrity, condition syntax, and valid MITRE ATT&CK tactic/technique tagging.
2. **Splunk SPL Compilation:** Converts each Sigma YAML rule into target Splunk Search Processing Language (`sigma convert -t splunk --without-pipeline`) to ensure queries compile cleanly without backend syntax errors.
3. **Artifact Generation:** Concatenates compiled queries into `all_rules.spl` and uploads them as downloadable build artifacts with a 30-day retention period for automated deployment to Splunk saved searches.

---

## 🎯 MITRE ATT&CK Coverage Matrix

The lab includes **14 custom Sigma rules** covering **8 MITRE ATT&CK tactics** across the cyber kill chain (12 rules validated against live sensor emulation, 2 CI/CD-validated in telemetry backlog). Each rule is tracked across its detection engineering lifecycle:

| Rule Name | File | ATT&CK ID | Tactic | Log Source | Emulation / Verification Method | Validation Status |
|---|---|---|---|---|---|---|
| **Port Scan Detected** | [`port_scan.yml`](sigma-rules/port_scan.yml) | T1046 | Discovery | Suricata (`eve.json`) | Automated Sim (`nmap -sS`) | **Fired (True Positive)** |
| **DNS Onion Gateway** | [`dns_onion_gateway.yml`](sigma-rules/dns_onion_gateway.yml) | T1090.003 | Command & Control | Suricata (DNS) | Automated Sim (`dig *.onion.ws`) | **Fired (True Positive)** |
| **Payload Download** | [`http_payload_download.yml`](sigma-rules/http_payload_download.yml) | T1105 | Command & Control | Suricata (HTTP) | Automated Sim (`curl payload.sh`) | **Fired (True Positive)** |
| **Reverse Shell Port** | [`reverse_shell_port.yml`](sigma-rules/reverse_shell_port.yml) | T1571 / T1059.004 | Command & Control | Suricata (Flow) | Manual Flow Sim (Netcat listener) | **Fired (True Positive)** |
| **Suspicious User Agent** | [`suspicious_user_agent.yml`](sigma-rules/suspicious_user_agent.yml) | T1071.001 | Command & Control | Suricata (HTTP) | Automated Sim (CLI agent header) | **Fired (True Positive)** |
| **Cleartext FTP Auth** | [`cleartext_ftp_login.yml`](sigma-rules/cleartext_ftp_login.yml) | T1040 | Credential Access | Suricata (FTP) | CI/CD Validated & SPL Compiled | *Pending Flow Emulation* |
| **SSH Brute Force** | [`ssh_bruteforce.yml`](sigma-rules/ssh_bruteforce.yml) | T1110.001 | Credential Access | Syslog-ng (`ssh.log`) | Hydra Burst (Tuned: 5m window) | **Fired (Tuned: 80.8% FP Cut)** |
| **SSH User Spray** | [`ssh_invalid_user_spray.yml`](sigma-rules/ssh_invalid_user_spray.yml) | T1110.003 | Credential Access | Syslog-ng (`ssh.log`) | Automated Sim (Hydra user spray) | **Fired (True Positive)** |
| **SSH Root Login** | [`ssh_root_login.yml`](sigma-rules/ssh_root_login.yml) | T1078.003 | Initial Access | Syslog-ng (`ssh.log`) | Manual Host Sim (Root login attempt) | **Fired (True Positive)** |
| **Cron Persistence** | [`cron_persistence.yml`](sigma-rules/cron_persistence.yml) | T1053.003 | Persistence | Syslog-ng (`system.log`) | Manual Host Sim (Crontab edit) | **Fired (True Positive)** |
| **Kernel Module Load** | [`kernel_module_load.yml`](sigma-rules/kernel_module_load.yml) | T1547.006 / T1014 | Persistence / Defense Evasion | Syslog-ng (`system.log`) | Manual Host Sim (`modprobe / insmod`) | **Fired (True Positive)** |
| **Promiscuous Mode** | [`kernel_promiscuous_mode.yml`](sigma-rules/kernel_promiscuous_mode.yml) | T1040 | Credential Access / Discovery | Syslog-ng (`system.log`) | CI/CD Validated & SPL Compiled | *Telemetry Backlog* |
| **Internal SSH Pivot** | [`internal_ssh_lateral_movement.yml`](sigma-rules/internal_ssh_lateral_movement.yml) | T1021.004 | Lateral Movement | Suricata (Flow) | Automated Sim (RFC1918 internal SSH) | **Fired (True Positive)** |
| **Data Exfiltration** | [`data_exfiltration_large_transfer.yml`](sigma-rules/data_exfiltration_large_transfer.yml) | T1048.003 / T1567 | Exfiltration | Suricata (HTTP) | Automated Sim (HTTP POST staging) | **Fired (True Positive)** |

> **Detection Lifecycle Note:** 
> *   **Automated Sim:** Telemetry generated dynamically via [`attack_simulation.py`](attack_simulation.py).
> *   **Tuned:** Rule required empirical noise analysis to prevent single-event alert fatigue.
> *   **CI/CD Validated:** Syntactically verified and converted to SPL via GitHub Actions pipeline; live sensor emulation queued in engineering backlog.

---

## ⚖️ ATT&CK Mapping Rationale & Technical Defensibility

When mapping detection rules to MITRE ATT&CK, detection engineers must balance the **telemetry vantage point** (what the sensor sees) with the **adversary's operational intent** (the tactical goal). Two mappings in this lab illustrate this distinction:

### 1. Reverse Shell Port: T1571 vs T1059.004
*   **Rule:** [`reverse_shell_port.yml`](sigma-rules/reverse_shell_port.yml)
*   **Primary Mapping:** **T1571 (Non-Standard Port — Command and Control)**
*   **Secondary Mapping:** **T1059.004 (Unix Shell — Execution)**
*   **Engineering Rationale:** Suricata inspects network layer metadata (`dest_port IN [4444, 9999, 1337, 31337, 666]`). At the network boundary, the sensor cannot directly inspect the host process table or verify that a `bash`/`sh` shell was spawned. Therefore, from a strict telemetry vantage point, the activity is transport over a non-standard port (T1571). However, because these ports are default listeners for tools like Netcat, Metasploit, and Nishang reverse shells, T1059.004 is maintained as secondary operational context.

### 2. Kernel Module Loading: T1547.006 vs T1014
*   **Rule:** [`kernel_module_load.yml`](sigma-rules/kernel_module_load.yml)
*   **Primary Mapping:** **T1547.006 (Boot or Logon Autostart Execution: Kernel Modules and Extensions — Persistence / Privilege Escalation)**
*   **Secondary Mapping:** **T1014 (Rootkit — Defense Evasion)**
*   **Engineering Rationale:** Syslog-ng monitors `kern.log` for events matching `loading module`. When an attacker executes `insmod` or `modprobe`, the underlying operating system mechanism is registering a kernel module to execute code in Ring 0 upon boot or runtime, which MITRE classifies under T1547.006. While malicious LKMs frequently function as rootkits to hide processes and files (T1014), the log entry specifically flags the module registration mechanism rather than the evasion effect. Tagging both provides full visibility across persistence and evasion.

---

## 📉 Tuning Case Study: 80% False-Positive Reduction

A common pitfall in detection engineering is writing detection rules that trigger on single failed events, generating alert fatigue. In this lab, [`ssh_bruteforce.yml`](sigma-rules/ssh_bruteforce.yml) was subjected to empirical testing and tuning against adversarial simulations.

### The Baseline Problem (Untuned Rule)
The initial rule matched any single authentication failure:
```yaml
detection:
  selection:
    message|contains: 'Failed password'
  condition: selection
```
*Compiled SPL:* `message="*Failed password*"`

To benchmark rule resilience against operational noise, an empirical benchmark suite was run via `attack_simulation.py --benchmark`. The benchmark generated:
- Benign user typo noise: **42 events** (isolated single authentication failures from internal users and services).
- Adversary brute-force simulation (Hydra T1110.001): **10 attack bursts** (True Positives, rapid repeated attempts).
- **Total Alerts Generated:** **52 alerts**
- **False-Positive Rate:** **80.8%**

### The Tuned Solution (SIEM Aggregation & Thresholding)
To eliminate single-attempt noise while retaining 100% detection of automated brute-force attacks, the Splunk SPL was tuned to aggregate authentication failures by source IP and target user over a **5-minute sliding window**, alerting only when failures exceed a threshold of **>= 5 attempts**:

```spl
index="syslog" "Failed password"
| rex "Failed password for (?:invalid user )?(?<user>\S+) from (?<src_ip>\d+\.\d+\.\d+\.\d+)"
| fillnull value="unknown_source" src_ip
| stats count min(_time) as first_seen max(_time) as last_seen values(user) as targeted_users by src_ip
| where count >= 5
```

### Empirical Results

| Metric | Baseline (Untuned) | Tuned (Threshold >= 5 in 5m) | Impact |
|---|---|---|---|
| **Legitimate Typo Alerts (FP)** | 42 | 0 | **100% noise eliminated** |
| **True Brute Force Alerts (TP)** | 10 | 10 | **100% detection preserved** |
| **Total Alert Volume** | 52 | 10 | **80.8% reduction in alert volume** |
| **Analyst Signal-to-Noise** | Low (Alert Fatigue) | High (Actionable Incident) | **High-fidelity alerting** |

---

## ⚔️ Adversary Emulation & Simulation Suite

The lab includes an automated simulation script, [`attack_simulation.py`](attack_simulation.py), designed to generate realistic attack telemetry across all monitored layers. The script implements procedures modeled on [Atomic Red Team](https://github.com/redcanaryco/atomic-red-team) specifications:

```bash
# Execute the full attack simulation suite across all tactics
python3 attack_simulation.py

# Reproduce the empirical false-positive tuning benchmark live
python3 attack_simulation.py --benchmark
```

### Procedure Breakdown

1. **Simulated Technique — T1046 (Network Service Discovery):** Executes an Nmap SYN scan (`nmap -sS -p 1-1000`) against the monitored host to trigger Suricata scan detection.
2. **Simulated Technique — T1090.003 (C2 Proxy / Tor2Web):** Generates DNS queries targeting known Tor gateway infrastructure (`.onion.ws`, `tor2web.org`) to test DNS protocol logging.
3. **Simulated Technique — T1105 (Ingress Tool Transfer):** Attempts automated download of staged shell scripts (`payload.sh`) via `curl` to validate HTTP payload inspection.
4. **Simulated Technique — T1110.001 (SSH Brute Force):** Launches a multi-threaded dictionary attack via `hydra` targeting root and standard user accounts to validate threshold detection.
5. **Simulated Technique — T1021.004 (Remote Services: SSH Lateral Movement):** Simulates an internal SSH connection attempt between RFC1918 subnets (`192.168.64.0/24`) to trigger lateral movement flow rules.
6. **Simulated Technique — T1048.003 (Exfiltration Over Alternative Protocol):** Simulates data staging and outbound data transfer using high-volume HTTP POST requests to test web exfiltration detections.

---

## 📊 Splunk Dashboards

A pre-built XML dashboard is included in [`dashboards/overview_dashboard.xml`](dashboards/overview_dashboard.xml). Import this into Splunk to visualize:
- **Total Alerts (24h Single-Value Counter)**
- **Top Triggered Rules (Pie Chart distribution across tactics)**
- **Recent Security Alerts (Sortable incident table with Source IP, Destination IP, Category, and Severity)**

---

## 📄 License & Attribution

Created by **Aryan Singh** for Detection Engineering, SOC Analysis, and Threat Hunting research.
Released under the MIT License.
