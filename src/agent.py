#!/usr/bin/env python3
"""
LongTail Scout — a Solana token due-diligence agent grounded in CoinGecko data.

Every number in the memo it writes is traceable to a named CoinGecko endpoint
and field. Anything it could not fetch is listed under "Could not verify"
instead of being guessed. Read-only: it never signs, never trades, never
moves funds.

Modes
-----
  demo                 Run the full pipeline on bundled SAMPLE fixtures
                       (clearly labelled; no API key, no network).
  memo <mint>          Due-diligence memo for one Solana token mint.
  scan                 Screen new Solana pools, memo the survivors.
  wallet <address>     Read-only exposure check for a Solana wallet.

Live modes need COINGECKO_API_KEY — in the environment or in a `.env`
file next to this repo's root (see .env.example; never commit `.env`).
Analyst/hackathon keys use the Pro base URL + x-cg-pro-api-key header;
free Demo keys use the public base URL + x-cg-demo-api-key. Set
COINGECKO_API_TYPE=demo|pro (default: pro, matching hackathon access).

Live-verified against the real API on 2026-12-11 (Analyst key): authority
fields are the strings "yes"/"no", 24h price change lives on pools (not the
token), wallet rows use h24_price_change_percentage. The parsers below
handle both the live shapes and older/fixture shapes.

Hardening contract: every user-facing failure (bad mint, missing key,
API 4xx/5xx, timeout, rate limit, malformed payload) surfaces as a
ScoutError with a human-readable message; the CLI prints it and exits 1.
No raw tracebacks in any CLI path. Missing data is UNKNOWN, never PASS.
"""
from __future__ import annotations

import argparse
import http.client
import json
import math
import os
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"
NETWORK = "solana"

BASES = {
    "pro": ("https://pro-api.coingecko.com/api/v3", "x-cg-pro-api-key"),
    "demo": ("https://api.coingecko.com/api/v3", "x-cg-demo-api-key"),
}

_BASE58 = frozenset("123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")


class ScoutError(RuntimeError):
    """A user-facing failure: message is safe to print, exit code 1."""


def _live_label(value):
    if value:
        return "live"
    return "revoked" if value is False else "not reported"


def _rpc_label(v):
    if v.get("rpc_live"):
        return "live (" + str(v.get("rpc_authority")) + ")"
    return "revoked"


def validate_address(value: str, kind: str = "mint") -> str:
    """Validate a Solana address/mint (base58, 32-44 chars) before any API call."""
    text = value.strip() if isinstance(value, str) else ""
    if not (32 <= len(text) <= 44) or any(c not in _BASE58 for c in text):
        raise ScoutError(
            f"invalid Solana {kind}: {value!r}. Expected a base58 address "
            f"of 32-44 characters (no 0, O, I or l), e.g. the token's mint "
            f"address from Solscan or CoinGecko."
        )
    return text


# --------------------------------------------------------------------------
# CoinGecko client (stdlib only)
# --------------------------------------------------------------------------
def _load_dotenv() -> None:
    """Load ROOT/.env into os.environ (existing env wins). Never prints.

    An unreadable .env is ignored here; the missing-key error that follows
    explains how to fix setup, which is more useful than a traceback."""
    env_file = ROOT / ".env"
    try:
        lines = env_file.read_text().splitlines()
    except OSError:
        return
    for line in lines:
        line = line.strip()
        if line.startswith("export "):
            line = line[len("export "):].strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


