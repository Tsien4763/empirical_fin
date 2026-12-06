"""Smoke-test MCP stdio handshake, discovery, valid call and bad arguments."""
from pathlib import Path
import json
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
inputs = {"S": 100, "K": 100, "T": 0.5, "r": 0.04, "q": 0.01, "vol": 0.2,
          "contracts": 10, "multiplier": 100, "current_shares": 0, "spread_bp": 10,
          "daily_vol": 0.0126, "daily_volume": 1_000_000, "impact_y": 0.5}
requests = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "smoke-test", "version": "1"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "price_hedge_cost", "arguments": inputs}},
    {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "price_hedge_cost", "arguments": dict(inputs, S=-1)}},
]
run = subprocess.run([sys.executable, str(root / "quant_mcp_server.py")],
                     input="".join(json.dumps(r) + "\n" for r in requests),
                     capture_output=True, text=True, timeout=30, check=True)
responses = [json.loads(line) for line in run.stdout.splitlines()]
assert len(responses) == 4
assert responses[0]["result"]["protocolVersion"] == "2025-06-18"
assert responses[1]["result"]["tools"][0]["name"] == "price_hedge_cost"
assert not responses[2]["result"]["isError"] and responses[3]["result"]["isError"]
value = json.loads(responses[2]["result"]["content"][0]["text"])
assert abs(value["call_price_per_share"] - 6.3392523077419085) < 1e-8
print("MCP handshake, discovery, pricing call and input validation passed.")
