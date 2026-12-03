"""Verify backtest bundles and summarize each independent $100 simulation."""

import argparse
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pandas as pd


SKIP = re.compile(r"RISK_SKIP (\w+) (\S+) (\w+)")
RESERVED_LOSS_RATE = Decimal("0.0123")
RISK_BUDGET = Decimal("0.01")
WALLET = Decimal("100")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked_trades(stats, fee, qty_step, min_notional, name):
    equity = WALLET
    losses = 0
    exits = Counter()
    for trade in stats["trades"]:
        started = datetime.fromisoformat(trade["open_date"])
        closed = datetime.fromisoformat(trade["close_date"])
        entry = Decimal(str(trade["open_rate"]))
        amount = Decimal(str(trade["amount"]))
        notional = entry * amount
        require(trade["leverage"] == 2 and not trade["is_short"], f"{name}: invalid direction or leverage")
        require(started.weekday() == 6 and started.hour == 2 and started.minute == 0,
                f"{name}: entry failed to use the next hourly open")
        require(timedelta(0) <= closed - started <= timedelta(hours=28), f"{name}: invalid holding time")
        require(amount >= qty_step and amount % qty_step == 0 and notional >= min_notional,
                f"{name}: invalid amount or notional")
        require(notional * RESERVED_LOSS_RATE <= equity * RISK_BUDGET + Decimal("0.000001"),
                f"{name}: sizing exceeds the risk budget at {started}")
        require(abs(Decimal(str(trade["initial_stop_loss_abs"])) - entry * Decimal("0.99")) <= Decimal("0.1"),
                f"{name}: invalid stop price at {started}")
        require(trade["fee_open"] == fee and trade["fee_close"] == fee, f"{name}: fee mismatch")
        require(trade["exit_reason"] not in {"force_exit", "liquidation"}, f"{name}: forced exit at {closed}")
        change = Decimal(str(trade["profit_abs"]))
        losses += int(-change > equity * RISK_BUDGET)
        equity += change
        exits[trade["exit_reason"]] += 1
    require(abs(equity - Decimal(str(stats["final_balance"]))) <= Decimal("0.000001"),
            f"{name}: wallet reconciliation failed")
    return exits, losses


def read_run(directory, snapshot_hash, input_hashes, qty_step, min_notional):
    audit = json.loads((directory / "run.json").read_bytes())
    require(audit["snapshot_sha256"] == snapshot_hash and audit["input_sha256"] == input_hashes
            and audit["exit_code"] == 0,
            f"{directory.name}: invalid run audit")
    flag = audit["command"].index("--fee")
    fee = float(audit["command"][flag + 1])
    bundles = list(directory.glob("*.zip"))
    require(len(bundles) == 1, f"{directory.name}: expected one zip")
    bundle = bundles[0]
    skipped = defaultdict(set)
    for strategy, timestamp, reason in SKIP.findall((directory / "run.log").read_text(encoding="utf-8")):
        require(reason not in {"missing_constraints", "unsupported_order"}, f"{directory.name}: {reason}")
        skipped[strategy].add((timestamp, reason))
    with ZipFile(bundle) as zip_file:
        require(zip_file.testzip() is None, f"{bundle}: ZIP CRC failed")
        strategies = json.loads(zip_file.read(f"{bundle.stem}.json"))["strategy"]
        require(set(strategies) == {"WeeklyRisk", "WeeklyRiskEma200"}, f"{bundle}: missing comparator")
        for name, stats in strategies.items():
            require(stats["starting_balance"] == float(WALLET), f"{name}: invalid starting balance")
            trades = stats["trades"]
            exits, losses = checked_trades(stats, fee, qty_step, min_notional, name)
            wallet = pd.read_feather(BytesIO(zip_file.read(f"{bundle.stem}_{name}_wallet.feather")))
            equity = (wallet["balance"] * wallet["rate"]).groupby(wallet["date"]).sum()
            equity = pd.concat([pd.Series([float(WALLET)]), equity], ignore_index=True)
            decline = (1 - equity / equity.cummax()).max()
            count = Counter(reason for _, reason in skipped[name])
            yield {
                "run": directory.name, "bundle": bundle.name, "strategy": name,
                "trades": len(trades), "net_usdt": stats["profit_total_abs"],
                "equity_drawdown": float(decline), "final_balance": stats["final_balance"],
                "funding_usdt": math.fsum(t["funding_fees"] for t in trades),
                "skipped": count, "exit_reasons": exits, "realized_losses_over_budget": losses,
            }


def summarize(root):
    snapshot = root / "snapshot"
    manifest = (snapshot / "manifest.json").read_bytes()
    snapshot_hash = hashlib.sha256(manifest).hexdigest()
    for filename, expected in json.loads(manifest)["files"].items():
        with (snapshot / filename).open("rb") as file:
            require(hashlib.file_digest(file, "sha256").hexdigest() == expected, f"Snapshot changed: {filename}")
    tools = Path(__file__).resolve().parent
    input_hashes = {name: hashlib.sha256((tools / name).read_bytes()).hexdigest()
                    for name in ("weekly-risk.py", "config.json")}
    markets = json.loads((snapshot / "raw" / "exchange-info.json").read_bytes())["symbols"]
    symbol = next(row for row in markets if row["symbol"] == "BTCUSDT")
    filters = {item["filterType"]: item for item in symbol["filters"]}
    qty_step = Decimal(filters["MARKET_LOT_SIZE"]["stepSize"])
    notional = Decimal(filters["MIN_NOTIONAL"]["notional"])
    results = [row for directory in sorted((root / "runs").iterdir())
               if directory.name.startswith(("design-", "validation-", "holdout-"))
               for row in read_run(directory, snapshot_hash, input_hashes, qty_step, notional)]
    require(results, "No results found")
    groups = defaultdict(list)
    for item in results:
        stage, _, mode = item["run"].split("-")
        groups[stage, mode, item["strategy"]].append(item)
    summary = []
    for (stage, mode, name), rows in sorted(groups.items()):
        trades = sum(row["trades"] for row in rows)
        pnl = math.fsum(row["net_usdt"] for row in rows)
        skips = sum(sum(n for reason, n in row["skipped"].items() if reason != "fold_boundary") for row in rows)
        summary.append({
            "stage": stage, "cost_model": mode, "strategy": name, "folds": len(rows),
            "trades": trades, "net_usdt_sum_of_folds": pnl,
            "expectancy_usdt": pnl / trades if trades else None,
            "positive_folds": sum(row["net_usdt"] > 0 for row in rows),
            "trade_free_folds": sum(row["trades"] == 0 for row in rows),
            "worst_fold_drawdown": max(row["equity_drawdown"] for row in rows),
            "sizing_skips": skips,
            "sizing_skip_rate": skips / (skips + trades) if skips + trades else None,
            "realized_losses_over_budget": sum(row["realized_losses_over_budget"] for row in rows),
        })
    (root / "verification.json").write_text(json.dumps({"snapshot_sha256": snapshot_hash,
        "summary": summary, "runs": results}, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    summarize(parser.parse_args().root)
