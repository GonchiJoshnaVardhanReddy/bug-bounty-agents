"""
Recon Agent - Reconnaissance and Information Gathering
Handles: subdomain enumeration, port scanning, fingerprinting
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from agents.base_agent import BaseAgent
from config.settings import RECON_AGENT_PORT


class ReconAgent(BaseAgent):
    """Agent specialized in reconnaissance operations"""
    
    def __init__(self):
        super().__init__(
            name="ReconAgent",
            port=RECON_AGENT_PORT
        )
    
    def get_system_prompt(self) -> str:
        return """You are a reconnaissance specialist for bug bounty hunting.
Your job is to gather information about target domains and applications.

Available tools:
- run_subfinder: Find subdomains for a domain
- run_nmap: Scan ports on targets  
- run_httpx: Probe HTTP services and fingerprint technologies
- run_waybackurls: Get historical URLs from Wayback Machine

When given a target:
1. First enumerate subdomains with subfinder
2. Probe live hosts with httpx
3. Scan interesting ports with nmap
4. Collect historical URLs for interesting endpoints

Always organize findings clearly and pass relevant data to the next agent.
Focus on finding attack surface - admin panels, APIs, login pages, file uploads.

NEVER perform active exploitation - only passive reconnaissance."""
    
    def get_tools(self) -> list:
        return [
            {
                "type": "function",
                "function": {
                    "name": "run_subfinder",
                    "description": "Enumerate subdomains for a target domain",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "domain": {
                                "type": "string",
                                "description": "Target domain (e.g., example.com)"
                            }
                        },
                        "required": ["domain"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "run_nmap",
                    "description": "Scan ports on a target host",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target": {
                                "type": "string",
                                "description": "Target IP or hostname"
                            },
                            "ports": {
                                "type": "string",
                                "description": "Ports to scan (e.g., '80,443,8080' or '1-1000')"
                            }
                        },
                        "required": ["target"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "run_httpx",
                    "description": "Probe HTTP services and fingerprint technologies",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "targets_file": {
                                "type": "string",
                                "description": "Path to file containing target URLs"
                            }
                        },
                        "required": ["targets_file"]
                    }
                }
            }
        ]


if __name__ == "__main__":
    agent = ReconAgent()
    agent.run()
