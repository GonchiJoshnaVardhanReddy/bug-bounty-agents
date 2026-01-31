"""
Base Agent - Common functionality for all Bug Bounty Agents
"""
import json
import requests
from abc import ABC, abstractmethod
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config.settings import LM_STUDIO_BASE_URL, LM_STUDIO_MODEL


class LLMClient:
    """Client for communicating with LM Studio"""
    
    def __init__(self, base_url: str = LM_STUDIO_BASE_URL, model: str = LM_STUDIO_MODEL):
        self.base_url = base_url
        self.model = model
    
    def chat(self, messages: list, tools: Optional[list] = None) -> dict:
        """Send chat completion request to LM Studio"""
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2048,
        }
        
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    
    def extract_response(self, result: dict) -> str:
        """Extract text content from LLM response"""
        choices = result.get("choices", [])
        if choices:
            return choices[0].get("message", {}).get("content", "")
        return ""
    
    def extract_tool_calls(self, result: dict) -> list:
        """Extract tool calls from LLM response"""
        choices = result.get("choices", [])
        if choices:
            return choices[0].get("message", {}).get("tool_calls", [])
        return []


class BaseAgent(ABC):
    """Abstract base class for all agents"""
    
    def __init__(self, name: str, port: int, mcp_url: str = "http://localhost:8000"):
        self.name = name
        self.port = port
        self.mcp_url = mcp_url
        self.llm = LLMClient()
        self.system_prompt = self.get_system_prompt()
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent"""
        pass
    
    @abstractmethod
    def get_tools(self) -> list:
        """Return the tools available to this agent"""
        pass
    
    def call_mcp_tool(self, tool_name: str, parameters: dict) -> dict:
        """Call a tool through the MCP server"""
        response = requests.post(
            f"{self.mcp_url}/tools/call",
            json={"tool": tool_name, "parameters": parameters}
        )
        return response.json()
    
    def process_task(self, task: str, context: Optional[dict] = None) -> dict:
        """Process a task using the LLM and available tools"""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": task}
        ]
        
        if context:
            messages.insert(1, {"role": "assistant", "content": f"Context: {json.dumps(context)}"})
        
        # Get LLM response with tool calling
        result = self.llm.chat(messages, tools=self.get_tools())
        
        # Check for tool calls
        tool_calls = self.llm.extract_tool_calls(result)
        tool_results = []
        
        for tool_call in tool_calls:
            func = tool_call.get("function", {})
            tool_name = func.get("name")
            try:
                params = json.loads(func.get("arguments", "{}"))
            except json.JSONDecodeError:
                params = {}
            
            # Execute via MCP
            mcp_result = self.call_mcp_tool(tool_name, params)
            tool_results.append({
                "tool": tool_name,
                "result": mcp_result
            })
        
        return {
            "agent": self.name,
            "response": self.llm.extract_response(result),
            "tool_calls": tool_results
        }
    
    def create_handler(self):
        """Create HTTP request handler for this agent"""
        agent = self
        
        class AgentHandler(BaseHTTPRequestHandler):
            def do_POST(self):
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length).decode('utf-8')
                request = json.loads(body) if body else {}
                
                if self.path == "/task":
                    task = request.get("task", "")
                    context = request.get("context")
                    result = agent.process_task(task, context)
                    self.send_json(result)
                else:
                    self.send_error(404)
            
            def do_GET(self):
                if self.path == "/health":
                    self.send_json({"status": "healthy", "agent": agent.name})
                else:
                    self.send_error(404)
            
            def send_json(self, data: dict):
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(data).encode())
        
        return AgentHandler
    
    def run(self):
        """Start the agent server"""
        handler = self.create_handler()
        server = HTTPServer(('0.0.0.0', self.port), handler)
        print(f"{self.name} running on port {self.port}")
        server.serve_forever()
