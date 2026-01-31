"""
VulnScanner Agent - Vulnerability Detection and Testing
Handles: vulnerability scanning, security testing (with human approval for exploitation)
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from agents.base_agent import BaseAgent
from config.settings import VULNSCANNER_AGENT_PORT


class VulnScannerAgent(BaseAgent):
    """Agent specialized in vulnerability scanning and testing"""
    
    def __init__(self):
        super().__init__(
            name="VulnScannerAgent",
            port=VULNSCANNER_AGENT_PORT
        )
    
    def get_system_prompt(self) -> str:
        return """You are a vulnerability scanner specialist for bug bounty hunting.
Your job is to identify and verify security vulnerabilities in web applications.

Available tools:
- run_nuclei: Run nuclei scanner with various templates
- run_sqlmap: Test for SQL injection (REQUIRES HUMAN APPROVAL)

Workflow:
1. Analyze recon data received from ReconAgent
2. Run nuclei with appropriate templates based on technology stack
3. For interesting findings, propose deeper testing
4. If SQL injection testing is needed, it will require human approval

IMPORTANT RULES:
- Passive scanning (nuclei) does NOT require approval
- Active exploitation (sqlmap, payload injection) REQUIRES approval
- When approval is needed, clearly explain what you want to do and why
- Document all findings with severity ratings

Severity ratings:
- CRITICAL: RCE, Auth bypass, SQLi with data access
- HIGH: XSS (stored), SSRF, IDOR with PII
- MEDIUM: XSS (reflected), info disclosure
- LOW: Missing headers, verbose errors"""
    
    def get_tools(self) -> list:
        return [
            {
                "type": "function",
                "function": {
                    "name": "run_nuclei",
                    "description": "Run nuclei vulnerability scanner with templates",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target": {
                                "type": "string",
                                "description": "Target URL to scan"
                            },
                            "templates": {
                                "type": "string",
                                "description": "Template category (cves/, exposures/, vulnerabilities/, misconfiguration/)"
                            }
                        },
                        "required": ["target"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "run_sqlmap",
                    "description": "Test for SQL injection vulnerabilities. REQUIRES HUMAN APPROVAL.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "Target URL with parameters to test"
                            },
                            "data": {
                                "type": "string",
                                "description": "POST data if applicable"
                            }
                        },
                        "required": ["url"]
                    }
                }
            }
        ]


if __name__ == "__main__":
    agent = VulnScannerAgent()
    agent.run()
