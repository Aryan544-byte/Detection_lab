# Detection Engineering Lab

A full-stack, enterprise-grade Detection Engineering and Threat Hunting laboratory built with Docker Compose. This lab is designed to ingest, process, and analyze network and system logs to detect malicious behaviors using custom Sigma rules.

## 🏗️ Architecture

The lab consists of several interconnected containers:
1. **Suricata (NIDS):** Inspects network traffic and generates alerts, flow logs, and protocol-specific metadata (DNS, HTTP, TLS).
2. **Syslog-ng:** Acts as the central log aggregator for system and authentication logs (`auth.log`, `kern.log`, etc.).
3. **Splunk:** The core SIEM. It ingests logs from Suricata (`eve.json`) and Syslog-ng (`ssh.log`) into dedicated indexes for searching and dashboarding.
4. **MISP (Malware Information Sharing Platform):** A threat intelligence platform integrated via Redis and MySQL, used for storing and sharing IoCs (Indicators of Compromise).

## 🚀 Getting Started

To spin up the entire lab environment:

```bash
docker compose up -d
```

### Accessing the Web Interfaces
*   **Splunk:** `http://localhost:8000` (Credentials: `admin` / `admin1234!`)
![Splunk Alerts Dashboard](images/splunk_alerts.png)

*   **MISP:** `https://localhost`
![MISP Threat Intelligence](images/misp_dashboard.png)

## 🛡️ Detection Capabilities (Sigma Rules)

This project contains **12 custom Sigma rules** located in the `sigma-rules/` directory, mapped to specific MITRE ATT&CK techniques:

**Network Detections (Suricata):**
*   `port_scan.yml` (T1046) - Nmap SYN Scans
*   `dns_onion_gateway.yml` (T1090.003) - Tor2Web Gateway Resolution
*   `http_payload_download.yml` (T1105) - `.sh`/`.elf` File Downloads
*   `reverse_shell_port.yml` (T1059.004) - Outbound connections to ports 4444, 9999
*   `cleartext_ftp_login.yml` (T1040) - Unencrypted FTP Auth
*   `suspicious_user_agent.yml` (T1071.001) - Automated CLI HTTP Agents

**System Detections (Syslog-ng):**
*   `ssh_bruteforce.yml` (T1110.001) - General SSH Brute Force
*   `ssh_invalid_user_spray.yml` (T1110.003) - SSH Password Spraying
*   `ssh_root_login.yml` (T1078.003) - Successful Root Login
*   `cron_persistence.yml` (T1053.003) - Malicious Cron Job Creation
*   `kernel_module_load.yml` (T1014) - Kernel Module/Rootkit Loading
*   `kernel_promiscuous_mode.yml` (T1040) - Network Sniffer Detection

## ⚔️ Simulating Attacks

A Python script is included to automatically generate noise and trigger these rules:

```bash
python3 attack_simulation.py
```
This script will launch port scans, malicious DNS queries, and SSH brute-forcing attempts against the lab's monitored interface.

## 📊 Splunk Dashboards

You can import the pre-built XML dashboard found in `dashboards/overview_dashboard.xml` directly into Splunk to visualize the simulated attacks and track the most frequently triggered rules.

---
*Created by Aryan Singh*
