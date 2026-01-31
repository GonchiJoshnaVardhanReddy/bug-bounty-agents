"""
Launcher script - Starts all agents and the MCP server
"""
import subprocess
import sys
import time
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    processes = []
    
    try:
        # Start MCP Server
        print("Starting MCP Server on port 8000...")
        mcp = subprocess.Popen(
            [sys.executable, os.path.join(SCRIPT_DIR, "mcp", "server.py")],
            cwd=SCRIPT_DIR
        )
        processes.append(("MCP Server", mcp))
        time.sleep(1)
        
        # Start Agents
        agents = [
            ("Recon Agent", os.path.join(SCRIPT_DIR, "agents", "recon_agent.py")),
            ("VulnScanner Agent", os.path.join(SCRIPT_DIR, "agents", "vulnscanner_agent.py")),
            ("Reporter Agent", os.path.join(SCRIPT_DIR, "agents", "reporter_agent.py")),
        ]
        
        for name, path in agents:
            print(f"Starting {name}...")
            proc = subprocess.Popen([sys.executable, path], cwd=SCRIPT_DIR)
            processes.append((name, proc))
            time.sleep(0.5)
        
        print("\n" + "="*50)
        print("All agents started!")
        print("="*50)
        print("\nEndpoints:")
        print("  MCP Server:       http://localhost:8000")
        print("  Recon Agent:      http://localhost:8001")
        print("  VulnScanner:      http://localhost:8002")
        print("  Reporter Agent:   http://localhost:8003")
        print("\nPress Ctrl+C to stop all agents...")
        
        # Wait for processes
        while True:
            time.sleep(1)
            for name, proc in processes:
                if proc.poll() is not None:
                    print(f"{name} exited with code {proc.returncode}")
    
    except KeyboardInterrupt:
        print("\nShutting down all agents...")
        for name, proc in processes:
            proc.terminate()
            print(f"  Stopped {name}")
        print("Done.")


if __name__ == "__main__":
    main()
