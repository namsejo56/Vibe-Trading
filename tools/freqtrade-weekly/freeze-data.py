"""Download Binance USD-M archives and freeze Freqtrade input files."""

import argparse
import csv
import hashlib
import io
import json
import math
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile


ARCHIVE = "https://data.binance.vision/data/futures/um/monthly"
EXCHANGE_INFO = "https://fapi.binance.com/fapi/v1/exchangeInfo"
DATA_FILES = {
    "futures": ("klines", "1h", 3_600_000),
    "detail": ("klines", "5m", 300_000),
    "mark": ("markPriceKlines", "1h", 3_600_000),
    "funding_rate": ("fundingRate", "1h", 28_800_000),
}
START = datetime(2022, 11, 1, tzinfo=UTC)
END = datetime(2026, 1, 1, tzinfo=UTC)
MARK_RECOVERY = "raw/mark-repair-2023-02-24.json"
MARK_RECOVERY_URL = (
    "https://fapi.binance.com/fapi/v1/markPriceKlines?symbol=BTCUSDT&interval=1h"
    "&startTime=1677196800000&endTime=1677283199999&limit=24"
)


def download(url, path):
    if not path.is_file():
        request = Request(url, headers={"User-Agent": "Binance historical benchmark"})
        for attempt in range(3):
            try:
                with urlopen(request, timeout=30) as response:
                    content = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
        temp = path.with_suffix(".partial")
        temp.write_bytes(content)
        temp.replace(path)
    with path.open("rb") as saved:
        return hashlib.file_digest(saved, "sha256").hexdigest()


def archive_rows(path, name, interval):
    with ZipFile(path) as archive:
        member, = archive.namelist()
        with archive.open(member) as payload:
            reader = csv.reader(io.TextIOWrapper(payload, encoding="utf-8-sig"))
            for index, row in enumerate(reader):
                if index == 0 and not row[0].isdigit():
                    continue
                timestamp = int(row[0])
                if name == "funding_rate":
                    if int(row[1]) != 8 or timestamp % interval > 60_000:
                        raise ValueError(f"Unexpected funding cadence in {path}: {row}")
                    yield [timestamp // interval * interval, float(row[2])]
                else:
                    if int(row[6]) != timestamp + interval - 1:
                        raise ValueError(f"Invalid candle end in {path}: {row}")
                    yield [timestamp, *map(float, row[1:6])]


def jobs():
    for year in range(START.year, END.year):
        for month in range(START.month if year == START.year else 1, 13):
            for name, (directory, frame, _) in DATA_FILES.items():
                subdir = f"BTCUSDT/{frame}" if directory != "fundingRate" else "BTCUSDT"
                suffix = frame if directory != "fundingRate" else directory
                filename = f"BTCUSDT-{suffix}-{year}-{month:02}.zip"
                yield name, f"{directory}-{filename}", f"{ARCHIVE}/{directory}/{subdir}/{filename}"


def write_json(path, doc):
    payload = (json.dumps(doc, separators=(",", ":"), allow_nan=False) + "\n").encode()
    path.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def freeze(root):
    raw = root / "raw"
    data = root / "data" / "futures"
    raw.mkdir(parents=True, exist_ok=True)
    data.mkdir(parents=True, exist_ok=True)
    pending = list(jobs())
    sources = {f"raw/{filename}": url for _, filename, url in pending}
    sources["raw/exchange-info.json"] = EXCHANGE_INFO
    sources[MARK_RECOVERY] = MARK_RECOVERY_URL
    with ThreadPoolExecutor(max_workers=8) as pool:
        hashes = dict(zip(sources, pool.map(download, sources.values(), (root / p for p in sources))))
    start, end = (int(date.timestamp() * 1000) for date in (START, END))
    counts = {}
    for name, (_, frame, interval) in DATA_FILES.items():
        rows = [row for kind, filename, _ in pending if kind == name
                for row in archive_rows(raw / filename, name, interval)]
        if name == "mark":
            existing = {row[0] for row in rows}
            for row in json.loads((root / MARK_RECOVERY).read_bytes()):
                timestamp = row[0]
                if row[6] != timestamp + interval - 1:
                    raise ValueError(f"Invalid mark recovery row: {row}")
                if timestamp not in existing:
                    rows.append([timestamp, *map(float, row[1:6])])
            rows.sort(key=lambda row: row[0])
        if len(rows) != (end - start) // interval:
            raise ValueError(f"{name}: expected {(end-start)//interval} rows, received {len(rows)}")
        for expected, row in zip(range(start, end, interval), rows):
            if row[0] != expected or not all(map(math.isfinite, row[1:])):
                raise ValueError(f"{name}: expected {expected}, got {row}")
            if len(row) == 6 and not (0 < row[3] <= min(row[1], row[4]) <= max(row[1], row[4]) <= row[2] and row[5] >= 0):
                raise ValueError(f"{name}: invalid OHLCV row: {row}")
        candle_type = "futures" if name == "detail" else name
        relative = f"data/futures/BTC_USDT_USDT-{frame}-{candle_type}.json"
        hashes[relative] = write_json(root / relative, rows)
        counts[name] = len(rows)
    digest = write_json(root / "manifest.json", {
        "venue": "Binance", "pair": "BTC/USDT:USDT", "start": START.isoformat(),
        "end_exclusive": END.isoformat(), "rows": counts, "files": hashes, "sources": sources,
    })
    print(f"Snapshot validated: {counts}; SHA-256 {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    freeze(parser.parse_args().root)
