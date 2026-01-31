"""
MCP Server - Model Context Protocol Server for Bug Bounty Agents
Exposes tools that LLMs can call to perform security operations
"""
import json
import subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config.settings import (
    REQUIRE_APPROVAL_FOR, WSL_DISTRO, 
    KALI_SSH_HOST, KALI_SSH_PORT, KALI_SSH_USER, KALI_SSH_KEY, KALI_SSH_PASSWORD,
    EXEC_MODE
)


class MCPRequestHandler(BaseHTTPRequestHandler):
    """Handles MCP protocol requests"""
    
    pending_approvals: dict = {}
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        request = json.loads(body) if body else {}
        
        if self.path == "/tools/list":
            self.send_json_response(self.list_tools())
        elif self.path == "/tools/call":
            result = self.call_tool(request)
            self.send_json_response(result)
        elif self.path == "/test":
            # Quick SSH test
            self.send_json_response(self.test_ssh())
        elif self.path == "/approval/check":
            self.send_json_response(self.check_approval(request))
        elif self.path == "/approval/grant":
            self.send_json_response(self.grant_approval(request))
        else:
            self.send_error(404)
    
    def test_ssh(self) -> dict:
        """Quick SSH connectivity test"""
        import paramiko
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            ssh.connect(KALI_SSH_HOST, port=KALI_SSH_PORT, username=KALI_SSH_USER, 
                       password=KALI_SSH_PASSWORD, timeout=10)
            stdin, stdout, stderr = ssh.exec_command('echo SSH_OK && whoami', timeout=10)
            output = stdout.read().decode()
            ssh.close()
            return {"status": "connected", "output": output, "user": KALI_SSH_USER, "host": KALI_SSH_HOST}
        except Exception as e:
            return {"status": "error", "error": str(e), "user": KALI_SSH_USER, "host": KALI_SSH_HOST}
    
    def do_GET(self):
        if self.path == "/health":
            self.send_json_response({"status": "healthy"})
        elif self.path == "/pending":
            self.send_json_response({"pending": list(self.pending_approvals.keys())})
        else:
            self.send_error(404)
    
    def send_json_response(self, data: dict):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def list_tools(self) -> dict:
        """Return available MCP tools"""
        return {
            "tools": [
                {
                    "name": "run_subfinder",
                    "description": "Find subdomains for a target domain",
                    "parameters": {"domain": "string"},
                    "requires_approval": False
                },
                {
                    "name": "run_nmap",
                    "description": "Scan ports on a target",
                    "parameters": {"target": "string", "ports": "string"},
                    "requires_approval": False
                },
                {
                    "name": "run_nuclei",
                    "description": "Run nuclei vulnerability scanner",
                    "parameters": {"target": "string", "templates": "string"},
                    "requires_approval": False
                },
                {
                    "name": "run_sqlmap",
                    "description": "SQL injection testing (REQUIRES APPROVAL)",
                    "parameters": {"url": "string", "data": "string"},
                    "requires_approval": True
                },
                {
                    "name": "run_httpx",
                    "description": "HTTP probing and fingerprinting",
                    "parameters": {"targets_file": "string"},
                    "requires_approval": False
                },
            ]
        }
    
    def call_tool(self, request: dict) -> dict:
        """Execute a tool with approval gate"""
        tool_name = request.get("tool")
        params = request.get("parameters", {})
        
        # Check if approval needed
        needs_approval = any(term in tool_name.lower() for term in REQUIRE_APPROVAL_FOR)
        
        if needs_approval:
            approval_id = f"{tool_name}_{hash(json.dumps(params))}"
            if approval_id not in self.pending_approvals:
                self.pending_approvals[approval_id] = {
                    "tool": tool_name,
                    "params": params,
                    "approved": False
                }
                return {
                    "status": "pending_approval",
                    "approval_id": approval_id,
                    "message": f"Action '{tool_name}' requires human approval. Approval ID: {approval_id}"
                }
            elif not self.pending_approvals[approval_id]["approved"]:
                return {"status": "waiting", "message": "Still waiting for approval"}
        
        # Execute the tool
        result = self.execute_tool(tool_name, params)
        return {"status": "success", "result": result}
    
    def execute_tool(self, tool_name: str, params: dict) -> str:
        """Execute tool via SSH (VirtualBox) or WSL"""
        ports = params.get('ports', '22,80,443')
        tool_commands = {
            "run_subfinder": f"subfinder -d {params.get('domain', '')} -silent",
            "run_nmap": f"nmap -Pn -p{ports} {params.get('target', '')}",
            "run_nuclei": f"nuclei -u {params.get('target', '')} -t {params.get('templates', 'cves/')}",
            "run_httpx": f"httpx -l {params.get('targets_file', '')} -silent",
            "run_sqlmap": f"sqlmap -u \"{params.get('url', '')}\" --batch --level=1",
        }
        
        cmd = tool_commands.get(tool_name)
        if not cmd:
            return f"Unknown tool: {tool_name}"
        
        try:
            if EXEC_MODE == "ssh":
                return self.execute_via_ssh(cmd)
            else:
                return self.execute_via_wsl(cmd)
        except Exception as e:
            return f"Error executing tool: {str(e)}"
    
    def execute_via_ssh(self, cmd: str) -> str:
        """Execute command via SSH to Kali VM"""
        import paramiko
        
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            connect_args = {
                "hostname": KALI_SSH_HOST,
                "port": KALI_SSH_PORT,
                "username": KALI_SSH_USER,
                "timeout": 30
            }
            
            if KALI_SSH_KEY:
                connect_args["key_filename"] = KALI_SSH_KEY
            elif KALI_SSH_PASSWORD:
                connect_args["password"] = KALI_SSH_PASSWORD
            else:
                # Try SSH agent
                connect_args["allow_agent"] = True
            
            ssh.connect(**connect_args)
            stdin, stdout, stderr = ssh.exec_command(cmd, timeout=300)
            output = stdout.read().decode('utf-8')
            error = stderr.read().decode('utf-8')
            ssh.close()
            
            return output if output else error
        except paramiko.AuthenticationException:
            return "SSH Authentication failed. Set KALI_SSH_PASSWORD or KALI_SSH_KEY env var."
        except paramiko.SSHException as e:
            return f"SSH error: {str(e)}"
        except Exception as e:
            return f"Connection error: {str(e)}"
    
    def execute_via_wsl(self, cmd: str) -> str:
        """Execute command via WSL"""
        try:
            result = subprocess.run(
                ["wsl", "-d", WSL_DISTRO, "--", "bash", "-c", cmd],
                capture_output=True,
                text=True,
                timeout=300
            )
            return result.stdout or result.stderr
        except subprocess.TimeoutExpired:
            return "Command timed out after 5 minutes"
    
    def check_approval(self, request: dict) -> dict:
        approval_id = request.get("approval_id")
        if approval_id in self.pending_approvals:
            return self.pending_approvals[approval_id]
        return {"status": "not_found"}
    
    def grant_approval(self, request: dict) -> dict:
        approval_id = request.get("approval_id")
        if approval_id in self.pending_approvals:
            self.pending_approvals[approval_id]["approved"] = True
            return {"status": "approved"}
        return {"status": "not_found"}


def run_mcp_server(port: int = 8000):
    server = HTTPServer(('0.0.0.0', port), MCPRequestHandler)
    print(f"MCP Server running on port {port}")
    server.serve_forever()


if __name__ == "__main__":
    run_mcp_server()
