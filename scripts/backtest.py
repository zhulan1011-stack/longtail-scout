#!/usr/bin/env python3
"""Labelled separation study for the LongTail Scout risk score.

This is deliberately NOT called a predictive backtest. CoinGecko's onchain
API serves current token state, not point-in-time launch features, so the
features below were measured after the outcome was known (post-outcome /
leakage-prone). What this study can honestly show is whether the score
separates two labelled extremes today:

* RUG      -- tokens with a confirmed on-chain liquidity pull / dev dump
              documented by Rug Pull Radar (public pages, URLs below).
* SURVIVOR -- base tokens of Solana pools that are >=90 days old with
              >=$1M reserves, taken deterministically from page 1 of
              CoinGecko's megafilter endpoint (no hand-picking).

It cannot show the score would have flagged a rug before it happened, and
the survivor rule selects on liquidity, which the score also measures.
Treat the AUC as a sanity check on separation, not as accuracy.

Usage (needs a CoinGecko key in .env, like live mode):
    python3 scripts/backtest.py            # prints the report
    python3 scripts/backtest.py --write    # also writes examples/backtest-*.{md,json}
"""
from __future__ import annotations

import json
import statistics
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from agent import CoinGecko, build_memo  # noqa: E402

# Confirmed rug pulls (liquidity pull unless noted), Nov-Dec 2026.
# Source for every label: the Rug Pull Radar page for that mint.
RUGS: list[tuple[str, str]] = [
    ("3HRM6oxGbqBcRhfumRxTx8i1B7GGbAtTN9PawpqYfVz6", "meme"),
    ("7CLMr7bPb8ybG1N9dzKtqWTdpZvufrPV2zE6mKih8B9Y", "Chick"),
    ("3aa5fCtZvyZ4p3bQuCQ8uG5Do4vZ3YXgSSXiZ8guRSsF", "Bottom"),
    ("AHaiWBfFf8tQo2XuRMZkhqbzMhjbzd6aM9DJrVsd9CNg", "BackBid"),
    ("4mUFuV9dhkpCkUviYG5XX7pPTaso2GKaHsGZSvWMZzSj", "CALM"),
    ("GKbfJaec5FseBLw3A33euKhWnnJ9ZYrYM52H3GyjQWRM", "Joe"),
    ("ErLduUBhjuAjSh5guS758tmMsFEduftR68fZ6tNQB1G4", "DOGE (impostor)"),
    ("3k9uJjCRUyALKp6WPgypvxYShbwDD9SQEBLmiQskvnrs", "BUTTHOLE"),
    ("DougHrb6UfH9FLnnk1ifRY7QzdMhHS5ZbWkCKFhJcmpQ", "RICH"),
    ("5AGqjehz2GcEcZMxgc7W4sVneXiacpe9gAv9BnuSZsLm", "Memecoin"),
    ("HQwR7ppoiaQMaaW6aBD2RjRd1scWCtNwUTxP6tCrSp4M", "meme (2)"),
    ("7LcVxkpBbV3AC79MSNx8kMSw2gGocTiRMfwt2FoW7NFM", "Memecoin (2)"),
    ("3BKCGZiqz81G42CEDY9Kaivxh1Xo8agxu3Qp6pB9C7w4", "LMAO (dev dump)"),
]
RUG_SOURCE = "https://rugpullradar.online/rug/solana/{mint}"

SURVIVOR_QUERY = (
    "/onchain/pools/megafilter?page=1&networks=solana"
    "&pool_created_hour_min=2160&reserve_in_usd_min=1000000"
    "&include=base_token,quote_token"
)

# Checks whose inputs are structural / slow-moving vs checks that directly
# reflect the post-rug state (liquidity gone, GT Score collapsed).
STRUCTURAL = {"Mint authority", "Freeze authority", "Honeypot flag",
              "Developer holding", "Top-10 holder concentration"}


def survivor_mints(cg: CoinGecko) -> list[tuple[str, str]]:
    data = cg.get(SURVIVOR_QUERY)
    included = {i.get("id"): i for i in data.get("included", [])
                if isinstance(i, dict)}
    seen: dict[str, str] = {}
    for pool in data.get("data", []):
        if not isinstance(pool, dict):
            continue
        rel = pool.get("relationships") or {}
        base_id = ((rel.get("base_token") or {}).get("data") or {}).get("id")
        attrs = (included.get(base_id) or {}).get("attributes") or {}
        mint, symbol = attrs.get("address"), attrs.get("symbol") or "?"
        if mint and mint not in seen:
            seen[mint] = symbol
    return [(mint, symbol) for mint, symbol in seen.items()]


def auc(positive: list[float], negative: list[float]) -> float:
    """Mann-Whitney AUC: P(rug score > survivor score), ties count 1/2."""
    if not positive or not negative:
        return float("nan")
    wins = sum(1.0 if p > n else 0.5 if p == n else 0.0
               for p in positive for n in negative)
    return wins / (len(positive) * len(negative))


def summarise(scores: list[int]) -> dict:
    if not scores:
        return {"n": 0}
    q = statistics.quantiles(scores, n=4) if len(scores) >= 2 else [scores[0]] * 3
    return {"n": len(scores), "min": min(scores), "p25": q[0],
            "median": statistics.median(scores), "p75": q[2],
            "max": max(scores), "mean": round(statistics.mean(scores), 1)}


