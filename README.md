# Bug Bounty AI Agent System

A multi-agent AI system for automated bug bounty hunting with human-in-the-loop approval for high-risk actions.

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Components](#components)
4. [Setup Guide](#setup-guide)
5. [Configuration](#configuration)
6. [Usage](#usage)
7. [Security Tools](#security-tools)
8. [Human Approval Gate](#human-approval-gate)
9. [API Reference](#api-reference)
10. [N8N Integration](#n8n-integration)
11. [Troubleshooting](#troubleshooting)

---

## Overview

This system automates bug bounty reconnaissance and vulnerability scanning using AI agents powered by LM Studio. It connects to a Kali Linux VM via SSH to execute security tools, with a human approval gate for high-risk exploitation actions.

### Key Features

- **3 Specialized AI Agents**: Recon, VulnScanner, Reporter
- **Human Approval Gate**: Blocks dangerous actions until human review
- **LM Studio Integration**: Local LLM for AI reasoning
- **Kali Linux Tools**: Full security toolkit via SSH
- **N8N Orchestration**: Visual workflow automation
- **Web-based Approval UI**: Easy approval/denial interface

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         N8N ORCHESTRATOR                        │
│                    (Visual Workflow Engine)                     │
└─────────────────────────┬───────────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
          ▼               ▼               ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   RECON AGENT   │ │ VULNSCANNER     │ │ REPORTER AGENT  │
│   Port 8001     │ │ AGENT Port 8002 │ │   Port 8003     │
│                 │ │                 │ │                 │
│ • Subdomains    │ │ • Vuln Scanning │ │ • Report Gen    │
│ • Port Scanning │ │ • SQLi Testing  │ │ • Markdown/PDF  │
│ • Fingerprint   │ │ • CVE Detection │ │ • Severity      │
└────────┬────────┘ └────────┬────────┘ └────────┬────────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │
                             ▼
              ┌──────────────────────────┐
              │       MCP SERVER         │
              │       Port 8000          │
              │                          │
              │  • Tool Execution        │
              │  • Approval Gate         │
              │  • SSH to Kali VM        │
              └────────────┬─────────────┘
                           │
         ┌─────────────────┴─────────────────┐
         │                                   │
         ▼                                   ▼
┌─────────────────┐               ┌─────────────────┐
│   LM STUDIO     │               │   KALI LINUX    │
│   Port 1234     │               │   VirtualBox    │
│                 │               │   10.246.53.71  │
│ • Local LLM     │               │                 │
│ • Tool Calling  │               │ • nmap          │
│ • Reasoning     │               │ • subfinder     │
└─────────────────┘               │ • nuclei        │
                                  │ • sqlmap        │
                                  │ • httpx         │
                                  │ • gobuster      │
                                  └─────────────────┘
```

---

## Components

### 1. MCP Server (Port 8000)

The Model Context Protocol server that:
- Exposes security tools as callable functions
- Manages the human approval gate
- Executes commands via SSH to Kali VM
- Handles tool results and errors

**File**: `mcp/server.py`

### 2. Recon Agent (Port 8001)

Specialized in reconnaissance:
- Subdomain enumeration (subfinder)
- Port scanning (nmap)
- HTTP probing (httpx)
- Technology fingerprinting

**File**: `agents/recon_agent.py`

### 3. VulnScanner Agent (Port 8002)

Specialized in vulnerability detection:
- Nuclei vulnerability scanning
- SQL injection testing (requires approval)
- CVE detection
- Security misconfiguration detection

**File**: `agents/vulnscanner_agent.py`

### 4. Reporter Agent (Port 8003)

Specialized in report generation:
- Markdown report creation
- Severity classification
- Reproduction steps
- Remediation recommendations

**File**: `agents/reporter_agent.py`

### 5. Base Agent

Common functionality for all agents:
- LM Studio API integration
- Tool calling interface
- HTTP server handling
- MCP communication

**File**: `agents/base_agent.py`

---

## Setup Guide

### Prerequisites

1. **Python 3.10+** on Windows
2. **LM Studio** for local LLM inference
3. **Kali Linux VM** in VirtualBox with SSH enabled
4. **N8N** (optional) for workflow orchestration

### Step 1: Clone/Download Project

```
C:\Users\gonch\Desktop\AI (CLI)\Copilot\AI\bug-bounty-agents\
```

### Step 2: Install Python Dependencies

```cmd
cd bug-bounty-agents
py -m pip install -r requirements.txt
```

### Step 3: Configure Kali VM

1. Start your Kali Linux VM in VirtualBox
2. Ensure network is set to **Bridged Adapter**
3. Enable SSH:
   ```bash
   sudo systemctl start ssh
   sudo systemctl enable ssh
   ```
4. Get IP address: `hostname -I`
5. Update `config/settings.py` with your VM's IP

### Step 4: Install Security Tools in Kali

```bash
sudo apt update
sudo apt install -y subfinder nuclei httpx-toolkit sqlmap nmap gobuster
```

### Step 5: Start LM Studio

1. Open LM Studio
2. Load a model (e.g., Mistral, Llama)
3. Start server on port 1234

### Step 6: Start the Agents

```cmd
py run_all.py
```

---

## Configuration

### config/settings.py

| Variable | Default | Description |
|----------|---------|-------------|
| `LM_STUDIO_BASE_URL` | http://localhost:1234/v1 | LM Studio API endpoint |
| `LM_STUDIO_MODEL` | local-model | Model name in LM Studio |
| `KALI_SSH_HOST` | 10.246.53.71 | Kali VM IP address |
| `KALI_SSH_PORT` | 22 | SSH port |
| `KALI_SSH_USER` | kali | SSH username |
| `KALI_SSH_PASSWORD` | kali | SSH password |
| `EXEC_MODE` | ssh | Execution mode: "ssh" or "wsl" |

### config/.env

For sensitive values, create a `.env` file:

```
KALI_SSH_PASSWORD=your_password
LM_STUDIO_MODEL=mistral-7b
```

---

## Usage

### Starting the System

```cmd
py run_all.py
```

This starts:
- MCP Server on port 8000
- Recon Agent on port 8001
- VulnScanner Agent on port 8002
- Reporter Agent on port 8003

### Manual Tool Execution

```bash
# Test SSH connection
curl -X POST http://localhost:8000/test

# Run nmap scan
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -d '{"tool":"run_nmap","parameters":{"target":"scanme.nmap.org","ports":"22,80,443"}}'

# Run subfinder
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -d '{"tool":"run_subfinder","parameters":{"domain":"example.com"}}'
```

### Using Agents (with LM Studio)

```bash
# Ask Recon Agent to scan a target
curl -X POST http://localhost:8001/task \
  -H "Content-Type: application/json" \
  -d '{"task":"Perform reconnaissance on hackerone.com"}'

# Ask VulnScanner to find vulnerabilities
curl -X POST http://localhost:8002/task \
  -H "Content-Type: application/json" \
  -d '{"task":"Scan https://example.com for vulnerabilities"}'

# Generate a report
curl -X POST http://localhost:8003/task \
  -H "Content-Type: application/json" \
  -d '{"task":"Generate a report for the SQL injection found on login.php"}'
```

---

## Security Tools

### Available Tools

| Tool | Command | Description | Approval Required |
|------|---------|-------------|-------------------|
| **subfinder** | `run_subfinder` | Subdomain enumeration | No |
| **nmap** | `run_nmap` | Port scanning | No |
| **nuclei** | `run_nuclei` | Vulnerability scanning | No |
| **httpx** | `run_httpx` | HTTP probing | No |
| **sqlmap** | `run_sqlmap` | SQL injection testing | **YES** |

### Tool Parameters

**run_subfinder**
```json
{"domain": "example.com"}
```

**run_nmap**
```json
{"target": "192.168.1.1", "ports": "22,80,443,8080"}
```

**run_nuclei**
```json
{"target": "https://example.com", "templates": "cves/"}
```

**run_sqlmap**
```json
{"url": "http://example.com/page.php?id=1", "data": ""}
```

---

## Human Approval Gate

### How It Works

1. Agent requests a high-risk action (e.g., sqlmap)
2. MCP Server blocks the action and returns `pending_approval`
3. Human reviews the action in the Approval UI
4. Human approves or denies
5. If approved, action executes

### Actions Requiring Approval

- `sqlmap` - SQL injection testing
- `exploit` - Any exploitation attempt
- `payload` - Payload injection
- `auth_bypass` - Authentication bypass
- `brute_force` - Credential attacks

### Approval UI

Open `tools/approval_ui.html` in a browser to:
- View pending approvals
- See tool parameters
- Approve or deny actions

### API Endpoints

```bash
# Check pending approvals
curl http://localhost:8000/pending

# Grant approval
curl -X POST http://localhost:8000/approval/grant \
  -H "Content-Type: application/json" \
  -d '{"approval_id":"run_sqlmap_123456"}'

# Check approval status
curl -X POST http://localhost:8000/approval/check \
  -H "Content-Type: application/json" \
  -d '{"approval_id":"run_sqlmap_123456"}'
```

---

## API Reference

### MCP Server (Port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/test` | POST | Test SSH connection |
| `/pending` | GET | List pending approvals |
| `/tools/list` | POST | List available tools |
| `/tools/call` | POST | Execute a tool |
| `/approval/check` | POST | Check approval status |
| `/approval/grant` | POST | Grant approval |

### Agent Endpoints (Ports 8001-8003)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/task` | POST | Execute a task with AI |

### Task Request Format

```json
{
  "task": "Description of what to do",
  "context": {
    "previous_results": {},
    "target": "example.com"
  }
}
```

---

## N8N Integration

### Importing the Workflow

1. Open N8N (http://localhost:5678)
2. Go to Workflows → Import
3. Import `workflows/n8n_pipeline.json`

### Workflow Structure

```
Webhook Trigger → Recon Agent → VulnScanner → [Approval Gate] → Reporter → Output
```

### Starting a Scan via N8N

```bash
curl -X POST http://localhost:5678/webhook/start-scan \
  -H "Content-Type: application/json" \
  -d '{"target":"example.com"}'
```

---

## Troubleshooting

### SSH Connection Failed

```
Error: Unable to connect to port 22
```

**Solution**:
1. Ensure Kali VM is running
2. Check VM network is Bridged
3. Verify SSH is running: `sudo systemctl status ssh`
4. Check IP address: `hostname -I`

### LM Studio Not Responding

```
Error: Connection refused on port 1234
```

**Solution**:
1. Open LM Studio
2. Load a model
3. Click "Start Server"
4. Verify: `curl http://localhost:1234/v1/models`

### Tool Not Found

```
Error: zsh: command not found: subfinder
```

**Solution**:
```bash
sudo apt update
sudo apt install subfinder nuclei httpx-toolkit
```

### Approval Stuck

**Solution**:
1. Open `tools/approval_ui.html`
2. Click "Refresh"
3. Approve or deny pending actions

---

## Project Structure

```
bug-bounty-agents/
├── agents/
│   ├── __init__.py
│   ├── base_agent.py      # Common agent functionality
│   ├── recon_agent.py     # Reconnaissance agent
│   ├── vulnscanner_agent.py  # Vulnerability scanner
│   └── reporter_agent.py  # Report generator
├── config/
│   ├── __init__.py
│   ├── .env               # Sensitive configuration
│   └── settings.py        # Main configuration
├── mcp/
│   ├── __init__.py
│   └── server.py          # MCP server with tools
├── tools/
│   └── approval_ui.html   # Human approval interface
├── workflows/
│   └── n8n_pipeline.json  # N8N workflow template
├── reports/               # Generated reports
├── requirements.txt       # Python dependencies
├── run_all.py            # Main launcher
└── README.md             # This file
```

---

## Security Considerations

⚠️ **Important**: This tool is for authorized security testing only.

- Only test systems you have permission to test
- Use on bug bounty programs with proper scope
- Never store credentials in code (use .env)
- Review all actions before approving
- Keep the approval gate enabled for exploitation tools

---

## License

For educational and authorized security testing purposes only.