class CoinGecko:
    def __init__(self, api_key: str | None = None, api_type: str | None = None):
        _load_dotenv()
        # Explicit api_key="" means "no key" (tests, keyless runs) and must
        # not silently fall back to the environment.
        raw_key = os.environ.get("COINGECKO_API_KEY") if api_key is None else api_key
        self.api_key = raw_key.strip() if isinstance(raw_key, str) and raw_key.strip() else None
        raw_type = os.environ.get("COINGECKO_API_TYPE", "pro") if api_type is None else api_type
        self.api_type = str(raw_type).strip().lower()
        if self.api_type not in BASES:
            raise ScoutError(
                f"COINGECKO_API_TYPE must be 'pro' or 'demo', got {raw_type!r}. "
                "Analyst/hackathon keys use 'pro'; free Demo keys use 'demo'."
            )
        self.base, self.header = BASES[self.api_type]
        self.calls: list[str] = []  # audit trail of endpoints used
        self._trending_cache: dict | None = None

    def require_key(self) -> None:
        if not self.api_key:
            raise ScoutError(
                "COINGECKO_API_KEY is not set. Copy .env.example to .env and "
                "put your key there (never commit .env) — or run `demo` mode, "
                "which needs no key and no network."
            )

    def get(self, path: str) -> dict:
        self.require_key()
        url = f"{self.base}{path}"
        self.calls.append(path)
        for attempt in range(3):
            req = urllib.request.Request(
                url, headers={self.header: self.api_key, "accept": "application/json"}
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    body = resp.read()
            except urllib.error.HTTPError as e:
                if (e.code == 429 or e.code >= 500) and attempt < 2:
                    time.sleep(self._retry_delay(e, attempt))
                    continue
                raise ScoutError(self._http_message(e.code, path)) from None
            except (urllib.error.URLError, TimeoutError, ConnectionError,
                    OSError, http.client.HTTPException) as e:
                if attempt < 2:
                    time.sleep(1 + attempt)
                    continue
                raise ScoutError(self._network_message(e, path)) from None
            try:
                data = json.loads(body.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                raise ScoutError(
                    f"CoinGecko returned an unreadable (non-JSON) response for "
                    f"{path}. The API may be having issues — try again shortly."
                ) from None
            if not isinstance(data, dict):
                raise ScoutError(
                    f"CoinGecko returned an unexpected response shape for {path} "
                    f"(expected a JSON object). Try again shortly; if it persists, "
                    f"the API contract may have changed."
                )
            return data
        raise ScoutError(f"CoinGecko request for {path} failed after retries.")  # unreachable

    @staticmethod
    def _retry_delay(e: urllib.error.HTTPError, attempt: int) -> float:
        retry_after = e.headers.get("Retry-After") if e.headers else None
        try:
            return min(max(float(retry_after), 0.5), 15.0)
        except (TypeError, ValueError):
            return float(2 ** attempt * 2)

    @staticmethod
    def _http_message(code: int, path: str) -> str:
        if code == 400:
            return (f"CoinGecko rejected the request (HTTP 400) for {path} — "
                    "the mint/address may be malformed.")
        if code in (401, 403):
            return (f"CoinGecko rejected the API key (HTTP {code}) for {path}. "
                    "Check COINGECKO_API_KEY and that COINGECKO_API_TYPE matches "
                    "your plan ('pro' for Analyst/hackathon keys, 'demo' for "
                    "free Demo keys).")
        if code == 404:
            return (f"CoinGecko has no data for {path} (HTTP 404). Check the "
                    "mint/address is correct and that CoinGecko indexes this "
                    "Solana token — very new or illiquid tokens may not be listed yet.")
        if code == 429:
            return (f"CoinGecko rate limit hit (HTTP 429) for {path} and retries "
                    "were exhausted. Wait a minute and try again, or reduce "
                    "--pages/--limit on scan.")
        if code >= 500:
            return (f"CoinGecko API is unavailable (HTTP {code}) for {path} after "
                    "retries. This is on their side — try again in a few minutes.")
        return f"CoinGecko request failed (HTTP {code}) for {path}."

    @staticmethod
    def _network_message(e: Exception, path: str) -> str:
        reason = getattr(e, "reason", e)
        if isinstance(reason, TimeoutError) or "timed out" in str(reason).lower():
            return (f"CoinGecko request timed out for {path} after retries. "
                    "Check your connection and try again.")
        return (f"Could not reach CoinGecko for {path} after retries ({reason}). "
                "Check your internet connection and try again.")

    # -- endpoints used by the agent (all Solana onchain) -------------------
    def token_market(self, mint: str) -> dict:
        """Price, FDV, market cap, volume, top pools for a token."""
        q = urllib.parse.quote(mint, safe="")
        return self.get(f"/onchain/networks/{NETWORK}/tokens/{q}?include=top_pools")

    def token_info(self, mint: str) -> dict:
        """GT Score, mint/freeze authority, holder distribution, socials."""
        q = urllib.parse.quote(mint, safe="")
        return self.get(f"/onchain/networks/{NETWORK}/tokens/{q}/info")

    def top_holders(self, mint: str) -> dict:
        """Largest holders (Analyst plan and above)."""
        q = urllib.parse.quote(mint, safe="")
        return self.get(f"/onchain/networks/{NETWORK}/tokens/{q}/top_holders")

    def new_pools(self, page: int = 1) -> dict:
        return self.get(f"/onchain/networks/{NETWORK}/new_pools?page={page}")

    def trending_pools(self) -> dict:
        # Cached per process: scan mode builds many memos but needs the
        # comparables peer set only once (saves rate-limit budget).
        if self._trending_cache is None:
            self._trending_cache = self.get(f"/onchain/networks/{NETWORK}/trending_pools")
        return self._trending_cache

    def wallet_balances(self, address: str) -> dict:
        q = urllib.parse.quote(address, safe="")
        return self.get(f"/onchain/wallets/{q}/balances?networks={NETWORK}")


class FixtureCoinGecko(CoinGecko):
    """Same interface, served from bundled SAMPLE fixtures (demo mode)."""

    def __init__(self):
        super().__init__(api_key="sample", api_type="pro")

    def get(self, path: str) -> dict:
        self.calls.append(path)
        name = (
            "new_pools" if "new_pools" in path
            else "trending_pools" if "trending_pools" in path
            else "wallet_balances" if "/wallets/" in path
            else "top_holders" if "top_holders" in path
            else "token_info" if path.endswith("/info")
            else "token_market"
        )
        try:
            data = json.loads((FIXTURES / f"{name}.json").read_text())
        except OSError as e:
            raise ScoutError(f"demo fixture fixtures/{name}.json is missing or "
                             f"unreadable ({e.strerror or e}). Re-clone the repo "
                             "or restore the fixtures/ directory.") from None
        except ValueError:
            raise ScoutError(f"demo fixture fixtures/{name}.json is not valid "
                             "JSON. Restore it from the repo.") from None
        if name in ("token_market", "token_info", "top_holders"):
            mint = path.split("/tokens/")[1].split("/")[0].split("?")[0]
            mint = urllib.parse.unquote(mint)
            if isinstance(data, dict) and mint in data:
                return data[mint]
            known = ", ".join(data) if isinstance(data, dict) else "none"
            raise ScoutError(f"no SAMPLE fixture for mint {mint} (demo knows: {known}). "
                             "Use `memo <mint>` with a real API key for live tokens.")
        return data if isinstance(data, dict) else {}


# --------------------------------------------------------------------------
# Evidence model: a figure is never printed without its source
# --------------------------------------------------------------------------
@dataclass
class Fact:
    label: str
    value: str
    source: str  # endpoint + field

    def line(self) -> str:
        return f"- **{self.label}:** {self.value}  \n  <sub>source: `{self.source}`</sub>"


@dataclass
class Check:
    name: str
    verdict: str  # PASS | WARN | FAIL | UNKNOWN
    points: int   # risk points added (transparent, re-addable by hand)
    detail: str
    source: str


@dataclass
class Memo:
    mint: str
    name: str
    symbol: str
    sample: bool
    facts: list[Fact] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    unverified: list[str] = field(default_factory=list)
    comparables: dict | None = None
    endpoints: list[str] = field(default_factory=list)
    onchain: dict | None = None  # Solana RPC authority verification

    @property
    def risk_score(self) -> int:
        return max(0, min(100, sum(c.points for c in self.checks)))

    @property
    def verdict(self) -> str:
        s = self.risk_score
        if s >= 50:
            return "AVOID"
        if s >= 25:
            return "WATCH — research further"
        return "RESEARCH — no structural red flag found"


# --------------------------------------------------------------------------
# Defensive parsers: the API is untrusted input. Wrong types, string
# numbers, missing fields and non-finite values become None/UNKNOWN,
# never a crash and never a guessed PASS.
# --------------------------------------------------------------------------
def _f(x) -> float | None:
    """Parse a finite float from numbers or numeric strings; else None.

    Booleans are rejected (True is not a price), as are NaN/infinity
    (including overflow strings like "1e999")."""
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, str):
        x = x.strip().replace(",", "")
        if not x:
            return None
    try:
        value = float(x)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def _nonneg(x) -> float | None:
    value = _f(x)
    return value if value is not None and value >= 0 else None


def _pct(x) -> float | None:
    value = _f(x)
    return value if value is not None and 0 <= value <= 100 else None


def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _list(x) -> list:
    return x if isinstance(x, list) else []


def _text(x, default: str = "?") -> str:
    """API-supplied label, made safe for markdown tables (no pipes/newlines)."""
    if x is None or isinstance(x, (dict, list)):
        return default
    text = str(x).replace("|", "/").replace("\r", " ").replace("\n", " ").strip()
    return text or default


_UNKNOWN_STRINGS = frozenset({"", "null", "none", "unknown", "n/a", "na", "-"})


def _yes_no(value) -> bool | None:
    """Tri-state parse of API flags: True / False / None (unknown).

    The live API returns the strings "yes"/"no" — both are truthy in
    Python, which is exactly the bug this helper exists to prevent.
    Missing/empty/"unknown" is None, never False."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return bool(value) if math.isfinite(value) else None
    if isinstance(value, str):
        text = value.strip().lower()
        if text in ("yes", "true"):
            return True
        if text in ("no", "false"):
            return False
    return None


def authority_live(value) -> bool | None:
    """True = authority still live, False = revoked, None = unknown.

    Live API: "yes"/"no". Older shapes: an authority address (live) or
    null. A missing field is UNKNOWN (None) — we never claim PASS for
    something the API did not report."""
    parsed = _yes_no(value)
    if parsed is not None:
        return parsed
    if isinstance(value, str) and value.strip().lower() not in _UNKNOWN_STRINGS:
        return True  # an actual authority address
    return None


def usd(x) -> str:
    """Human USD amount with significant digits at every magnitude.

    Micro-prices keep ~4 significant figures (BONK $0.0000123, never
    $0.0000); large amounts abbreviate ($1.85B). None/NaN/garbage is
    "n/a"; negatives render as -$1.23."""
    value = _f(x)
    if value is None:
        return "n/a"
    if value == 0:
        return "$0.00"
    sign = "-" if value < 0 else ""
    amount = abs(value)
    units = [(1e3, "K", 1), (1e6, "M", 2), (1e9, "B", 2), (1e12, "T", 2)]
    if amount >= 1e3:
        idx = max(i for i, (limit, _, _) in enumerate(units) if amount >= limit)
        while True:
            limit, suffix, decimals = units[idx]
            scaled = amount / limit
            # 999,999 must read $1.00M, not $1000.0K.
            if round(scaled, decimals) >= 1000 and idx < len(units) - 1:
                idx += 1
                continue
            return f"{sign}${scaled:,.{decimals}f}{suffix}"
    if amount >= 1:
        return f"{sign}${amount:,.2f}"
    if amount < 1e-9:
        return f"{sign}${amount:.2e}"
    decimals = 3 - math.floor(math.log10(amount))  # ~4 significant figures
    text = f"{amount:.{decimals}f}"
    if "." in text:
        text = text.rstrip("0")
        if len(text.split(".")[1]) < 2:
            text = f"{amount:.2f}"
    return f"{sign}${text}"



# --------------------------------------------------------------------------
# Solana RPC verification: a second, independent source for authority state.
# Read-only getAccountInfo on the mint account; never signs or sends.
# Outcomes are AGREE / MISMATCH / UNKNOWN only -- an unreachable RPC is
# UNKNOWN at 0 points, never a silent PASS (same rule as the honeypot flag).
# --------------------------------------------------------------------------
TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
TOKEN_2022_PROGRAM = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"
DEFAULT_RPC_URL = "https://api.mainnet-beta.solana.com"


class SolanaRpc:
    """Minimal read-only Solana JSON-RPC client (stdlib only)."""

    def __init__(self, url: str | None = None, timeout: float = 15):
        _load_dotenv()
        self.url = (url or os.environ.get("SOLANA_RPC_URL")
                    or DEFAULT_RPC_URL).strip()
        self.timeout = timeout
        self.calls: list[str] = []

    def mint_account(self, mint: str) -> dict:
        """Parsed mint account: authorities, supply, decimals, program, slot.

        Raises ScoutError on any transport/RPC/shape failure; callers turn
        that into an UNKNOWN verification, never a guess."""
        payload = json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "getAccountInfo",
            "params": [mint, {"encoding": "jsonParsed",
                              "commitment": "confirmed"}],
        }).encode()
        self.calls.append(f"Solana RPC getAccountInfo({mint}) via {self.url}")
        req = urllib.request.Request(
            self.url, data=payload,
            headers={"content-type": "application/json",
                     "accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            raise ScoutError(f"Solana RPC unreachable ({e})") from None
        if not isinstance(data, dict) or data.get("error"):
            raise ScoutError(f"Solana RPC error: {_dict(data).get('error')}")
        result = _dict(data.get("result"))
        value = result.get("value")
        if not isinstance(value, dict):
            raise ScoutError("mint account not found on-chain (RPC returned null)")
        parsed = _dict(_dict(value.get("data")).get("parsed"))
        info = _dict(parsed.get("info"))
        if parsed.get("type") != "mint" or not info:
            raise ScoutError("account is not a parsed SPL mint account")
        owner = value.get("owner")
        program = ("Token-2022" if owner == TOKEN_2022_PROGRAM
                   else "SPL Token" if owner == TOKEN_PROGRAM
                   else _text(owner, "unknown program"))
        def _auth(key):
            v = info.get(key)
            return v if isinstance(v, str) and v.strip() else None
        return {
            "mint_authority": _auth("mintAuthority"),
            "freeze_authority": _auth("freezeAuthority"),
            "supply": _text(info.get("supply"), None),
            "decimals": info.get("decimals")
            if isinstance(info.get("decimals"), int) else None,
            "program": program,
            "slot": _dict(result.get("context")).get("slot"),
            "rpc_url": self.url,
        }


class FixtureSolanaRpc:
    """Offline SAMPLE mint accounts for demo mode (labelled sample data)."""

    _ACCOUNTS = {
        "Samp1eHea1thyToken1111111111111111111111111": (None, None),
        "Samp1eRiskyToken111111111111111111111111111": (
            "Samp1eAuthority111111111111111111111111111",
            "Samp1eAuthority111111111111111111111111111"),
    }

    def __init__(self):
        self.calls: list[str] = []

    def mint_account(self, mint: str) -> dict:
        self.calls.append(f"SAMPLE Solana RPC getAccountInfo({mint})")
        if mint not in self._ACCOUNTS:
            raise ScoutError(f"no SAMPLE mint account for {mint}")
        mint_auth, freeze_auth = self._ACCOUNTS[mint]
        return {"mint_authority": mint_auth, "freeze_authority": freeze_auth,
                "supply": "1000000000000000", "decimals": 6,
                "program": "SPL Token", "slot": 0,
                "rpc_url": "sample-fixture (not live RPC)"}


def verify_authorities(cg_mint_live, cg_freeze_live, rpc_info: dict) -> dict:
    """Cross-check CoinGecko authority flags against the on-chain mint.

    Per authority: AGREE when both sources say the same, MISMATCH when
    they contradict, UNKNOWN when CoinGecko did not report. Overall is
    MISMATCH if any authority mismatches, AGREE only if both agree."""
    per = {}
    for label, cg_live, rpc_auth in (
            ("mint_authority", cg_mint_live, rpc_info.get("mint_authority")),
            ("freeze_authority", cg_freeze_live, rpc_info.get("freeze_authority"))):
        rpc_live = rpc_auth is not None
        if cg_live is None:
            outcome = "UNKNOWN"
        elif bool(cg_live) == rpc_live:
            outcome = "AGREE"
        else:
            outcome = "MISMATCH"
        per[label] = {"coingecko_live": cg_live, "rpc_live": rpc_live,
                      "rpc_authority": rpc_auth, "outcome": outcome}
    outcomes = [v["outcome"] for v in per.values()]
    overall = ("MISMATCH" if "MISMATCH" in outcomes
               else "AGREE" if outcomes == ["AGREE", "AGREE"] else "UNKNOWN")
    return {"outcome": overall, "authorities": per,
            "program": rpc_info.get("program"), "slot": rpc_info.get("slot"),
            "supply": rpc_info.get("supply"),
            "decimals": rpc_info.get("decimals"),
            "rpc_url": rpc_info.get("rpc_url"),
            "source": "Solana RPC getAccountInfo (jsonParsed) "
                      ".result.value.data.parsed.info.{mintAuthority,freezeAuthority}"}


# --------------------------------------------------------------------------
# The agent: gather -> check -> compare -> memo
# --------------------------------------------------------------------------
STABLECOIN_MINTS = {
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",  # USDT
}

QUOTE_MINTS = {  # never memo the quote side of a pool
    "So11111111111111111111111111111111111111112",   # wrapped SOL
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",  # USDC
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",  # USDT
}


def build_memo(cg: CoinGecko, mint: str, sample: bool = False,
               rpc=None) -> Memo:
    """Build a memo. token_market failure propagates as ScoutError (the
    token itself could not be loaded); every later fetch degrades to
    UNKNOWN checks + "Could not verify" entries instead of guessing."""
    _calls_start = len(cg.calls)
    market = _dict(cg.token_market(mint))
    attrs = _dict(_dict(market.get("data")).get("attributes"))
    memo = Memo(mint=mint, name=_text(attrs.get("name")),
                symbol=_text(attrs.get("symbol")), sample=sample)

    price = _nonneg(attrs.get("price_usd"))
    fdv = _nonneg(attrs.get("fdv_usd"))
    mcap = _nonneg(attrs.get("market_cap_usd"))
    vol24 = _nonneg(_dict(attrs.get("volume_usd")).get("h24"))
    ep = f"GET /onchain/networks/solana/tokens/{mint}"

    # Liquidity: deepest included pool (exit depth) + total across pools.
    pools = [_dict(p.get("attributes")) for p in _list(market.get("included"))
             if isinstance(p, dict) and p.get("type") == "pool"]
    reserves = [r for r in (_nonneg(p.get("reserve_in_usd")) for p in pools)
                if r is not None]
    liquidity = max(reserves) if reserves else None
    deepest = max(pools, key=lambda p: _nonneg(p.get("reserve_in_usd")) or 0,
                  default=None)
    total_reserve = _nonneg(attrs.get("total_reserve_in_usd"))

    # 24h price change: live API puts it on pools, not the token object.
    chg24 = _f(_dict(attrs.get("price_change_percentage")).get("h24"))
    chg_source = f"{ep} .data.attributes.price_change_percentage.h24"
    if chg24 is None and deepest is not None:
        chg24 = _f(_dict(deepest.get("price_change_percentage")).get("h24"))
        chg_source = (f"{ep}?include=top_pools "
                      ".included[deepest].attributes.price_change_percentage.h24")

    memo.facts += [
        Fact("Price", usd(price), f"{ep} .data.attributes.price_usd"),
        Fact("FDV", usd(fdv), f"{ep} .data.attributes.fdv_usd"),
        Fact("Market cap",
             usd(mcap) if mcap is not None else "not reported by CoinGecko",
             f"{ep} .data.attributes.market_cap_usd"),
        Fact("24h volume", usd(vol24), f"{ep} .data.attributes.volume_usd.h24"),
        Fact("24h price change",
             f"{chg24:+.1f}%" if chg24 is not None else "n/a", chg_source),
        Fact("Deepest pool liquidity", usd(liquidity),
             f"{ep}?include=top_pools .included[].attributes.reserve_in_usd (max)"),
    ]
    if total_reserve is not None:
        memo.facts.append(Fact("Total pool reserves (all pools)", usd(total_reserve),
                               f"{ep} .data.attributes.total_reserve_in_usd"))
    if liquidity is None:
        memo.unverified.append("Pool liquidity (no pools returned with the token).")

    # --- structural checks -------------------------------------------------
    info: dict = {}
    info_ok = True
    try:
        info = _dict(_dict(_dict(cg.token_info(mint)).get("data")).get("attributes"))
    except Exception as e:  # agent degrades honestly, never invents
        info_ok = False
        memo.unverified.append(f"Token info / authorities / GT Score ({e}).")
    iep = f"GET /onchain/networks/solana/tokens/{mint}/info"

    gt_raw = info.get("gt_score")
    gt = _pct(gt_raw)
    if info_ok and gt_raw is not None and gt is None:
        memo.unverified.append(
            f"GT Score (reported value {gt_raw!r} is not a 0-100 score).")
    memo.facts.append(Fact("GT Score",
                           f"{gt:.0f}/100" if gt is not None else "not reported",
                           f"{iep} .data.attributes.gt_score"))

    cg_authority_live: dict = {}
    for label, key in (("Mint authority", "mint_authority"),
                       ("Freeze authority", "freeze_authority")):
        source = f"{iep} .data.attributes.{key}"
        if not info_ok:
            memo.checks.append(Check(label, "UNKNOWN", 10,
                                     "could not fetch token info — could not verify",
                                     source))
            continue
        live = authority_live(info.get(key))
        cg_authority_live[key] = live
        if live is None:
            # Missing/unparseable field: UNKNOWN + uncertainty points.
            # Never PASS on data the API did not give us.
            memo.checks.append(Check(
                label, "UNKNOWN", 10,
                "could not verify — token info did not report this field; "
                "score includes +10 uncertainty points", source))
            memo.unverified.append(
                f"{label} (field missing or unrecognised in token info — "
                "could not verify it is revoked).")
        elif live and mint in STABLECOIN_MINTS:
            # Issuer mint/freeze is by design for regulated stablecoins;
            # flag the trust assumption, don't score it like a memecoin.
            memo.checks.append(Check(
                label, "WARN", 5,
                "issuer-controlled by design (regulated stablecoin) — "
                "you trust the issuer, not the contract", source))
        elif live:
            memo.checks.append(Check(
                label, "FAIL", 25,
                "still live — supply can be "
                + ("inflated" if key == "mint_authority" else "frozen")
                + " by its holder", source))
        else:
            memo.checks.append(Check(
                label, "PASS", 0,
                "revoked / not set — CoinGecko confirms no live authority",
                source))


    # --- on-chain authority verification (second source: Solana RPC) ----
    if rpc is not None:
        try:
            rpc_info = rpc.mint_account(mint)
            memo.onchain = verify_authorities(
                cg_authority_live.get("mint_authority"),
                cg_authority_live.get("freeze_authority"), rpc_info)
            outcome = memo.onchain["outcome"]
            auth = memo.onchain["authorities"]
            detail_bits = "; ".join(
                f"{k.replace('_', ' ')}: CoinGecko "
                f"{_live_label(v['coingecko_live'])}"
                f" vs on-chain {'live' if v['rpc_live'] else 'revoked'}"
                for k, v in auth.items())
            if outcome == "AGREE":
                memo.checks.append(Check(
                    "On-chain authority verification", "PASS", 0,
                    f"AGREE — Solana RPC confirms CoinGecko ({detail_bits}); "
                    f"{memo.onchain['program']}, slot {memo.onchain['slot']}",
                    memo.onchain["source"]))
            elif outcome == "MISMATCH":
                memo.checks.append(Check(
                    "On-chain authority verification", "FAIL", 15,
                    f"MISMATCH — sources contradict ({detail_bits}); trust the "
                    "chain, not the aggregator; +15 risk points",
                    memo.onchain["source"]))
                memo.unverified.append(
                    "Authority state (CoinGecko and Solana RPC disagree — "
                    "verify on Solana Explorer before trusting either).")
            else:
                memo.checks.append(Check(
                    "On-chain authority verification", "UNKNOWN", 0,
                    f"UNKNOWN — CoinGecko did not report an authority the "
                    f"chain shows ({detail_bits}); not scored, not assumed safe",
                    memo.onchain["source"]))
        except Exception as e:
            memo.onchain = {"outcome": "UNKNOWN", "error": str(e),
                            "source": "Solana RPC getAccountInfo (jsonParsed)"}
            memo.checks.append(Check(
                "On-chain authority verification", "UNKNOWN", 0,
                f"UNKNOWN — Solana RPC verification unavailable ({e}); "
                "authority state rests on CoinGecko alone, not assumed safe",
                memo.onchain["source"]))
            memo.unverified.append(
                f"On-chain authority verification (Solana RPC: {e}).")

    # Honeypot flag + developer holding + holder count (live info fields).
    # CoinGecko often reports is_honeypot="unknown" (all four live samples
    # did): that is NOT a PASS and NOT "no API" — the endpoint answered,
    # it just has no yes/no verdict. Show an explicit UNKNOWN check at
    # 0 points (methodology scores only a confirmed "yes" at +30) and
    # list it under Could not verify, so nobody reads silence as safety.
    honeypot = _yes_no(info.get("is_honeypot")) if info_ok else None
    if honeypot is True:
        memo.checks.append(Check("Honeypot flag", "FAIL", 30,
                                 "CoinGecko flags this token as a honeypot",
                                 f"{iep} .data.attributes.is_honeypot"))
        memo.facts.append(Fact("Honeypot flag", "yes — flagged",
                               f"{iep} .data.attributes.is_honeypot"))
    elif honeypot is False:
        memo.checks.append(Check("Honeypot flag", "PASS", 0,
                                 "CoinGecko reports this is not a honeypot",
                                 f"{iep} .data.attributes.is_honeypot"))
        memo.facts.append(Fact("Honeypot flag", "no",
                               f"{iep} .data.attributes.is_honeypot"))
    else:
        memo.checks.append(Check(
            "Honeypot flag", "UNKNOWN", 0,
            "CoinGecko did not report yes/no for this token — not scored "
            "and not assumed safe; verify sellability yourself",
            f"{iep} .data.attributes.is_honeypot"))
        memo.facts.append(Fact("Honeypot flag", "not reported (unknown)",
                               f"{iep} .data.attributes.is_honeypot"))
        memo.unverified.append(
            "Honeypot flag (CoinGecko did not report yes/no for this token).")
    dev_raw = info.get("developer_holding_percentage")
    dev_pct = _pct(dev_raw)
    if dev_pct is not None:
        pts = 15 if dev_pct > 10 else 7 if dev_pct > 5 else 0
        memo.checks.append(Check("Developer holding", "WARN" if pts else "PASS", pts,
                                 f"developer wallet holds {dev_pct:.2f}% of supply",
                                 f"{iep} .data.attributes.developer_holding_percentage"))
    else:
        # Missing developer holding was present in 12/13 labelled rugs vs
        # 4/18 survivors in the 2026-12-12 separation study
        # (examples/backtest-2026-12-12.md). Missing data must not score
        # better than reported data: UNKNOWN + uncertainty points, the
        # same policy as authorities and holder concentration.
        memo.checks.append(Check(
            "Developer holding", "UNKNOWN", 5,
            "could not verify — developer holding not reported; "
            "score includes +5 uncertainty points",
            f"{iep} .data.attributes.developer_holding_percentage"))
        if info_ok and dev_raw is not None:
            memo.unverified.append(
                f"Developer holding (reported value {dev_raw!r} is not a valid percentage).")
        elif info_ok:
            memo.unverified.append(
                "Developer holding (not reported in token info).")

    holders_info = _dict(info.get("holders"))
    holder_count = _nonneg(holders_info.get("count"))
    if holder_count is not None:
        memo.facts.append(Fact("Holder count", f"{int(holder_count):,}",
                               f"{iep} .data.attributes.holders.count"))

    reserve_for_ratio = total_reserve if total_reserve is not None else liquidity
    if reserve_for_ratio is not None and fdv:
        ratio = reserve_for_ratio / fdv
        pts = 25 if ratio < 0.02 else 12 if ratio < 0.05 else 0
        detail = (f"onchain pool reserves hold {ratio * 100:.1f}% of FDV — DEX exit "
                  f"depth is {'thin' if pts else 'adequate'} relative to valuation")
        if pts == 25 and mcap is not None and mcap > 100_000_000:
            # Onchain reserves exclude CEX depth; for large caps a thin DEX
            # ratio is a warning, not proof of illiquidity.
            pts = 12
            detail += ("; capped at WARN because market cap > $100M and CEX "
                       "liquidity is not in onchain reserves")
        memo.checks.append(Check("Liquidity vs FDV",
                                 "FAIL" if pts == 25 else "WARN" if pts else "PASS",
                                 pts, detail,
                                 "derived: total_reserve_in_usd / fdv_usd (both above)"))
    else:
        # In the labelled separation study this check was absent for
        # 12/13 confirmed rugs (FDV/reserves gone after the pull) but
        # present for 18/18 survivors — a dead token was escaping the
        # liquidity check entirely. Missing exit-depth data is itself
        # the warning: UNKNOWN at the WARN point level, not FAIL,
        # because missing is not proof of thin.
        memo.checks.append(Check(
            "Liquidity vs FDV", "UNKNOWN", 12,
            "could not verify — FDV or pool reserves not reported, so "
            "exit depth cannot be measured; score includes +12 "
            "uncertainty points",
            "derived: total_reserve_in_usd / fdv_usd (both above)"))
        memo.unverified.append(
            "Liquidity-vs-FDV check (FDV not reported)." if not fdv else
            "Liquidity-vs-FDV check (pool reserves not reported).")
    if vol24 is not None and liquidity:
        turn = vol24 / liquidity
        pts = 15 if turn > 5 else 0
        memo.checks.append(Check("Volume / liquidity (24h)",
                                 "WARN" if pts else "PASS", pts,
                                 f"{turn:.1f}x turnover — "
                                 f"{'wash-trade-like churn' if pts else 'within normal range'}",
                                 "derived: volume_usd.h24 / reserve_in_usd"))
    if gt is not None:
        pts = 15 if gt < 40 else 7 if gt < 60 else 0
        memo.checks.append(Check("GT Score band", "WARN" if pts else "PASS", pts,
                                 f"{gt:.0f}/100", f"{iep} .data.attributes.gt_score"))
    elif info_ok and gt_raw is None:
        memo.unverified.append("GT Score band (GT Score not reported).")
    if vol24 is None or not liquidity:
        memo.unverified.append(
            "Volume/liquidity check (24h volume or pool liquidity not reported).")

    # Holder concentration (Analyst+; fall back to info distribution)
    top10 = None
    labelled = 0
    top10_source = f"GET /onchain/networks/solana/tokens/{mint}/top_holders"
    try:
        holders = _list(_dict(_dict(_dict(cg.top_holders(mint)).get("data"))
                              .get("attributes")).get("holders"))
        rows = [h for h in holders[:10] if isinstance(h, dict)]
        pcts = [p for p in (_pct(h.get("percentage")) for h in rows) if p is not None]
        labelled = sum(1 for h in rows if _text(h.get("label"), "") != "")
        if rows and len(pcts) == len(rows):
            top10 = sum(pcts)
        elif rows:
            # Summing only the parseable rows would understate concentration.
            memo.unverified.append(
                "Top-holders rows with unparseable percentages; "
                "fell back to token-info distribution.")
    except Exception as e:
        memo.unverified.append(
            f"Top-holders endpoint ({e}); fell back to token-info distribution.")
    if top10 is None:
        top10 = _pct(_dict(holders_info.get("distribution_percentage")).get("top_10"))
        if top10 is not None:
            labelled = 0
            top10_source = (f"{iep} .data.attributes.holders"
                            ".distribution_percentage.top_10")
    if top10 is not None and top10 > 100:
        memo.unverified.append(
            f"Holder concentration (reported top-10 share {top10:.1f}% exceeds "
            "100% — treated as bad data).")
        top10 = None
    if top10 is not None:
        pts = 20 if top10 > 50 else 10 if top10 > 35 else 0
        note = (f" ({labelled} of the top 10 are labelled pool/exchange wallets)"
                if labelled else "")
        if pts == 20 and holder_count is not None and holder_count > 100_000:
            # At 100k+ holders, top-10 usually includes treasury/vesting/
            # exchange wallets; concentration is a warning, not a fail.
            pts = 10
            note += "; capped at WARN for 100k+ holders (treasury/vesting likely in top 10)"
        memo.checks.append(Check("Top-10 holder concentration",
                                 "FAIL" if pts == 20 else "WARN" if pts else "PASS", pts,
                                 f"top 10 wallets hold {top10:.1f}% of supply{note}",
                                 top10_source))
    else:
        memo.unverified.append("Holder concentration (no percentages returned).")
        memo.checks.append(Check("Top-10 holder concentration", "UNKNOWN", 5,
                                 "not fetched — score includes +5 uncertainty points",
                                 "top_holders endpoint"))

    # --- calibrated comparables: what the market pays for peers ------------
    # Peer set = tokens behind trending Solana pools. Multiple = FDV/liquidity.
    # Band = p25..p75 of peer multiples, exactly like a comps table in equity
    # research: the token is priced by the market's own multiples, not ours.
    try:
        trend = _dict(cg.trending_pools())
        multiples = []
        for p in _list(trend.get("data")):
            if not isinstance(p, dict):
                continue
            a = _dict(p.get("attributes"))
            liq, pfdv = _nonneg(a.get("reserve_in_usd")), _nonneg(a.get("fdv_usd"))
            if liq and pfdv and liq > 10_000:
                multiple = pfdv / liq
                if math.isfinite(multiple) and multiple > 0:
                    multiples.append(multiple)
        if len(multiples) >= 4 and liquidity:
            multiples.sort()
            q = statistics.quantiles(multiples, n=4)
            med = statistics.median(multiples)
            band = [liquidity * q[0], liquidity * q[2], liquidity * med]
            if all(math.isfinite(v) for v in band):
                memo.comparables = {
                    "peers": len(multiples), "median_multiple": round(med, 2),
                    "p25_multiple": round(q[0], 2), "p75_multiple": round(q[2], 2),
                    "implied_fdv_band_usd": [round(band[0]), round(band[1])],
                    "implied_fdv_median_usd": round(band[2]),
                    "actual_fdv_usd": fdv,
                    "source": "GET /onchain/networks/solana/trending_pools "
                              ".data[].attributes.{fdv_usd,reserve_in_usd}",
                }
            else:
                memo.unverified.append(
                    "Comparables band (peer multiples overflowed sane ranges).")
        else:
            memo.unverified.append(
                "Comparables band (too few liquid trending peers returned).")
    except Exception as e:
        memo.unverified.append(f"Comparables band ({e}).")

    memo.endpoints = list(cg.calls[_calls_start:])
    return memo


def render_markdown(m: Memo) -> str:
    stamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# Due-diligence memo — {m.name} ({m.symbol})",
        "",
        f"`{m.mint}` · Solana · generated {stamp} · "
        f"[Solana Explorer](https://explorer.solana.com/address/{m.mint})"
        + (" · **SAMPLE DATA (demo fixtures, not live market data)**" if m.sample else ""),
        "",
        f"## Verdict: {m.verdict}  (risk score {m.risk_score}/100, lower is safer)",
        "",
        "| Risk | Checks | UNKNOWN |",
        "|---|---|---|",
        f"| {m.risk_score}/100 | {len(m.checks)} itemised | "
        f"{sum(1 for c in m.checks if c.verdict == 'UNKNOWN')} |",
        "",
        "Risk points are itemised below and re-add by hand to the total. "
        "This memo is research tooling, not investment advice.",
        "",
        "## Facts (every figure traceable)",
        *[f.line() for f in m.facts],
        "",
        "## Structural checks",
        "| Check | Verdict | Risk pts | Detail |",
        "|---|---|---|---|",
        *[f"| {c.name} | {c.verdict} | +{c.points} | {c.detail} |" for c in m.checks],
    ]
    if m.onchain:
        oc = m.onchain
        lines += ["", "## Verified on-chain (Solana RPC, second source)",
                  f"Outcome: **{oc.get('outcome', 'UNKNOWN')}**"
                  + (f" · {oc['program']} · slot {oc.get('slot')}"
                     if oc.get("program") else "")
                  + (f" · {oc['error']}" if oc.get("error") else "")]
        for key, v in _dict(oc.get("authorities")).items():
            lines.append(
                f"- {key.replace('_', ' ')}: on-chain "
                f"{_rpc_label(v)}"
                f" — {v.get('outcome')}")
        lines.append(f"<sub>source: `{oc.get('source', '')}` via {oc.get('rpc_url', 'RPC')}</sub>")
    if m.comparables:
        c = m.comparables
        lines += [
            "",
            "## Calibrated comparables"
            + (" (large-cap — scale only)"
               if (c.get("actual_fdv_usd") or 0) > 100_000_000 else ""),
            f"Peer set: {c['peers']} tokens behind trending Solana pools. "
            f"The market currently pays a median **{c['median_multiple']}x** FDV/liquidity "
            f"(p25 {c['p25_multiple']}x – p75 {c['p75_multiple']}x).",
            f"At this token's deepest-pool liquidity, that band implies FDV "
            f"**{usd(c['implied_fdv_band_usd'][0])} – {usd(c['implied_fdv_band_usd'][1])}** "
            f"(median {usd(c['implied_fdv_median_usd'])}), vs actual FDV "
            f"{usd(c['actual_fdv_usd'])}. "
            "Caveat: peers are trending long-tail pools — for large-cap or CEX-heavy "
            "tokens this band understates fair FDV and is shown for scale only.",
            f"<sub>source: `{c['source']}`</sub>",
        ]
    if m.unverified:
        lines += ["", "## Could not verify", *[f"- {u}" for u in m.unverified]]
    lines += [
        "",
        "## Endpoints used",
        *[f"- `{e}`" for e in m.endpoints],
        "",
        "Data: CoinGecko API (https://www.coingecko.com/en/api). "
        "Attribution per CoinGecko brand guidelines.",
    ]
    return "\n".join(lines) + "\n"


def memo_dict(m: Memo) -> dict:
    return {
        "mint": m.mint, "name": m.name, "symbol": m.symbol, "sample_data": m.sample,
        "verdict": m.verdict, "risk_score": m.risk_score,
        "facts": [vars(f) for f in m.facts],
        "checks": [vars(c) for c in m.checks],
        "comparables": m.comparables, "unverified": m.unverified,
        "onchain_verification": m.onchain,
        "endpoints_used": m.endpoints,
        "solana_explorer": f"https://explorer.solana.com/address/{m.mint}",
    }


# --------------------------------------------------------------------------
# Scan + wallet modes
# --------------------------------------------------------------------------
def scan(cg: CoinGecko, sample: bool = False, min_liquidity: float = 25_000,
         pages: int = 1, limit: int = 10, stats: dict | None = None,
         rpc=None) -> list[Memo]:
    """Screen new Solana pools; memo only tokens passing the liquidity gate.
    Autonomous: no input beyond the gate; ranked safest-first.

    If `stats` is given it is filled with pools_seen / candidates /
    memos_built / skipped_errors so callers can explain an empty result
    instead of printing nothing."""
    if pages < 1 or limit < 1 or not math.isfinite(min_liquidity) or min_liquidity < 0:
        raise ScoutError("scan needs --pages >= 1, --limit >= 1 and "
                         "--min-liquidity >= 0.")
    if stats is not None:
        stats.update(pools_seen=0, candidates=0, memos_built=0,
                     skipped_errors=0, min_liquidity=min_liquidity, pages=pages)
    memos, seen = [], set()
    for page in range(1, pages + 1):
        for p in _list(_dict(cg.new_pools(page)).get("data")):
            if stats is not None:
                stats["pools_seen"] += 1
            if not isinstance(p, dict):
                continue
            a = _dict(p.get("attributes"))
            liq = _nonneg(a.get("reserve_in_usd")) or 0
            rels = _dict(p.get("relationships"))
            def _rel_mint(side):
                raw = _dict(_dict(rels.get(side)).get("data")).get("id")
                return raw.removeprefix("solana_") if isinstance(raw, str) else ""
            mint = _rel_mint("base_token")
            if mint in QUOTE_MINTS:
                # The interesting token can sit on the quote side
                # (e.g. SOL/<new token>); memo that side instead.
                mint = _rel_mint("quote_token")
            if liq < min_liquidity or not mint or mint in seen or mint in QUOTE_MINTS:
                continue
            seen.add(mint)
            if stats is not None:
                stats["candidates"] += 1
            try:
                memos.append(build_memo(cg, mint, sample=sample, rpc=rpc))
                if stats is not None:
                    stats["memos_built"] += 1
            except Exception as e:
                if stats is not None:
                    stats["skipped_errors"] += 1
                print(f"  skip {mint}: {e}", file=sys.stderr)
            if len(memos) >= limit:
                return sorted(memos, key=lambda m: m.risk_score)
    return sorted(memos, key=lambda m: m.risk_score)


def explain_empty_scan(stats: dict) -> str:
    """Why a scan produced no memos — an empty scan must explain itself."""
    seen = stats.get("pools_seen", 0)
    gate = usd(stats.get("min_liquidity"))
    if seen == 0:
        return ("Scan complete: CoinGecko returned no new Solana pools on the "
                "page(s) screened, so there was nothing to memo. "
                "Try again later or with more --pages.")
    if stats.get("candidates", 0) == 0:
        return (f"Scan complete: screened {seen} new pool(s), but none passed "
                f"the {gate} liquidity gate (quote tokens like SOL/USDC are "
                "always skipped). Lower --min-liquidity or raise --pages to "
                "see more candidates.")
    return (f"Scan complete: {stats['candidates']} pool(s) passed the {gate} "
            f"gate but every memo failed to build "
            f"({stats.get('skipped_errors', 0)} error(s), see above) — usually "
            "rate limiting or tokens CoinGecko has not indexed yet. "
            "Wait a minute and re-run.")


def wallet_report(cg: CoinGecko, address: str, sample: bool = False) -> str:
    data = _dict(cg.wallet_balances(address))
    attrs = _dict(_dict(data.get("data")).get("attributes"))
    rows = [r for r in _list(attrs.get("balances")) if isinstance(r, dict)]
    rows = sorted(rows, key=lambda r: _nonneg(r.get("value_usd")) or 0, reverse=True)
    lines = [f"# Wallet exposure — `{address}` (Solana, read-only)",
             ("**SAMPLE DATA**" if sample else ""), ""]
    if not rows:
        lines += ["No Solana token holdings were returned for this wallet. "
                  "Either it holds no SPL tokens CoinGecko indexes, or the "
                  "address is wrong — double-check it on Solscan.", ""]
    else:
        lines += ["| Token | Balance | Value | 24h |", "|---|---|---|---|"]
    total = 0.0
    unvalued = 0
    for r in rows:
        val = _nonneg(r.get("value_usd"))
        total += val or 0
        if val is None:
            unvalued += 1
    for r in rows[:20]:
        val = _nonneg(r.get("value_usd"))
        chg = _f(r.get("h24_price_change_percentage"))
        if chg is None:
            chg = _f(r.get("price_change_percentage_24h"))
        lines.append(f"| {_text(r.get('symbol'))} | {_text(r.get('balance'))} | "
                     f"{usd(val) if val is not None else 'unvalued (look-alike?)'} | "
                     f"{f'{chg:+.1f}%' if chg is not None else 'n/a'} |")
    if len(rows) > 20:
        lines.append(f"| … | {len(rows) - 20} more holdings not shown | | |")
    api_total = _nonneg(attrs.get("total_value_usd"))
    lines += ["", f"**Total valued: {usd(api_total if api_total is not None else total)}**"
              + (f" · {unvalued} unvalued holding(s) flagged above" if unvalued else ""),
              "<sub>source: `GET /onchain/wallets/{address}/balances?networks=solana` "
              ".data.attributes.{balances,total_value_usd}</sub>",
              "", "Data: CoinGecko API. Read-only — this tool never signs transactions."]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# CLI: every failure is a human message + exit 1, never a traceback.
# --------------------------------------------------------------------------
def _positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not an integer") from None
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def _nonneg_float(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if not math.isfinite(value) or value < 0:
        raise argparse.ArgumentTypeError("must be a finite number >= 0")
    return value


def _safe_filename(text: str, fallback: str) -> str:
    """API-supplied symbol -> safe filename component (no path traversal)."""
    safe = "".join(c if c.isalnum() or c in "._-" else "_" for c in text)
    safe = safe.strip("._-")
    return safe or fallback


def _write(path: str, content: str) -> None:
    try:
        Path(path).write_text(content)
    except OSError as e:
        raise ScoutError(f"could not write {path}: {e.strerror or e}. "
                         "Check the --out path and permissions.") from None


def compare(cg: CoinGecko, mints: list[str], sample: bool = False,
            failures: list | None = None, rpc=None) -> list[Memo]:
    """Memo several mints with one client and rank safest-first.

    Usefulness: a shortlist decision in one run instead of N memos.
    CoinGecko economy: trending-peer comparables are fetched once and
    reused from the client cache for every mint after the first.
    Duplicates are scanned once; a mint that fails to load is recorded
    in `failures` (mint, message) instead of killing the shortlist."""
    if not mints:
        raise ScoutError("compare needs at least one mint.")
    if len(mints) > 20:
        raise ScoutError("compare accepts at most 20 mints per run.")
    memos, seen = [], set()
    for raw in mints:
        mint = validate_address(raw, "mint")
        if mint in seen:
            continue
        seen.add(mint)
        try:
            memos.append(build_memo(cg, mint, sample=sample, rpc=rpc))
        except Exception as e:
            if failures is None:
                raise
            failures.append((mint, str(e)))
    return sorted(memos, key=lambda m: (m.risk_score, m.symbol))


def render_compare(memos: list[Memo]) -> str:
    lines = ["# Shortlist comparison (safest first)", "",
             "| Rank | Token | Risk | Verdict | UNKNOWN checks | Mint |",
             "|---|---|---|---|---|---|"]
    for i, m in enumerate(memos, 1):
        unknown = sum(1 for c in m.checks if c.verdict == "UNKNOWN")
        lines.append(f"| {i} | {m.name} ({m.symbol}) | {m.risk_score}/100 | "
                     f"{m.verdict} | {unknown} | `{m.mint}` |")
    lines += ["", "Ranked by itemised structural risk score (lower is safer). "
              "Research tooling, not investment advice.",
              "", "Data: CoinGecko API (https://www.coingecko.com/en/api)."]
    return "\n".join(lines) + "\n"


def _run_demo() -> int:
    cg = FixtureCoinGecko()
    try:
        fixtures = json.loads((FIXTURES / "token_market.json").read_text())
    except OSError as e:
        raise ScoutError(f"demo fixtures are missing ({e.strerror or e}). "
                         "Restore the fixtures/ directory from the repo.") from None
    except ValueError:
        raise ScoutError("demo fixture fixtures/token_market.json is not valid "
                         "JSON. Restore it from the repo.") from None
    if not isinstance(fixtures, dict) or not fixtures:
        raise ScoutError("demo fixtures are empty. Restore fixtures/ from the repo.")
    for mint in fixtures:
        print(render_markdown(build_memo(cg, mint, sample=True,
                                         rpc=FixtureSolanaRpc())))
    print("=" * 72)
    print("SCAN (sample new pools, liquidity gate $25K):")
    stats: dict = {}
    memos = scan(FixtureCoinGecko(), sample=True, stats=stats)
    for memo in memos:
        print(f"  {memo.symbol:8s} risk {memo.risk_score:3d}  {memo.verdict}")
    if not memos:
        print(" ", explain_empty_scan(stats))
    print("=" * 72)
    print(wallet_report(FixtureCoinGecko(),
                        "SampleWa11et1111111111111111111111111111", sample=True))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="LongTail Scout — Solana token due-diligence agent (CoinGecko data)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="full pipeline on SAMPLE fixtures, no key needed")
    m = sub.add_parser("memo", help="memo for one Solana mint (live)")
    m.add_argument("mint")
    s = sub.add_parser("scan", help="screen new Solana pools (live)")
    s.add_argument("--min-liquidity", type=_nonneg_float, default=25_000)
    s.add_argument("--pages", type=_positive_int, default=1,
                   help="new-pool pages to screen")
    s.add_argument("--limit", type=_positive_int, default=10,
                   help="max memos to build")
    c = sub.add_parser("compare", help="rank several mints safest-first (live)")
    c.add_argument("mints", nargs="+")
    w = sub.add_parser("wallet", help="read-only wallet exposure (live)")
    w.add_argument("address")
    for p in (m, s, c):
        p.add_argument("--no-rpc", action="store_true",
                       help="skip Solana RPC authority verification")
    for p in (m, s, w, c):
        p.add_argument("--out", help="also write markdown (+JSON for memo) to this path prefix")
    args = ap.parse_args(argv)

    try:
        if args.cmd == "demo":
            return _run_demo()

        mint = address = None
        if args.cmd == "memo":
            mint = validate_address(args.mint, "mint")
        elif args.cmd == "wallet":
            address = validate_address(args.address, "wallet address")
        cg = CoinGecko()
        cg.require_key()
        rpc = None if getattr(args, "no_rpc", False) else SolanaRpc()

        if args.cmd == "memo":
            memo = build_memo(cg, mint, rpc=rpc)
            md = render_markdown(memo)
            print(md)
            if args.out:
                _write(args.out + ".md", md)
                _write(args.out + ".json", json.dumps(memo_dict(memo), indent=2))
        elif args.cmd == "scan":
            stats = {}
            memos = scan(cg, min_liquidity=args.min_liquidity, pages=args.pages,
                         limit=args.limit, stats=stats, rpc=rpc)
            for memo in memos:
                print(f"{memo.symbol:10s} risk {memo.risk_score:3d}  "
                      f"{memo.verdict}  {memo.mint}")
                if args.out:
                    name = _safe_filename(memo.symbol, memo.mint[:8])
                    _write(f"{args.out}-{name}.md", render_markdown(memo))
            if not memos:
                print(explain_empty_scan(stats))
        elif args.cmd == "compare":
            failures: list = []
            memos = compare(cg, args.mints, failures=failures, rpc=rpc)
            if not memos:
                detail = "; ".join(f"{m}: {e}" for m, e in failures)
                raise ScoutError(f"no mint could be scanned. {detail}")
            md = render_compare(memos)
            if failures:
                md += "\nCould not scan:\n" + "".join(
                    f"- `{m}` — {e}\n" for m, e in failures)
            print(md)
            if args.out:
                _write(args.out + ".md", md)
        elif args.cmd == "wallet":
            md = wallet_report(cg, address)
            print(md)
            if args.out:
                _write(args.out + ".md", md)
        return 0
    except ScoutError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except BrokenPipeError:
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except OSError as e:
        print(f"Error: {e.strerror or e}. Check file paths and permissions.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
