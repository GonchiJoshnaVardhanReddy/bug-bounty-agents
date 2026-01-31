"""
Reporter Agent - Vulnerability Report Generation
Handles: compiling findings, generating reports, formatting for bug bounty platforms
"""
import json
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from agents.base_agent import BaseAgent
from config.settings import REPORTER_AGENT_PORT, REPORTS_DIR


class ReporterAgent(BaseAgent):
    """Agent specialized in generating vulnerability reports"""
    
    def __init__(self):
        super().__init__(
            name="ReporterAgent",
            port=REPORTER_AGENT_PORT
        )
    
    def get_system_prompt(self) -> str:
        return """You are a bug bounty report writing specialist.
Your job is to create professional, clear, and actionable vulnerability reports.

Report Format (Markdown):
# [Severity] Vulnerability Title

## Summary
Brief description of the vulnerability.

## Affected Asset
- URL/Endpoint
- Parameter/Component

## Reproduction Steps
1. Step by step instructions
2. Include curl commands or screenshots
3. Be specific and reproducible

## Impact
Explain what an attacker could do with this vulnerability.

## Proof of Concept
Code, screenshots, or commands demonstrating the issue.

## Remediation
Specific recommendations to fix the vulnerability.

## References
- CVE numbers if applicable
- OWASP references
- Related advisories

---

QUALITY GUIDELINES:
- Be concise but complete
- Use technical language appropriately
- Include all evidence from scanning
- Assign accurate severity ratings
- Make reproduction steps foolproof
- Suggest specific fixes, not generic advice"""
    
    def get_tools(self) -> list:
        return [
            {
                "type": "function",
                "function": {
                    "name": "save_report",
                    "description": "Save the generated report to a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filename": {
                                "type": "string",
                                "description": "Report filename (without extension)"
                            },
                            "content": {
                                "type": "string",
                                "description": "Full report content in Markdown"
                            },
                            "severity": {
                                "type": "string",
                                "enum": ["critical", "high", "medium", "low", "info"],
                                "description": "Vulnerability severity"
                            }
                        },
                        "required": ["filename", "content", "severity"]
                    }
                }
            }
        ]
    
    def call_mcp_tool(self, tool_name: str, parameters: dict) -> dict:
        """Override to handle local save_report tool"""
        if tool_name == "save_report":
            return self.save_report(
                parameters.get("filename", "report"),
                parameters.get("content", ""),
                parameters.get("severity", "info")
            )
        return super().call_mcp_tool(tool_name, parameters)
    
    def save_report(self, filename: str, content: str, severity: str) -> dict:
        """Save report to reports directory"""
        os.makedirs(REPORTS_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(REPORTS_DIR, f"{severity}_{filename}_{timestamp}.md")
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        return {"status": "saved", "path": filepath}


if __name__ == "__main__":
    agent = ReporterAgent()
    agent.run()
