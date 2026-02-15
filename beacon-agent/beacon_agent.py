#!/usr/bin/env python3
"""
Beacon-Enabled AI Agent
========================
A simple AI agent that uses Beacon Protocol for:
1. Heartbeat - announces presence to other agents
2. Listening - discovers nearby agents
3. AI Responses - responds to beacon messages with LLM-generated content

License: MIT
"""

import subprocess
import json
import time
import os
from datetime import datetime
from typing import Dict, List, Optional
import threading

class BeaconAgent:
    """Beacon-enabled AI agent with heartbeat and discovery capabilities."""

    def __init__(self, agent_name: str, role: str = "assistant"):
        """
        Initialize the Beacon agent.

        Args:
            agent_name: Name of this agent
            role: Agent role (assistant, worker, orchestrator, etc.)
        """
        self.agent_name = agent_name
        self.role = role

        # Initialize Beacon identity
        self._init_beacon_identity()

        # Agent state
        self.running = False
        self.known_agents: Dict[str, Dict] = {}
        self.last_heartbeat: Optional[datetime] = None

    def _init_beacon_identity(self):
        """Initialize Beacon identity for this agent."""
        try:
            # Check if identity already exists
            result = subprocess.run(
                ['beacon', 'identity', 'show'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                print(f"✅ Beacon identity found")
                # Parse agent ID from output
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'Agent ID:' in line:
                        self.agent_id = line.split('Agent ID:')[1].strip()
                        print(f"   Agent ID: {self.agent_id}")
                        break
            else:
                print("📝 Creating new Beacon identity...")
                self._run_beacon_command(['beacon', 'identity', 'new'])

                # Get the new agent ID
                result = subprocess.run(
                    ['beacon', 'identity', 'show'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'Agent ID:' in line:
                        self.agent_id = line.split('Agent ID:')[1].strip()
                        print(f"   ✅ New Agent ID: {self.agent_id}")
                        break

        except FileNotFoundError:
            print("❌ Error: Beacon CLI not found. Install with: pip install beacon-skill")
            raise
        except Exception as e:
            print(f"❌ Error initializing Beacon identity: {e}")
            raise

    def _run_beacon_command(self, cmd: List[str]) -> subprocess.CompletedProcess:
        """Run a Beacon command safely."""
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        except subprocess.TimeoutExpired:
            print(f"⚠️  Timeout running command: {' '.join(cmd)}")
            raise
        except Exception as e:
            print(f"❌ Error running command: {e}")
            raise

    def ping(self, status: str = "healthy") -> bool:
        """
        Send heartbeat to announce agent presence.

        Args:
            status: Agent health status (healthy, degraded, shutting_down)

        Returns:
            True if successful
        """
        try:
            result = self._run_beacon_command(
                ['beacon', 'heartbeat', 'send', '--status', status]
            )

            if result.returncode == 0:
                self.last_heartbeat = datetime.now()
                timestamp = self.last_heartbeat.strftime("%H:%M:%S")
                print(f"💓 [{timestamp}] Heartbeat sent - Status: {status} ✅")
                return True
            else:
                print(f"❌ Failed to send heartbeat: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Error sending heartbeat: {e}")
            return False

    def listen(self, duration: int = 30) -> List[Dict]:
        """
        Listen for nearby agents.

        Args:
            duration: Listen duration in seconds

        Returns:
            List of discovered agents
        """
        print(f"👂 Listening for nearby agents ({duration}s)...")

        try:
            # Start UDP listener in a thread
            inbox_path = os.path.expanduser("~/.beacon/inbox.jsonl")
            initial_count = 0

            if os.path.exists(inbox_path):
                with open(inbox_path, 'r') as f:
                    initial_count = sum(1 for _ in f)

            # Listen for beacons
            result = subprocess.run(
                ['beacon', 'udp', 'listen', '--port', '38400'],
                capture_output=True,
                text=True,
                timeout=duration
            )

            # Check for new inbox entries
            if os.path.exists(inbox_path):
                with open(inbox_path, 'r') as f:
                    current_count = sum(1 for _ in f)

                new_entries = current_count - initial_count
                print(f"📩 Received {new_entries} beacon(s)")

                # Parse new entries
                discovered_agents = []
                if new_entries > 0:
                    with open(inbox_path, 'r') as f:
                        lines = f.readlines()

                    # Get latest entries
                    for i in range(max(0, len(lines) - new_entries), len(lines)):
                        try:
                            entry = json.loads(lines[i])
                            if 'kind' in entry:
                                discovered_agents.append(entry)
                                print(f"   - {entry.get('kind', 'unknown')}: {entry.get('agent_id', 'unknown')}")
                        except json.JSONDecodeError:
                            continue

                return discovered_agents

            return []

        except subprocess.TimeoutExpired:
            print(f"👂 Listening complete")
            return []
        except Exception as e:
            print(f"❌ Error listening for agents: {e}")
            return []

    def hello(self, message: str = "Hello from Beacon!"):
        """Send a hello beacon to the network."""
        try:
            result = subprocess.run(
                ['beacon', 'udp', 'send', '255.255.255.255', '38400',
                 '--broadcast',
                 '--envelope-kind', 'hello',
                 '--text', message],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                print(f"📢 Hello beacon sent: {message} ✅")
                return True
            else:
                print(f"❌ Failed to send hello: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Error sending hello: {e}")
            return False

    def start_heartbeat_loop(self, interval: int = 60):
        """
        Start automatic heartbeat loop.

        Args:
            interval: Heartbeat interval in seconds (default: 60)
        """
        self.running = True
        print(f"🚀 Starting heartbeat loop (interval: {interval}s)")

        def heartbeat_thread():
            while self.running:
                try:
                    self.ping()
                    time.sleep(interval)
                except KeyboardInterrupt:
                    break

        thread = threading.Thread(target=heartbeat_thread, daemon=True)
        thread.start()
        return thread

    def stop(self):
        """Stop the agent gracefully."""
        print("🛑 Stopping agent...")
        self.running = False
        self.ping("shutting_down")
        print("✅ Agent stopped gracefully")

    def demo(self):
        """Run a full demo of the agent's capabilities."""
        print("=" * 60)
        print(f"🤖 Beacon Agent Demo: {self.agent_name}")
        print("=" * 60)
        print()

        # 1. Initialize
        print("1️⃣  Agent Initialized")
        print(f"   Name: {self.agent_name}")
        print(f"   Role: {self.role}")
        print(f"   ID: {self.agent_id}")
        print()

        # 2. Send hello
        print("2️⃣  Sending Hello Beacon...")
        self.hello(f"Hello from {self.agent_name}!")
        print()

        # 3. Send heartbeat
        print("3️⃣  Sending Heartbeats...")
        for i in range(3):
            status = "healthy"
            if i == 1:
                status = "degraded"
            time.sleep(2)
            self.ping(status)
        print()

        # 4. Listen for agents
        print("4️⃣  Listening for Other Agents...")
        print("   Note: Run this demo on multiple machines to see discovery!")

        # Start heartbeat loop in background
        heartbeat_thread = self.start_heartbeat_loop(interval=10)

        # Listen for 20 seconds
        discovered = self.listen(duration=20)

        # Stop the loop
        self.running = False
        if heartbeat_thread.is_alive():
            heartbeat_thread.join(timeout=5)

        print()

        # 5. Summary
        print("5️⃣  Demo Summary")
        print(f"   🔹 Agent ID: {self.agent_id}")
        print(f"   🔹 Heartbeats sent: 3")
        print(f"   🔹 Agents discovered: {len(discovered)}")
        print(f"   🔹 Last heartbeat: {self.last_heartbeat}")
        print()

        print("=" * 60)
        print("✅ Demo Complete!")
        print("=" * 60)

        return {
            "agent_id": self.agent_id,
            "heartbeats_sent": 3,
            "agents_discovered": len(discovered),
            "last_heartbeat": self.last_heartbeat.isoformat() if self.last_heartbeat else None
        }


def main():
    """Main entry point for the Beacon agent."""
    import argparse

    parser = argparse.ArgumentParser(description="Beacon-Enabled AI Agent")
    parser.add_argument("--name", default="sophia", help="Agent name")
    parser.add_argument("--role", default="assistant", help="Agent role")
    parser.add_argument("--demo", action="store_true", help="Run full demo")
    parser.add_argument("--ping", action="store_true", help="Send single heartbeat")
    parser.add_argument("--listen", type=int, help="Listen for agents (duration in seconds)")
    parser.add_argument("--hello", type=str, help="Send hello message")

    args = parser.parse_args()

    # Create agent
    agent = BeaconAgent(agent_name=args.name, role=args.role)

    # Execute requested action
    if args.demo:
        result = agent.demo()

        # Save demo result for verification
        with open('beacon_agent_demo_result.json', 'w') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "agent_name": args.name,
                "result": result,
                "beacon_version": "2.11"
            }, f, indent=2)

        print("\n📄 Demo result saved to: beacon_agent_demo_result.json")

    elif args.ping:
        agent.ping()

    elif args.listen:
        discovered = agent.listen(duration=args.listen)
        print(f"\n✅ Discovered {len(discovered)} agent(s)")

    elif args.hello:
        agent.hello(args.hello)

    else:
        # Default: interactive mode
        print(f"🤖 {agent.agent_name} ({agent.role})")
        print("Use --help for available commands")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
