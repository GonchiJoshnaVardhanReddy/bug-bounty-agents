"""
Bug Bounty AI System - Configuration
"""
import os

# Load .env file if exists
env_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip())

# LM Studio API Configuration
LM_STUDIO_BASE_URL = os.getenv("LM_STUDIO_URL", "http://localhost:1234/v1")
LM_STUDIO_MODEL = os.getenv("LM_STUDIO_MODEL", "local-model")

# Agent Ports
RECON_AGENT_PORT = 8001
VULNSCANNER_AGENT_PORT = 8002
REPORTER_AGENT_PORT = 8003

# N8N Configuration
N8N_WEBHOOK_BASE = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook")

# Human Approval Settings
REQUIRE_APPROVAL_FOR = [
    "sqlmap",
    "exploit",
    "payload",
    "injection",
    "auth_bypass",
    "brute_force",
]

# Passive tools (no approval needed)
PASSIVE_TOOLS = [
    "subfinder",
    "nmap",
    "whatweb",
    "httpx",
    "nuclei_passive",
    "waybackurls",
    "gau",
]

# Report Output Directory
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# WSL Distribution Name (legacy - now using SSH)
WSL_DISTRO = os.getenv("WSL_DISTRO", "kali-linux")

# Kali VM SSH Configuration
KALI_SSH_HOST = os.getenv("KALI_SSH_HOST", "10.246.53.71")
KALI_SSH_PORT = int(os.getenv("KALI_SSH_PORT", "22"))
KALI_SSH_USER = os.getenv("KALI_SSH_USER", "kali")
KALI_SSH_KEY = os.getenv("KALI_SSH_KEY", "")  # Path to private key, or empty for password
KALI_SSH_PASSWORD = os.getenv("KALI_SSH_PASSWORD", "") or "kali"  # Fallback for testing

# Execution Mode: "ssh" or "wsl"
EXEC_MODE = os.getenv("EXEC_MODE", "ssh")
