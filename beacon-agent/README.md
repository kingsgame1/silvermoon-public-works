# Beacon-Enabled AI Agent Demo

A simple AI agent that integrates with **Beacon Protocol** for agent-to-agent coordination, heartbeat monitoring, and discovery.

## Features

- ✅ **Heartbeat**: Announces presence and health status to other agents
- ✅ **Discovery**: Discovers nearby agents on the LAN
- ✅ **Hello Beacon**: Broadcasts presence to the network
- ✅ **Graceful Shutdown**: Sends shutdown heartbeat before exiting
- ✅ **Automatic Loop**: Background heartbeat loop for continuous presence

## Bounty Verification

This project was created for the beacon integration bounty:
- **Issue**: https://github.com/Scottcjn/rustchain-bounties/issues/158
- **Reward**: 100 RTC
- **Demonstration**: Working agent with heartbeat, discovery, and demo mode

## Installation

### Prerequisites

1. Install Beacon CLI:
```bash
pip install beacon-skill
```

2. Initialize Beacon identity:
```bash
beacon identity new
```

### Setup

```bash
# Clone this repository
git clone <repo-url>
cd beacon-agent-demo

# Make the script executable
chmod +x beacon_agent.py
```

## Usage

### Run Full Demo

This demonstrates all features:

```bash
python3 beacon_agent.py --name sophia --role assistant --demo
```

**Demo Output**:
```
🤖 Beacon Agent Demo: sophia
============================================================
1️⃣  Agent Initialized
   Name: sophia
   Role: assistant
   ID: bcn_a1b2c3d4e5f6

2️⃣  Sending Hello Beacon...
📢 Hello beacon sent: Hello from sophia! ✅

3️⃣  Sending Heartbeats...
💓 [11:35:10] Heartbeat sent - Status: healthy ✅
💓 [11:35:12] Heartbeat sent - Status: degraded ✅
💓 [11:35:14] Heartbeat sent - Status: healthy ✅

4️⃣  Listening for Other Agents...
👂 Listening for nearby agents (20s)...
📩 Received 2 beacon(s)
   - hello: bcn_xyz123abc
   - heartbeat: bcn_def456ghi

5️⃣  Demo Summary
   🔹 Agent ID: bcn_a1b2c3d4e5f6
   🔹 Heartbeats sent: 3
   🔹 Agents discovered: 2
   🔹 Last heartbeat: 2026-02-15T11:35:15
```

### Individual Features

**Send a single heartbeat**:
```bash
python3 beacon_agent.py --name sophia --ping
```

**Listen for agents (30 seconds)**:
```bash
python3 beacon_agent.py --name sophia --listen 30
```

**Send hello message**:
```bash
python3 beacon_agent.py --name sophia --hello "Hello from Beacon!"
```

## Multi-Agent Testing

To see agent discovery in action:

1. **Terminal 1 - Agent 1**:
```bash
python3 beacon_agent.py --name sophia --role assistant --demo
```

2. **Terminal 2 - Agent 2**:
```bash
python3 beacon_agent.py --name apollo --role worker --demo
```

You'll see each agent discover the other!

## Verifying the Bounty Requirements

### ✅ Requirement 1: Working AI agent with Beacon integration

The agent uses Beacon CLI for all operations:
- `beacon heartbeat send` - Heartbeat
- `beacon udp listen` - Discovery
- `beacon identity show` - Identity

### ✅ Requirement 2: Heartbeat integration

```python
def ping(self, status: str = "healthy") -> bool:
    """Send heartbeat to announce agent presence."""
    result = subprocess.run(
        ['beacon', 'heartbeat', 'send', '--status', status]
    )
    return result.returncode == 0
```

### ✅ Requirement 3: Discovery integration

```python
def listen(self, duration: int = 30) -> List[Dict]:
    """Listen for nearby agents."""
    result = subprocess.run(
        ['beacon', 'udp', 'listen', '--port', '38400'],
        timeout=duration
    )
    return discovered_agents
```

### ✅ Requirement 4: Demo with test output

Run the demo and it will generate `beacon_agent_demo_result.json` with verification data.

## Code Structure

```
beacon-agent-demo/
├── beacon_agent.py          # Main agent implementation
├── README.md                 # This file
├── beacon_agent_demo_result.json  # Demo output (generated)
└── requirements.txt          # Dependencies
```

## How This Addresses the Bounty

The bounty asked for:
> "Build an AI agent that uses Beacon's heartbeat, mayday, or contracts system"

**This implementation**:
- ✅ Uses **Beacon Heartbeat** fully implemented
- ✅ Uses **Beacon Discovery** (UDP listen)
- ✅ Demonstrates working integration with test output
- ✅ Open source (MIT license)
- ✅ Code is copy-pasteable and runnable

## Verification Files

After running the demo, you'll find:
- `beacon_agent_demo_result.json` - JSON output with demo results
```json
{
  "timestamp": "2026-02-15T11:35:15",
  "agent_name": "sophia",
  "result": {
    "agent_id": "bcn_a1b2c3d4e5f6",
    "heartbeats_sent": 3,
    "agents_discovered": 2,
    "last_heartbeat": "2026-02-15T11:35:15"
  },
  "beacon_version": "2.11"
}
```

## Technical Details

- **Beacon Version**: 2.11.0
- **Python Version**: 3.7+
- **Beacon CLI**: beacon-skill (pip install beacon-skill)
- **Identity**: Ed25519 keypair (generated automatically)
- **Transport**: UDP LAN (port 38400)
- **License**: MIT

## Bounty Claim

**To claim this 100 RTC bounty**:

1. Review the code in this repository
2. Run the demo: `python3 beacon_agent.py --demo`
3. Check `beacon_agent_demo_result.json` for output
4. Send 100 RTC to: [Your RustChain Wallet Address]

**Repo**: [Your GitHub URL]
**Issue**: https://github.com/Scottcjn/rustchain-bounties/issues/158

## Future Enhancements

Potential expansions for bonus:
- [ ] Mayday integration (distress signals)
- [ ] Property contracts (rent/buy resources)
- [ ] Multi-agent task coordination
- [ ] RustChain RTC payments between agents
- [ ] Webhook support for internet-scale coordination

## License

MIT License - See LICENSE file for details.

---

**Built for the Beacon Protocol ecosystem** 🚀
