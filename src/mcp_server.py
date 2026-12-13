#!/usr/bin/env python3
"""
LongTail Scout MCP server (stdio, stdlib only).

Thin wrapper: exposes the same cited memos the CLI produces to MCP
clients (Claude, Cursor, ...). No new analysis logic lives here.

Tools
-----
  analyze_token(mint)        Due-diligence memo for one Solana mint.
  compare_tokens(mints)      Rank up to 20 mints safest-first.
  scan_new_pools(...)        Screen new Solana pools behind a liquidity gate.
  wallet_report(wallet)      Read-only wallet exposure report.

The CoinGecko key comes from the environment / .env only (see
.env.example); it is never accepted as a tool argument and never
appears in tool output. Read-only: never signs, never trades.

Run:  python3 src/mcp_server.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent  # noqa: E402

TOOLS = [
    {
        "name": "analyze_token",
        "description": (
            "Due-diligence memo for one Solana token mint: verdict "
            "(AVOID/WATCH/RESEARCH), itemised 0-100 structural risk score, "
            "calibrated comparables FDV band, Solana RPC authority "
            "verification (AGREE/MISMATCH/UNKNOWN). Every figure cites its "
            "CoinGecko endpoint+field; missing data is UNKNOWN, never guessed."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "mint": {"type": "string",
                         "description": "Solana token mint address (base58)"}
            },
            "required": ["mint"],
        },
    },
    {
        "name": "compare_tokens",
        "description": (
            "Rank up to 20 Solana mints safest-first in one shortlist table, "
            "each with verdict and itemised risk score. Failed mints are "
            "reported, not guessed."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "mints": {"type": "array", "items": {"type": "string"},
                          "minItems": 1, "maxItems": 20,
                          "description": "Solana mint addresses"}
            },
            "required": ["mints"],
        },
    },
    {
        "name": "scan_new_pools",
        "description": (
            "Autonomously screen brand-new Solana pools behind a liquidity "
            "gate and memo the survivors, ranked safest-first. An empty "
            "scan explains itself."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "min_liquidity": {"type": "number", "minimum": 0,
                                  "description": "Liquidity gate in USD (default 25000)"},
                "pages": {"type": "integer", "minimum": 1,
                          "description": "New-pool pages to screen (default 2)"},
                "limit": {"type": "integer", "minimum": 1,
                          "description": "Max memos to build (default 5)"},
            },
        },
    },
    {
        "name": "wallet_report",
        "description": (
            "Read-only exposure report for a Solana wallet: holdings, USD "
            "values, 24h change, unvalued look-alikes flagged. Never signs."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "wallet": {"type": "string",
                           "description": "Solana wallet address (base58)"}
            },
            "required": ["wallet"],
        },
    },
]


def _client() -> agent.CoinGecko:
    cg = agent.CoinGecko()
    cg.require_key()
    return cg


def call_tool(name: str, args: dict) -> str:
    """Dispatch one tool call; raises ScoutError with a human message."""
    if not isinstance(args, dict):
        raise agent.ScoutError("tool arguments must be a JSON object")
    if name == "analyze_token":
        mint = agent.validate_address(str(args.get("mint", "")), "mint")
        memo = agent.build_memo(_client(), mint, rpc=agent.SolanaRpc())
        return agent.render_markdown(memo)
    if name == "compare_tokens":
        mints = args.get("mints")
        if not isinstance(mints, list) or not mints:
            raise agent.ScoutError("compare_tokens needs a non-empty mints array")
        failures: list = []
        memos = agent.compare(_client(), [str(m) for m in mints],
                              failures=failures, rpc=agent.SolanaRpc())
        if not memos:
            detail = "; ".join(f"{m}: {e}" for m, e in failures)
            raise agent.ScoutError(f"no mint could be scanned. {detail}")
        md = agent.render_compare(memos)
        md += "\n" + "\n---\n".join(agent.render_markdown(m) for m in memos)
        if failures:
            md += "\nCould not scan:\n" + "".join(
                f"- `{m}` — {e}\n" for m, e in failures)
        return md
    if name == "scan_new_pools":
        min_liq = args.get("min_liquidity", 25_000)
        pages = args.get("pages", 2)
        limit = args.get("limit", 5)
        if (not isinstance(min_liq, (int, float)) or isinstance(min_liq, bool)
                or min_liq < 0):
            raise agent.ScoutError("min_liquidity must be a number >= 0")
        for label, value in (("pages", pages), ("limit", limit)):
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                raise agent.ScoutError(f"{label} must be an integer >= 1")
        stats: dict = {}
        memos = agent.scan(_client(), min_liquidity=float(min_liq),
                           pages=pages, limit=limit, stats=stats,
                           rpc=agent.SolanaRpc())
        if not memos:
            return agent.explain_empty_scan(stats)
        head = "\n".join(
            f"{m.symbol} risk {m.risk_score}/100 {m.verdict} {m.mint}"
            for m in memos)
        return head + "\n\n" + "\n---\n".join(
            agent.render_markdown(m) for m in memos)
    if name == "wallet_report":
        address = agent.validate_address(str(args.get("wallet", "")),
                                         "wallet address")
        return agent.wallet_report(_client(), address)
    raise agent.ScoutError(f"unknown tool: {name}")


def handle(request: dict) -> dict | None:
    """One JSON-RPC request -> response dict, or None for notifications."""
    method = request.get("method", "")
    req_id = request.get("id")
    params = request.get("params") or {}
    if req_id is None:  # notification (e.g. notifications/initialized)
        return None

    def result(value):
        return {"jsonrpc": "2.0", "id": req_id, "result": value}

    def error(code, message):
        return {"jsonrpc": "2.0", "id": req_id,
                "error": {"code": code, "message": message}}

    if method == "initialize":
        return result({
            "protocolVersion": params.get("protocolVersion", "2024-11-05"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "longtail-scout", "version": "1.0.0"},
        })
    if method == "ping":
        return result({})
    if method == "tools/list":
        return result({"tools": TOOLS})
    if method == "tools/call":
        name = params.get("name", "")
        try:
            text = call_tool(name, params.get("arguments") or {})
            return result({"content": [{"type": "text", "text": text}],
                           "isError": False})
        except agent.ScoutError as e:
            return result({"content": [{"type": "text", "text": f"Error: {e}"}],
                           "isError": True})
        except Exception as e:  # never crash the server on one call
            return result({"content": [{"type": "text",
                                         "text": f"Error: unexpected failure ({e})"}],
                           "isError": True})
    return error(-32601, f"method not found: {method}")


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except ValueError:
            continue
        if not isinstance(request, dict):
            continue
        response = handle(request)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
