"""Replay the fixed design, validation or holdout window with Freqtrade."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path


TOOLS = Path(__file__).resolve().parent
STRATEGIES = ("WeeklyRisk", "WeeklyRiskEma200")
FOLDS = {
    "design": [("20230101", "20240101")],
    "validation": [("20240101", "20240401"), ("20240401", "20240701"),
                   ("20240701", "20241001"), ("20241001", "20250101"),
                   ("20250101", "20250401"), ("20250401", "20250701")],
    "holdout": [("20250701", "20260101")],
}
MODES = {"base": "0.0005", "stress": "0.001"}


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def verify_snapshot(root):
    snapshot = root / "snapshot"
    manifest = snapshot / "manifest.json"
    for filename, expected in json.loads(manifest.read_bytes())["files"].items():
        if digest(snapshot / filename) != expected:
            raise ValueError(f"Snapshot changed: {filename}")
    return digest(manifest)


def timerange(start, end):
    inclusive = datetime.strptime(end, "%Y%m%d") - timedelta(seconds=1)
    return f"{start}-{inclusive:%Y%m%dT%H%M%S}"


def run(root, folder, command, snapshot_hash, input_hashes):
    output = root / "runs" / folder
    output.mkdir(parents=True)
    common = ["--config", str(TOOLS / "config.json"), "--userdir", str(root / "user_data"),
              "--datadir", str(root / "snapshot" / "data"), "--strategy-path", str(TOOLS),
              "--no-color"]
    full_command = [sys.executable, "-m", "freqtrade", *command, *common]
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("FREQTRADE__")}
    env.update(PYTHONUTF8="1", NUMEXPR_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    with (output / "run.log").open("wb") as log:
        try:
            status = subprocess.run(full_command, env=env, stdout=log, stderr=subprocess.STDOUT,
                                    timeout=300, check=False).returncode
        except subprocess.TimeoutExpired:
            status = 124
    (output / "run.json").write_text(json.dumps({
        "command": full_command, "exit_code": status, "snapshot_sha256": snapshot_hash,
        "input_sha256": input_hashes,
    }, indent=2) + "\n", encoding="utf-8")
    if status:
        raise RuntimeError(f"{folder} failed with exit {status}; see {output / 'run.log'}")
    print(f"Completed {folder}", flush=True)


def backtest(root, start, end, stage, mode, snapshot_hash, input_hashes):
    folder = f"{stage}-{start}-{mode}"
    output = root / "runs" / folder
    command = ["backtesting", "--strategy-list", *STRATEGIES, "--timeframe-detail", "5m",
               "--timerange", timerange(start, end), "--fee", MODES[mode], "--cache", "none",
               "--export", "trades", "--backtest-directory", str(output)]
    run(root, folder, command, snapshot_hash, input_hashes)
    if len(list(output.glob("*.zip"))) != 1:
        raise RuntimeError(f"Expected a single bundle in {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("stage", choices=(*FOLDS, "checks"))
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    root = args.root.resolve()
    snapshot_hash = verify_snapshot(root)
    inputs = {name: digest(TOOLS / name) for name in ("weekly-risk.py", "config.json")}
    if args.stage == "checks":
        window = ["--strategy", "WeeklyRiskEma200", "--timerange", timerange("20230101", "20250701")]
        jobs = {
            "recursive": ["recursive-analysis", *window, "--startup-candle", "499", "999", "1999"],
            "lookahead": ["lookahead-analysis", *window, "--minimum-trade-amount", "5", "--targeted-trade-amount", "30"],
        }
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(lambda item: run(root, *item, snapshot_hash, inputs), jobs.items()))
    else:
        jobs = [(start, end, args.stage, mode) for start, end in FOLDS[args.stage] for mode in MODES]
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(lambda job: backtest(root, *job, snapshot_hash, inputs), jobs))
    if verify_snapshot(root) != snapshot_hash:
        raise ValueError("Snapshot manifest changed during execution")


if __name__ == "__main__":
    main()