def score_group(cg: CoinGecko, label: str,
                tokens: list[tuple[str, str]]) -> list[dict]:
    rows = []
    for mint, expected_symbol in tokens:
        row = {"label": label, "mint": mint, "expected_symbol": expected_symbol}
        try:
            memo = build_memo(cg, mint)
            row.update({
                "symbol": memo.symbol, "score": memo.risk_score,
                "verdict": memo.verdict.split(" —")[0],
                "structural_points": sum(c.points for c in memo.checks
                                         if c.name in STRUCTURAL),
                "checks": {c.name: {"verdict": c.verdict, "points": c.points}
                           for c in memo.checks},
                "unverified": memo.unverified,
            })
        except Exception as e:  # a dead token the API cannot load is data too
            row.update({"symbol": expected_symbol, "score": None,
                        "error": f"{type(e).__name__}: {e}"})
        rows.append(row)
        print(f"{label:8} {row['symbol']:12} score={row['score']}", flush=True)
    return rows


def main() -> int:
    cg = CoinGecko()
    cg.require_key()
    survivors = survivor_mints(cg)
    rows = score_group(cg, "RUG", RUGS) + score_group(cg, "SURVIVOR", survivors)

    scored = [r for r in rows if r["score"] is not None]
    rug = [r["score"] for r in scored if r["label"] == "RUG"]
    surv = [r["score"] for r in scored if r["label"] == "SURVIVOR"]
    rug_struct = [r["structural_points"] for r in scored if r["label"] == "RUG"]
    surv_struct = [r["structural_points"] for r in scored if r["label"] == "SURVIVOR"]

    def confusion(threshold: int) -> dict:
        return {
            "threshold": threshold,
            "rug_flagged": sum(1 for s in rug if s >= threshold),
            "rug_total": len(rug),
            "survivor_flagged": sum(1 for s in surv if s >= threshold),
            "survivor_total": len(surv),
        }

    check_names = sorted({name for r in scored for name in r["checks"]})
    per_check = {}
    for name in check_names:
        per_check[name] = {}
        for label in ("RUG", "SURVIVOR"):
            group = [r for r in scored if r["label"] == label]
            present = [r["checks"][name]["points"] for r in group
                       if name in r["checks"]]
            per_check[name][label] = {
                "present_in": f"{len(present)}/{len(group)}",
                "mean_points_when_present":
                    round(statistics.mean(present), 1) if present else None,
            }

    stamp = datetime.now(UTC).strftime("%Y-%m-%d")
    report = {
        "generated_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "method": (
            "Labelled separation study, features measured post-outcome via "
            "CoinGecko onchain API (current state). NOT a predictive "
            "backtest: no point-in-time launch features are available from "
            "the API, and the survivor rule selects on pool liquidity, "
            "which the score also measures (leakage). AUC is a sanity "
            "check on separation between labelled extremes."),
        "rug_label_source": RUG_SOURCE,
        "survivor_rule": ("base tokens of Solana pools >=90 days old with "
                          ">=$1M reserves, megafilter page 1, deduped: "
                          + SURVIVOR_QUERY),
        "rug": summarise(rug), "survivor": summarise(surv),
        "auc_full_score": round(auc(rug, surv), 3),
        "auc_structural_points_only": round(auc(rug_struct, surv_struct), 3),
        "confusion_at_verdict_bands": [confusion(25), confusion(50)],
        "per_check": per_check,
        "unscored": [r for r in rows if r["score"] is None],
        "rows": rows,
    }

    print(json.dumps({k: report[k] for k in
                      ("rug", "survivor", "auc_full_score",
                       "auc_structural_points_only",
                       "confusion_at_verdict_bands", "per_check")}, indent=2))

    if "--write" in sys.argv:
        out = Path(__file__).resolve().parent.parent / "examples"
        (out / f"backtest-{stamp}.json").write_text(
            json.dumps(report, indent=2) + "\n")
        lines = [
            f"# Risk-score separation study — {stamp}", "",
            report["method"], "",
            f"- Rugs (confirmed, Rug Pull Radar): n={report['rug']['n']}, "
            f"median {report['rug']['median']}, "
            f"range {report['rug']['min']}–{report['rug']['max']}",
            f"- Survivors (megafilter rule): n={report['survivor']['n']}, "
            f"median {report['survivor']['median']}, "
            f"range {report['survivor']['min']}–{report['survivor']['max']}",
            f"- AUC full score: {report['auc_full_score']} · "
            f"structural points only: {report['auc_structural_points_only']}",
            "",
            "| Label | Token | Score | Verdict | Mint |",
            "|---|---|---:|---|---|",
        ]
        for r in sorted(scored, key=lambda r: (r["label"], -(r["score"] or 0))):
            lines.append(f"| {r['label']} | {r['symbol']} | {r['score']} | "
                         f"{r['verdict']} | `{r['mint']}` |")
        lines += ["", "Data: CoinGecko API (https://www.coingecko.com/en/api). "
                  "Rug labels: Rug Pull Radar public pages per mint. "
                  "Research tooling, not investment advice.", ""]
        (out / f"backtest-{stamp}.md").write_text("\n".join(lines))
        print(f"wrote examples/backtest-{stamp}.{{md,json}}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
